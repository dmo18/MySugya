#!/usr/bin/env python3
"""External source verification for one module amud (daf side).

Compares the repository's stored source layers for an amud against Sefaria and
against independent third-party sources, and writes a side-by-side report.

Layers compared mechanically (word level, consonants only):

  Gemara Hebrew (unvocalized daftext lines)
      vs Sefaria "Wikisource Talmud Bavli"
      vs Sefaria "William Davidson Edition - Aramaic"
      vs Mechon Mamre Talmud Bavli (independent edition, per-perek pages)
      vs Kollel Iyun Hadaf point-by-point outline (dafyomi.co.il), which
         quotes the Gemara text section by section (partial quotation)
  Vocalized Gemara Hebrew shown in the app (line `he`)
      vs Sefaria "William Davidson Edition - Vocalized Aramaic" (consonants)
  Gemara English shown in the app (line `en`)
      vs Sefaria "William Davidson Edition - English" (exact, normalized)
  Literal English (`en_lit`)
      vs the bold text of the Sefaria William Davidson English
  Rashi Hebrew (talmud.dev cache)
      vs Sefaria "Rashi on Yoma" (Vilna Edition)

Third-party pages are cached under --cache (default /tmp/mysugya-external-cache)
and are never committed. Reports contain only short diff excerpts.

The meaning-level checks (our English against the Soncino translation, the
learning write-ups against the independent outline, and the Rashi English
against the Hebrew Rashi) need a reader, not a diff. `--reviewer-packet`
writes a packet with those excerpts for an isolated reviewer, whose verdicts
can be merged into the report with `--merge-review`.

This tool changes no module data. Any source mismatch is reported only.

Usage:
  python3 scripts/external_source_check.py --module yoma --daf 3a
  python3 scripts/external_source_check.py --module yoma --daf 3a --reviewer-packet /tmp/3a-ext-packet.json
  python3 scripts/external_source_check.py --module yoma --daf 3a --merge-review /tmp/3a-ext-review.json
"""

from __future__ import annotations

import argparse
import datetime as _dt
import difflib
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "docs" / "reports" / "external-verification"
UA = "MySugyaExternalCheck/1.0 (Talmud text comparison research script)"

# Mechon Mamre Bavli Yoma is split per perek: l2501.htm .. l2508.htm.
MECHON_MAMRE = {"yoma": ("https://www.mechon-mamre.org/b/l/l25{:02d}.htm", 8)}
DAFYOMI_PREFIX = {"yoma": ("yoma", "yo")}
SONCINO_PDF = {"yoma": "https://www.halakhah.com/pdf/moed/Yoma.pdf"}
SEFARIA_TITLE = {"yoma": "Yoma"}

HEB_NUM = {1: "א", 2: "ב", 3: "ג", 4: "ד", 5: "ה", 6: "ו", 7: "ז", 8: "ח", 9: "ט",
           10: "י", 20: "כ", 30: "ל", 40: "מ", 50: "נ", 60: "ס", 70: "ע", 80: "פ", 90: "צ",
           100: "ק"}


def heb_number(n: int) -> str:
    out = ""
    for v in (100, 90, 80, 70, 60, 50, 40, 30, 20, 10):
        while n >= v:
            out += HEB_NUM[v]
            n -= v
    if n == 15:
        return out + "טו"
    if n == 16:
        return out + "טז"
    if n:
        out += HEB_NUM[n]
    return out


# ---------------------------------------------------------------- fetching

def fetch(url: str, cache: Path, binary: bool = False, tries: int = 4):
    cache.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(url.encode()).hexdigest()[:24]
    path = cache / key
    meta = cache / (key + ".meta.json")
    if path.exists() and meta.exists():
        data = path.read_bytes()
        return (data if binary else data.decode("utf-8", "replace")), json.loads(meta.read_text())
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
                info = {"url": url, "status": resp.status,
                        "fetchedAt": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
                        "sha256": hashlib.sha256(data).hexdigest()}
            path.write_bytes(data)
            meta.write_text(json.dumps(info))
            return (data if binary else data.decode("utf-8", "replace")), info
        except urllib.error.HTTPError as e:  # pragma: no cover - network
            last = f"HTTP {e.code}"
            if e.code in (403, 404):
                break
        except Exception as e:  # pragma: no cover - network
            last = str(e)
        time.sleep(2 * (attempt + 1))
    return None, {"url": url, "status": "unreachable", "error": last}


# ------------------------------------------------------------ normalizing

NIKUD = re.compile(r"[֑-ׇ]")
PARENS = re.compile(r"\((?:[^()\s]+\s*){1,3}\)")
TAGS = re.compile(r"<[^>]+>")


def heb_words(text: str, drop_parens: bool = True) -> list[str]:
    """Consonantal Hebrew word list: no tags, vowels, punctuation or verse refs."""
    t = TAGS.sub(" ", text or "")
    t = html.unescape(t)
    t = unicodedata.normalize("NFD", t)
    t = NIKUD.sub("", t)
    t = unicodedata.normalize("NFC", t)
    if drop_parens:
        t = PARENS.sub(" ", t)
    t = t.replace("־", " ")  # maqaf joins words in vocalized text
    t = re.sub(r"[^א-ת\s]", "", t)
    return t.split()


def en_norm(text: str) -> str:
    t = TAGS.sub("", text or "")
    t = html.unescape(t)
    t = unicodedata.normalize("NFC", t)
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", t).strip()


def bold_text(text: str) -> str:
    parts = re.findall(r"<b>(.*?)</b>", text or "", flags=re.S)
    return en_norm(" ".join(parts))


def classify(op: str, ours: list[str], theirs: list[str], at: int, n: int, catchword: str | None) -> str:
    """Name the kind of difference so benign ones are not raised as flags."""
    if op == "delete" and at + len(ours) == n and catchword and [w.rstrip("*") for w in ours] == [catchword]:
        return "CATCHWORD"
    abbr_side = ours if any(w.endswith("*") for w in ours) else theirs if any(w.endswith("*") for w in theirs) else None
    if op == "replace" and abbr_side is not None:
        other = theirs if abbr_side is ours else ours
        if other and abbr_side[0][0] == other[0][0]:
            return "ABBREVIATION"
    if op == "replace" and [w.rstrip("*") for w in ours] == [w.rstrip("*") for w in theirs]:
        return "ABBREVIATION"
    jo, jt = "".join(w.rstrip("*") for w in ours), "".join(w.rstrip("*") for w in theirs)
    if op == "replace" and jo and jt and min(len(jo), len(jt)) <= 4 and (jo.startswith(jt) or jt.startswith(jo)):
        return "ABBREVIATION"
    if op in ("insert", "delete") and [w.rstrip("*") for w in (ours or theirs)] in (["מתני"], ["גמ"], ["גמרא"], ["משנה"]):
        return "LABEL"
    if op == "replace" and len(ours) == len(theirs) and all(
            re.sub("[וי]", "", x.rstrip("*")) == re.sub("[וי]", "", y.rstrip("*")) for x, y in zip(ours, theirs)):
        return "SPELLING"
    return "TEXT"


def mark_moves(hunks: list[dict]) -> None:
    """A run deleted in one place and inserted elsewhere is a reordering."""
    dels = {h["ours"]: h for h in hunks if h["op"] == "delete" and len(h["ours"].split()) >= 2}
    for h in hunks:
        if h["op"] == "insert" and h["theirs"] in dels:
            h["kind"] = "ORDER"
            dels[h["theirs"]]["kind"] = "ORDER"


def word_diff(a: list[str], b: list[str], max_hunks: int = 60, catchword: str | None = None) -> dict:
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    hunks = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        hunks.append({
            "op": op,
            "kind": classify(op, a[i1:i2], b[j1:j2], i1, len(a), catchword),
            "oursAt": i1,
            "ours": " ".join(a[i1:i2]).replace("*", "\""),
            "theirs": " ".join(b[j1:j2]).replace("*", "\""),
            "context": " ".join(a[max(0, i1 - 3):i1]).replace("*", "\""),
        })
    mark_moves(hunks)
    matched = sum(bl.size for bl in sm.get_matching_blocks())
    return {
        "oursWords": len(a),
        "theirWords": len(b),
        "matchedWords": matched,
        "agreement": round(matched / max(1, len(a)), 4),
        "coverageOfTheirs": round(matched / max(1, len(b)), 4),
        "hunkCount": len(hunks),
        "hunks": hunks[:max_hunks],
        "truncated": len(hunks) > max_hunks,
    }


# -------------------------------------------------------- repository data

def next_amud_first_word(module: str, daf: str, rashi: bool = False) -> str | None:
    num, side = int(daf[:-1]), daf[-1]
    nxt = f"{num}b" if side == "a" else f"{num + 1}a"
    if rashi:
        p = ROOT / "modules" / module / "assets" / "talmuddev" / f"{nxt}.json"
        if not p.exists():
            return None
        lines = json.loads(p.read_text(encoding="utf-8")).get("rashi", [])
    else:
        p = ROOT / "modules" / module / "assets" / "daftexts" / f"{nxt}.txt"
        if not p.exists():
            return None
        lines = p.read_text(encoding="utf-8").splitlines()
    for ln in lines:
        words = heb_words(re.sub(r"^\d+\s+", "", ln))
        if words:
            return words[0].rstrip("*")
    return None


def load_module_content(module: str) -> dict:
    data_js = ROOT / "modules" / module / "learning_data.js"
    script = (
        "const fs=require('fs'),vm=require('vm');const c={window:{}};vm.createContext(c);"
        "vm.runInContext(fs.readFileSync(process.argv[1],'utf8')+';this.__DC=DAF_CONTENT;',c);"
        "process.stdout.write(JSON.stringify(c.__DC));"
    )
    out = subprocess.run(["node", "-e", script, str(data_js)], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def ours_for(module: str, daf: str, content: dict) -> dict:
    base = ROOT / "modules" / module / "assets"
    daftext = (base / "daftexts" / f"{daf}.txt").read_text(encoding="utf-8").splitlines()
    daftext = [re.sub(r"^\d+\s+", "", ln) for ln in daftext if ln.strip()]
    td = json.loads((base / "talmuddev" / f"{daf}.json").read_text(encoding="utf-8"))
    dc = content[daf]
    lines = []
    seen = set()
    for s in dc["sugyot"]:
        for ln in s.get("lines", []):
            if ln.get("id") in seen:
                continue
            seen.add(ln.get("id"))
            lines.append(ln)
    return {"daftext": daftext, "rashi": td.get("rashi", []), "lines": lines, "record": dc}


# ----------------------------------------------------------- third party

def sefaria_versions(module: str, daf: str, cache: Path, sources: dict) -> dict:
    title = SEFARIA_TITLE[module]
    want = {
        "wikisource": f"{title}.{daf}?version=hebrew%7CWikisource%20Talmud%20Bavli",
        "wd_aramaic": f"{title}.{daf}?version=hebrew%7CWilliam%20Davidson%20Edition%20-%20Aramaic",
        "wd_vocalized": f"{title}.{daf}?version=hebrew%7CWilliam%20Davidson%20Edition%20-%20Vocalized%20Aramaic",
        "wd_english": f"{title}.{daf}?version=english%7CWilliam%20Davidson%20Edition%20-%20English",
        "rashi_vilna": f"Rashi_on_{title}.{daf}?version=hebrew%7CVilna%20Edition",
    }
    out = {}
    for k, q in want.items():
        url = "https://www.sefaria.org/api/v3/texts/" + q
        body, info = fetch(url, cache)
        sources[f"sefaria:{k}"] = info
        text = []
        if body:
            try:
                vs = json.loads(body).get("versions", [])
                text = vs[0]["text"] if vs else []
            except Exception:
                text = []
        out[k] = text
    return out


def flatten(x) -> list[str]:
    if isinstance(x, str):
        return [x]
    out = []
    for y in x or []:
        out.extend(flatten(y))
    return out


def mechon_mamre_amud(module: str, daf: str, cache: Path, sources: dict) -> str | None:
    pattern, n = MECHON_MAMRE[module]
    num, side = int(daf[:-1]), daf[-1]
    label = f"דף {heb_number(num)},{'א' if side == 'a' else 'ב'}"
    chunks = []
    for p in range(1, n + 1):
        url = pattern.format(p)
        raw, info = fetch(url, cache, binary=True)
        sources[f"mechonmamre:perek{p}"] = info
        if raw is None:
            continue
        t = raw.decode("utf-8", "replace")
        t = re.sub(r"(?s)<(script|style).*?</\1>", " ", t)
        t = re.sub(r"<[^>]+>", " ", t)
        t = html.unescape(t)
        # Segments start at a "דף X,Y" marker, optionally followed by משנה/גמרא.
        parts = re.split(r"(דף [א-ת]{1,3},[אב])", t)
        for i in range(1, len(parts) - 1, 2):
            if parts[i] == label:
                seg = re.sub(r"^\s*(משנה|גמרא)\s*", " ", parts[i + 1])
                seg = seg.split("toptable")[0]
                chunks.append(seg)
    for k in [k for k in sources if k.startswith("mechonmamre:")]:
        if sources[k].get("status") == "unreachable":
            continue
    return " ".join(chunks) if chunks else None


def dafyomi_amud(module: str, daf: str, cache: Path, sources: dict) -> dict:
    folder, prefix = DAFYOMI_PREFIX[module]
    num, side = int(daf[:-1]), daf[-1]
    url = f"https://www.dafyomi.co.il/{folder}/points/{prefix}-ps-{num:03d}.htm"
    body, info = fetch(url, cache)
    sources["dafyomi:points"] = info
    if not body:
        return {"hebrew": None, "english": None}
    t = re.sub(r"(?s)<(script|style).*?</\1>", " ", body)
    t = re.sub(r"<br\s*/?>|</p>|</div>|</li>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    # Amud b starts at a "3b-----3b" rule or a "(דף ג,ב)" marker.
    m = re.search(rf"{num}b-{{5,}}{num}b|\(דף {heb_number(num)},ב\)", t)
    a_part, b_part = (t[:m.start()], t[m.start():]) if m else (t, "")
    part = a_part if side == "a" else b_part
    heb, eng = [], []
    for line in part.splitlines():
        line = line.strip()
        if not line:
            continue
        letters = len(re.findall(r"[א-ת]", line))
        latin = len(re.findall(r"[A-Za-z]", line))
        if letters > latin:
            heb.append(re.sub(r"\(דף [^)]*\)", " ", line))
        elif latin:
            eng.append(line)
    return {"hebrew": " ".join(heb), "english": "\n".join(eng)}


def soncino_amud(module: str, daf: str, cache: Path, sources: dict) -> str | None:
    url = SONCINO_PDF.get(module)
    if not url:
        return None
    raw, info = fetch(url, cache, binary=True)
    sources["soncino:halakhah.com"] = info
    if raw is None:
        return None
    pdf = cache / "soncino.pdf"
    txt = cache / "soncino.txt"
    if not txt.exists():
        pdf.write_bytes(raw)
        subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], check=True)
    lines = txt.read_text(encoding="utf-8", errors="replace").replace("\f", "\n").splitlines()
    title = SEFARIA_TITLE[module]
    marks = [(i, m.group(1)) for i, ln in enumerate(lines)
             for m in [re.search(rf"Talmud - Mas\. {title} (\d+[ab])\s*$", ln.strip())] if m]
    for k, (i, d) in enumerate(marks):
        if d == daf:
            end = marks[k + 1][0] if k + 1 < len(marks) else len(lines)
            # Soncino's folio headers are approximate, so keep a little context before.
            return "\n".join(lines[max(0, i - 40):end])
    return None


# ----------------------------------------------------------------- report

def run(module: str, daf: str, cache: Path) -> tuple[dict, dict]:
    content = load_module_content(module)
    ours = ours_for(module, daf, content)
    sources: dict = {}
    sef = sefaria_versions(module, daf, cache, sources)
    mm = mechon_mamre_amud(module, daf, cache, sources)
    dy = dafyomi_amud(module, daf, cache, sources)
    son = soncino_amud(module, daf, cache, sources)

    ours_heb = heb_words(" ".join(ours["daftext"]))
    catch = next_amud_first_word(module, daf)
    gem = {
        "sefariaWikisource": word_diff(ours_heb, heb_words(" ".join(flatten(sef["wikisource"]))), catchword=catch),
        "sefariaWdAramaic": word_diff(ours_heb, heb_words(" ".join(flatten(sef["wd_aramaic"]))), catchword=catch),
    }
    if mm:
        gem["mechonMamre"] = word_diff(ours_heb, heb_words(mm), catchword=catch)
    if dy.get("hebrew"):
        gem["dafyomiOutlineQuotes"] = word_diff(ours_heb, heb_words(dy["hebrew"]), catchword=catch)

    # Three-way view: at each place where ours differs from an independent
    # edition, does Sefaria read with us or with them?
    sef_diff_at = {h["oursAt"] for h in gem["sefariaWikisource"]["hunks"] if h["kind"] == "TEXT"}
    for key in ("mechonMamre", "dafyomiOutlineQuotes"):
        for h in gem.get(key, {}).get("hunks", []):
            h["sefariaSidesWithOurs"] = h["oursAt"] not in sef_diff_at

    # Vocalized he and English per displayed line.
    sef_voc = flatten(sef["wd_vocalized"])
    sef_en = flatten(sef["wd_english"])
    voc_ours = heb_words(" ".join(ln.get("he", "") for ln in ours["lines"]))
    vocalized = word_diff(voc_ours, heb_words(" ".join(sef_voc)), catchword=catch)
    en_rows = []
    for ln in ours["lines"]:
        ref = ln.get("sefariaRef") or ""
        en_rows.append(ln)
    en_ours = [en_norm(ln.get("en", "")) for ln in ours["lines"]]
    en_sef = [en_norm(s) for s in sef_en]
    en_missing = [i for i, s in enumerate(en_sef) if s and not any(s in o or o in s for o in en_ours if o)]
    en_extra = [i for i, o in enumerate(en_ours) if o and not any(o in s or s in o for s in en_sef)]
    lit_ours = [en_norm(ln.get("en_lit", "")) for ln in ours["lines"]]
    lit_sef = [bold_text(s) for s in sef_en]
    lit_bad = [i for i, o in enumerate(lit_ours) if o and not any(o == s or o in s for s in lit_sef if s)]
    english = {
        "segmentsOurs": len(en_ours),
        "segmentsSefaria": len(en_sef),
        "sefariaSegmentsNotShown": [{"index": i, "text": en_sef[i][:160]} for i in en_missing],
        "oursNotInSefaria": [{"line": ours["lines"][i].get("id"), "text": en_ours[i][:160]} for i in en_extra],
        "enLitNotFromSefariaBold": [{"line": ours["lines"][i].get("id"), "text": lit_ours[i][:160]} for i in lit_bad],
    }

    rashi_ours = heb_words(" ".join(ours["rashi"]), drop_parens=True)
    rashi = {"sefariaVilna": word_diff(rashi_ours, heb_words(" ".join(flatten(sef["rashi_vilna"])), drop_parens=True),
                                       catchword=next_amud_first_word(module, daf, rashi=True))}

    flags = []

    def add(layer, against, hunks, severity_for_text="FLAG"):
        for h in hunks:
            sev = {"CATCHWORD": "BENIGN", "ABBREVIATION": "BENIGN", "LABEL": "BENIGN",
                   "SPELLING": "BENIGN", "ORDER": "BENIGN"}.get(h["kind"], severity_for_text)
            flags.append({"layer": layer, "against": against, "severity": sev, **h})

    add("gemara-hebrew", "sefariaWikisource", gem["sefariaWikisource"]["hunks"])
    add("gemara-hebrew", "sefariaWdAramaic", gem["sefariaWdAramaic"]["hunks"], "VARIANT")
    add("gemara-vocalized", "sefariaWdVocalized", vocalized["hunks"])
    add("rashi-hebrew", "sefariaVilna", rashi["sefariaVilna"]["hunks"])
    for key in ("mechonMamre", "dafyomiOutlineQuotes"):
        # An outline that skips words is not a disagreement; only replacements are.
        hunks = [h for h in gem.get(key, {}).get("hunks", []) if not (key == "dafyomiOutlineQuotes" and h["op"] == "delete")]
        add("gemara-hebrew", key, hunks, "VARIANT")
    for row in english["oursNotInSefaria"]:
        flags.append({"layer": "gemara-english", "against": "sefariaWdEnglish", "severity": "FLAG", "kind": "TEXT", **row})
    for row in english["sefariaSegmentsNotShown"]:
        flags.append({"layer": "gemara-english", "against": "sefariaWdEnglish", "severity": "FLAG", "kind": "MISSING", "missing": row})
    for row in english["enLitNotFromSefariaBold"]:
        flags.append({"layer": "literal-english", "against": "sefariaWdEnglishBold", "severity": "FLAG", "kind": "TEXT", **row})

    report = {
        "schemaVersion": "1.0",
        "module": module,
        "daf": daf,
        "generatedAt": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "tool": "scripts/external_source_check.py",
        "sources": {k: {kk: vv for kk, vv in v.items() if kk != "sha256"} | ({"sha256": v["sha256"][:16]} if v.get("sha256") else {}) for k, v in sorted(sources.items())},
        "independentSourcesAvailable": {
            "mechonMamre": mm is not None,
            "dafyomiOutline": bool(dy.get("hebrew")),
            "soncinoEnglish": son is not None,
            "wikisourceDirect": False,
        },
        "notes": [
            "he.wikisource.org rate-limits this environment (HTTP 429); its Talmud text is still compared through Sefaria's imported 'Wikisource Talmud Bavli' version.",
            "Comparison is consonantal and word level: vowels, punctuation, quotation marks and short parenthetical verse references are ignored.",
            "The dafyomi.co.il outline quotes the Gemara in sections and may skip words, so its coverage figure is the meaningful one, not agreement.",
            "FLAG: ours differs from Sefaria in the same version family (a possible repository error). VARIANT: another edition reads differently; the 'Sefaria sides with ours' column shows whether Sefaria agrees with us there. BENIGN: an abbreviation written out in full, a plene or defective spelling (yod or vav only), a heading label such as 'matni', a passage in a different order, or the Vilna catchword (the next amud's first word printed at the foot of the page).",
        ],
        "gemaraHebrew": gem,
        "gemaraVocalized": vocalized,
        "english": english,
        "rashiHebrew": rashi,
        "flags": flags,
        "flagCount": sum(1 for f in flags if f["severity"] == "FLAG"),
        "benignCount": sum(1 for f in flags if f["severity"] == "BENIGN"),
        "variantCount": sum(1 for f in flags if f["severity"] == "VARIANT"),
        "reviewerChecks": None,
    }
    packet = {
        "module": module,
        "daf": daf,
        "purpose": "Meaning-level external check. Judge our layers against the Hebrew first; use the third-party texts as independent witnesses.",
        "ourGemaraLines": [{"id": ln.get("id"), "vilnaLine": ln.get("vilna_line"), "he": ln.get("he"), "en": en_norm(ln.get("en", "")), "en_lit": ln.get("en_lit")} for ln in ours["lines"]],
        "ourRashi": [{"id": r.get("id"), "vilnaLine": r.get("vilnaLine"), "he": r.get("he"), "en": r.get("en")} for r in ours["record"].get("rashiLines", [])],
        "ourDafSummary": ours["record"].get("summary"),
        "ourSugyot": [{"id": s["id"], "lineRange": s.get("lineRange"), "title": s.get("display", {}).get("title"), "oneLine": s.get("display", {}).get("oneLine"), "shortSummary": s.get("display", {}).get("shortSummary")} for s in ours["record"]["sugyot"]],
        "sefariaRashiVilna": flatten(sef["rashi_vilna"]),
        "soncinoEnglishPages": son,
        "dafyomiOutlineEnglish": dy.get("english"),
        "mechonMamreHebrew": mm,
        "mechanicalFlags": flags,
    }
    return report, packet


def write_markdown(report: dict) -> str:
    d = report["daf"]
    L = [f"# External source check: {report['module'].title()} {d}", "",
         f"Generated {report['generatedAt']} by `{report['tool']}`.", "",
         f"Possible repository errors (FLAG): {report['flagCount']}. Edition variants: {report['variantCount']}. Benign (abbreviation, spelling, label, order, catchword): {report['benignCount']}.", ""]
    L += ["## Gemara Hebrew (consonants, word level)", "",
          "| Compared with | Our words | Their words | Matched | Agreement | Differences |",
          "|---|---|---|---|---|---|"]
    names = {"sefariaWikisource": "Sefaria (Wikisource Talmud Bavli)",
             "sefariaWdAramaic": "Sefaria (William Davidson Aramaic)",
             "mechonMamre": "Mechon Mamre (independent edition)",
             "dafyomiOutlineQuotes": "Kollel Iyun Hadaf outline quotes"}
    for k, v in report["gemaraHebrew"].items():
        L.append(f"| {names.get(k, k)} | {v['oursWords']} | {v['theirWords']} | {v['matchedWords']} | {v['agreement']:.1%} | {v['hunkCount']} |")
    L.append("")
    for k, v in report["gemaraHebrew"].items():
        if not v["hunks"]:
            continue
        L += [f"### Where ours differs from {names.get(k, k)}", "",
              "| After | Ours | Theirs | Kind | Sefaria sides with ours |", "|---|---|---|---|---|"]
        for h in v["hunks"][:25]:
            side = "" if "sefariaSidesWithOurs" not in h else ("yes" if h["sefariaSidesWithOurs"] else "no")
            L.append(f"| {h['context'] or '(start)'} | {h['ours'] or '(none)'} | {h['theirs'] or '(none)'} | {h['kind'].lower()} | {side} |")
        L.append("")
    v = report["gemaraVocalized"]
    L += ["## Vocalized Hebrew shown in the app", "",
          f"Against Sefaria William Davidson Vocalized: {v['agreement']:.1%} agreement, {v['hunkCount']} differences.", ""]
    e = report["english"]
    L += ["## English", "",
          f"Our segments: {e['segmentsOurs']}. Sefaria segments: {e['segmentsSefaria']}.",
          f"Our English not found in Sefaria: {len(e['oursNotInSefaria'])}. Sefaria segments not shown: {len(e['sefariaSegmentsNotShown'])}. Literal lines not taken from Sefaria's bold text: {len(e['enLitNotFromSefariaBold'])}.", ""]
    r = report["rashiHebrew"]["sefariaVilna"]
    L += ["## Rashi Hebrew", "",
          f"Against Sefaria Rashi (Vilna Edition): {r['agreement']:.1%} agreement, {r['hunkCount']} differences.", ""]
    if r["hunks"]:
        L += ["| After | Ours | Sefaria | Kind |", "|---|---|---|---|"]
        for h in r["hunks"][:25]:
            L.append(f"| {h['context'] or '(start)'} | {h['ours'] or '(none)'} | {h['theirs'] or '(none)'} | {h['kind'].lower()} |")
        L.append("")
    rc = report.get("reviewerChecks")
    if rc:
        L += ["## Reader checks against independent sources", ""]
        for sec, title in (("translation", "English against the Hebrew and the Soncino translation"),
                           ("writeups", "Learning write-ups against the independent outline"),
                           ("rashiEnglish", "Rashi English against the Hebrew Rashi"),
                           ("hebrewVariants", "Hebrew variants")):
            items = rc.get(sec) or []
            L += [f"### {title}", ""]
            if not items:
                L += ["No discrepancies found.", ""]
                continue
            L += ["| Where | Ours | Sefaria | Third party | Verdict |", "|---|---|---|---|---|"]
            for it in items:
                cells = [str(it.get(c, "")).replace("|", "/").replace("\n", " ") for c in ("where", "ours", "sefaria", "thirdParty", "verdict")]
                L.append("| " + " | ".join(cells) + " |")
            L.append("")
        if rc.get("summary"):
            L += ["### Reader summary", "", rc["summary"], ""]
    L += ["## Sources", ""]
    for k, s in report["sources"].items():
        L.append(f"- {k}: {s.get('status')} {s.get('url')}")
    L += ["", "## Notes", ""] + [f"- {n}" for n in report["notes"]] + [""]
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--daf", required=True)
    ap.add_argument("--cache", default="/tmp/mysugya-external-cache")
    ap.add_argument("--out-dir", default=str(REPORT_DIR))
    ap.add_argument("--reviewer-packet", help="write the meaning-check packet here (not committed)")
    ap.add_argument("--merge-review", help="merge an isolated reviewer's verdict JSON into the report")
    args = ap.parse_args()
    if args.module not in SEFARIA_TITLE:
        print(f"unsupported module {args.module}", file=sys.stderr)
        return 2
    if not re.fullmatch(r"\d{1,3}[ab]", args.daf):
        print("--daf must look like 3a", file=sys.stderr)
        return 2
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    jpath = out_dir / f"{args.module}-{args.daf}.json"
    mpath = out_dir / f"{args.module}-{args.daf}.md"
    if args.merge_review:
        report = json.loads(jpath.read_text(encoding="utf-8"))
        report["reviewerChecks"] = json.loads(Path(args.merge_review).read_text(encoding="utf-8"))
    else:
        report, packet = run(args.module, args.daf, Path(args.cache))
        if args.reviewer_packet:
            Path(args.reviewer_packet).write_text(json.dumps(packet, ensure_ascii=False, indent=1), encoding="utf-8")
        if jpath.exists():
            old = json.loads(jpath.read_text(encoding="utf-8"))
            report["reviewerChecks"] = old.get("reviewerChecks")
    jpath.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    mpath.write_text(write_markdown(report), encoding="utf-8")
    print(f"{args.daf}: flags={report['flagCount']} variants={report['variantCount']} -> {mpath.relative_to(ROOT) if mpath.is_relative_to(ROOT) else mpath}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
