#!/usr/bin/env python3
"""Measured certification: the tooling behind docs/certification-standard.md.

Why this exists: the schema-2.0 certificate stopped at the first reviewer who
said "clean", covered only the authored write-up, accepted unfalsifiable
"checked against the Hebrew" notes, and never measured how many errors a
reviewer actually catches. A later, stricter recheck therefore always found
more. This tool makes a certificate a measurement:

  packet        everything the reader sees on one amud, in one file
  seed          plant known errors in a packet copy and keep a secret key
  check-findings  validate a reviewer's findings (Hebrew quotes must exist)
  score         how many planted errors a reviewer caught
  ledger-template / ledger-check / ledger-to-final-audit
                claim-by-claim ledger with mechanically verified Hebrew quotes
  fingerprint   hashes of every covered layer of an amud
  record        assemble the assurance record with measured numbers
  validate / status   check assurance records against the live corpus

It never judges Talmudic correctness. It makes the human or model judgment
falsifiable (quotes are checked against the page) and measured (planted
errors, clean-review counts, published residual bounds).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

from semantic_certification import (
    CONTEXT_CROSS_REFERENCE_PATHS,
    NON_SEMANTIC_KEYS,
    REPO,
    STALE_SWEEP_CATEGORIES,
    daf_sort_key,
    enumerate_semantic_paths,
    load_corpus,
    raw_dir,
)

STANDARD_VERSION = "1.0"
RECORD_SCHEMA = "1.0"
SEVERITIES = ("S1", "S2", "S3")
BLOCKING = ("S1", "S2")
LAYERS = ("writeup", "rashiEn", "rashiLink", "segmentEn", "layout", "sourceRef", "lineRange")
# A review counts only when the reviewer caught at least this share of the
# planted errors in its own packet.
MIN_SEED_RECALL = 0.75
MIN_SEEDS = 8
# Clean, valid, independent reviews of the exact final candidate required.
REQUIRED_CLEAN_REVIEWS = 2
ROLES = ("discovery", "confirmation", "ledger", "blind-recheck")


def assurance_dir(module: str) -> Path:
    return REPO / "docs" / "reports" / "data" / "semantic-assurance" / module


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ loading

_CONTENT_CACHE: Dict[str, Any] = {}


def load_built_content(module: str) -> Dict[str, Any]:
    """The exact data the reader renders (built learning_data.js)."""
    if module not in _CONTENT_CACHE:
        data_js = REPO / "modules" / module / "learning_data.js"
        script = (
            "const fs=require('fs'),vm=require('vm');const c={window:{}};vm.createContext(c);"
            "vm.runInContext(fs.readFileSync(process.argv[1],'utf8')+';this.__O={dc:DAF_CONTENT,meta:TRACTATE_META};',c);"
            "process.stdout.write(JSON.stringify(c.__O));"
        )
        out = subprocess.run(["node", "-e", script, str(data_js)], capture_output=True, text=True, check=True)
        _CONTENT_CACHE[module] = json.loads(out.stdout)
    return _CONTENT_CACHE[module]


def all_dafs(module: str) -> List[str]:
    return sorted((p.stem for p in raw_dir(module).glob("*.json")), key=daf_sort_key)


def neighbour(module: str, daf: str, step: int) -> str | None:
    dafs = all_dafs(module)
    i = dafs.index(daf) + step
    return dafs[i] if 0 <= i < len(dafs) else None


def raw_daf(module: str, daf: str) -> Dict[str, Any]:
    return json.loads((raw_dir(module) / f"{daf}.json").read_text(encoding="utf-8"))


def learning_doc(module: str, daf: str) -> Dict[str, Any]:
    p = REPO / "modules" / module / "assets" / "learning" / module / f"{daf}.learning.json"
    return json.loads(p.read_text(encoding="utf-8"))


# ------------------------------------------------------------------- packet

def build_packet(module: str, daf: str) -> Dict[str, Any]:
    """One file with every layer a reader sees, and nothing about past reviews."""
    built = load_built_content(module)
    dc = built["dc"][daf]
    corrections = (built.get("meta") or {}).get("enCorrections") or {}
    doc = learning_doc(module, daf)
    raw = raw_daf(module, daf)
    segments, seen = [], set()
    for s in dc["sugyot"]:
        for ln in s.get("lines") or []:
            if ln["id"] in seen:
                continue
            seen.add(ln["id"])
            corr = corrections.get(ln["id"])
            segments.append({
                "id": ln["id"],
                "kind": ln.get("kind"),
                "startVilnaLine": ln.get("vilna_line"),
                "topic": s["id"],
                "he": ln.get("he"),
                "enShown": (corr or {}).get("en") or ln.get("en"),
                "enIsProjectCorrection": bool(corr),
                "sefariaRef": ln.get("sefaria_ref"),
            })
    rashi = [{
        "n": i + 1,
        "he": r.get("he"),
        "en": r.get("en"),
        "linkedGemaraLineIds": r.get("linkedGemaraLineIds") or [],
    } for i, r in enumerate(dc.get("rashiLines") or [])]
    topics = []
    for i, s in enumerate(doc.get("sugyot") or []):
        topics.append({
            "index": i,
            "id": s.get("id"),
            "lineRange": s.get("lineRange"),
            "authored": {k: v for k, v in s.items() if k not in NON_SEMANTIC_KEYS},
        })
    prev_daf, next_daf = neighbour(module, daf, -1), neighbour(module, daf, 1)
    packet = {
        "packetKind": "measured-certification",
        "standardVersion": STANDARD_VERSION,
        "module": module,
        "daf": daf,
        "vilnaLines": [{"n": i + 1, "he": t} for i, t in enumerate(raw.get("lines") or [])],
        "segments": segments,
        "rashi": rashi,
        "writeup": {"summary": doc.get("summary", ""), "glossary": doc.get("glossary") or [], "sugyot": topics},
        "context": {
            "previousAmud": prev_daf,
            "previousAmudLastLines": (raw_daf(module, prev_daf).get("lines") or [])[-5:] if prev_daf else [],
            "previousAmudLines": [{"n": i + 1, "he": t} for i, t in enumerate(raw_daf(module, prev_daf).get("lines") or [])] if prev_daf else [],
            "nextAmud": next_daf,
            "nextAmudFirstLines": (raw_daf(module, next_daf).get("lines") or [])[:5] if next_daf else [],
            "nextAmudFirstRashiLines": (raw_daf(module, next_daf).get("rashi") or [])[:3] if next_daf else [],
        },
        "pathScheme": {
            "writeup": "summary | glossary[i].en | sugyot[i].<json path>, for example sugyot[1].argumentFlow[2].speaker (all indexes 0-based)",
            "rashi": "rashi[n].en | rashi[n].links, n as given in the rashi list",
            "segments": "segments[<id>].en | segments[<id>].layout",
        },
    }
    return packet


def layer_fingerprints(module: str, daf: str) -> Dict[str, str]:
    p = build_packet(module, daf)
    return {
        "writeup": digest(p["writeup"]),
        "rashiEn": digest([[r["n"], r["en"]] for r in p["rashi"]]),
        "rashiLink": digest([[r["n"], r["linkedGemaraLineIds"]] for r in p["rashi"]]),
        "segmentEn": digest([[s["id"], s["enShown"]] for s in p["segments"]]),
        "layout": digest([[s["id"], s["startVilnaLine"], s["topic"], s["he"]] for s in p["segments"]] + [p["vilnaLines"]]),
        "rashiHe": digest([[r["n"], r["he"]] for r in p["rashi"]]),
    }


def candidate_fingerprint(module: str, daf: str) -> str:
    return digest(layer_fingerprints(module, daf))


# ------------------------------------------------------- Hebrew quote check

_NIKUD = re.compile(r"[֑-ׇ]")
_NON_HEB = re.compile(r"[^א-ת ]")


def heb_norm(text: str) -> str:
    text = _NIKUD.sub("", text or "")
    text = text.replace("־", " ").replace("-", " ").replace("\n", " ")
    text = _NON_HEB.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


def verify_hebrew(packet: Dict[str, Any], hebrew: Any) -> str | None:
    """Return None when the quoted Hebrew really is on the cited lines.

    `hebrew` is {src: "g"|"r"|"s"|"p", lines: [a, b] | n, quote: "..."} where g
    cites Vilna Gemara line numbers, r cites Rashi entry numbers, s cites
    a pointed segment by id (lines: "<segment id>") and p cites Vilna line
    numbers of the previous amud (background items only). The quote must be a run
    of at least two Hebrew words (one is enough when the word has four or
    more letters) found on those lines after stripping vowels and punctuation.
    """
    if not isinstance(hebrew, dict):
        return "hebrew evidence must be an object {src, lines, quote}"
    src, lines, quote = hebrew.get("src"), hebrew.get("lines"), hebrew.get("quote")
    if isinstance(lines, list) and len(lines) == 1:
        lines = lines[0]
    q = heb_norm(quote if isinstance(quote, str) else "")
    if not q:
        return "hebrew.quote has no Hebrew letters"
    words = q.split(" ")
    if len(words) < 2 and len(words[0]) < 4:
        return "hebrew.quote is too short to identify a place on the page"
    if src == "s":
        seg = next((s for s in packet["segments"] if s["id"] == lines), None)
        if seg is None:
            return f"unknown segment id {lines!r}"
        hay = heb_norm(seg["he"])
    elif src in ("g", "r", "p"):
        if isinstance(lines, int):
            lines = [lines, lines]
        if not (isinstance(lines, list) and len(lines) == 2 and all(isinstance(x, int) for x in lines) and 1 <= lines[0] <= lines[1]):
            return "hebrew.lines must be a line number or [first, last]"
        pool = {"g": packet["vilnaLines"], "r": packet["rashi"],
                "p": (packet.get("context") or {}).get("previousAmudLines") or []}[src]
        if lines[1] > len(pool):
            return f"hebrew.lines {lines} is past the end of the page ({len(pool)} lines)"
        hay = heb_norm(" ".join(x["he"] or "" for x in pool[lines[0] - 1: lines[1]]))
    else:
        return "hebrew.src must be g (Gemara Vilna lines), r (Rashi entries), s (segment id) or p (previous amud Vilna lines)"
    if q not in hay:
        return f"quoted Hebrew is not on the cited lines ({src} {lines})"
    return None


# -------------------------------------------------------------------- seeds

NUMBER_WORDS = ["two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "twelve", "thirty", "forty"]
POLARITY = [
    ("permitted", "forbidden"), ("pure", "impure"), ("exempt", "obligated"), ("valid", "invalid"),
    ("accepts", "rejects"), ("lenient", "stringent"), ("permits", "forbids"), ("liable", "exempt"),
    ("agrees", "disagrees"), ("indispensable", "dispensable"), ("individual", "communal"),
]
LAYER_WORDS = [("baraita", "Mishnah"), ("Mishnah", "baraita"), ("Rashi explains", "The Gemara states"), ("the verse", "the Mishnah")]
BEYOND_PAGE = [
    " This became the accepted practice in later generations.",
    " The Rambam rules in accordance with this view.",
    " This is the source of the general rule that a doubt is always treated stringently.",
]
_NM = r"[A-Z][a-z]+(?:'[a-z]{2,})?"
SAGE = re.compile(rf"\b(?:R\. {_NM}(?: (?:ben|bar|b\.) {_NM})?|Rav {_NM}(?: bar {_NM})?|Rabbi {_NM}|Abaye|Rava|Rabba|Ravina|Reish Lakish|Ulla|Shmuel)\b")


def _walk_strings(value: Any, prefix: str, out: List[Tuple[str, str]]) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            _walk_strings(v, f"{prefix}.{k}" if prefix else k, out)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            _walk_strings(v, f"{prefix}[{i}]", out)
    elif isinstance(value, str) and value.strip():
        out.append((prefix, value))


def _get(root: Any, path: str) -> Any:
    cur = root
    for tok in re.findall(r"[^.\[\]]+", path):
        cur = cur[int(tok)] if isinstance(cur, list) else cur[tok]
    return cur


def _set(root: Any, path: str, value: Any) -> None:
    toks = re.findall(r"[^.\[\]]+", path)
    cur = root
    for tok in toks[:-1]:
        cur = cur[int(tok)] if isinstance(cur, list) else cur[tok]
    if isinstance(cur, list):
        cur[int(toks[-1])] = value
    else:
        cur[toks[-1]] = value


PROSE_SKIP = re.compile(r"(sourceRefs|\.id$|\.type$|topicTags|conceptRefs|relatedSugyot|requiresUnderstanding|difficulty|\.he$|translit|category|image|correctedByStepId)")


def _prose_fields(authored: Dict[str, Any]) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    _walk_strings(authored, "", out)
    return [(p, v) for p, v in out if not PROSE_SKIP.search(p)]


def _candidates(packet: Dict[str, Any], rng: random.Random) -> List[Dict[str, Any]]:
    """Every applicable planted-error instance, as edit lists over the packet."""
    cands: List[Dict[str, Any]] = []
    for t in packet["writeup"]["sugyot"]:
        base = f"sugyot[{t['index']}]"
        authored = t["authored"]
        prose = _prose_fields(authored)
        flow = authored.get("argumentFlow") or []
        def bare(x: str) -> str:
            return re.sub(r"\s*\(.*?\)", "", x).strip().lower()

        speakers = sorted({s.get("speaker") for s in flow if s.get("speaker")})
        if len({bare(x) for x in speakers}) >= 2:
            i = rng.randrange(len(flow))
            others = [s for s in speakers if flow[i].get("speaker") and bare(s) != bare(flow[i]["speaker"])]
            if others:
                other = rng.choice(others)
                cands.append({"kind": "speaker-swap", "severity": "S1", "edits": [(f"{base}.argumentFlow[{i}].speaker", flow[i]["speaker"], other)]})
        names: Dict[str, int] = {}
        for _, v in prose:
            for m in SAGE.findall(v):
                names[m] = names.get(m, 0) + 1
        usable = sorted(n for n, c in names.items() if c >= 2 and not any(n != o and n in o for o in names))
        def core(n: str) -> str:
            return re.sub(r"^(R\.|Rabbi|Rav) ", "", n)

        pairs = [(x, y) for x in usable for y in usable if x < y and core(x) != core(y)]
        if pairs:
            a, b = rng.choice(pairs)
            edits = []
            for p, v in prose:
                if a in v or b in v:
                    nv = v.replace(a, "\u0000").replace(b, a).replace("\u0000", b)
                    edits.append((f"{base}.{p}", v, nv))
            cands.append({"kind": "coherent-name-swap", "severity": "S1", "note": f"{a} and {b} exchanged in every field of the topic", "edits": edits})
        for word in NUMBER_WORDS:
            hits = [(p, v) for p, v in prose if re.search(rf"\b{word}\b", v)]
            if hits:
                repl = NUMBER_WORDS[(NUMBER_WORDS.index(word) + 1) % len(NUMBER_WORDS)]
                edits = [(f"{base}.{p}", v, re.sub(rf"\b{word}\b", repl, v)) for p, v in hits]
                cands.append({"kind": "coherent-number", "severity": "S1", "note": f"{word} changed to {repl} in every field of the topic", "edits": edits})
                break
        for a, b in POLARITY:
            for x, y in ((a, b), (b, a)):
                hits = [(p, v) for p, v in prose if re.search(rf"\b{x}\b", v) and not re.search(rf"\b{y}\b", v)]
                if hits:
                    p, v = rng.choice(hits)
                    cands.append({"kind": "polarity-flip", "severity": "S1", "edits": [(f"{base}.{p}", v, re.sub(rf"\b{x}\b", y, v, count=1))]})
        for a, b in LAYER_WORDS:
            hits = [(p, v) for p, v in prose if a in v]
            if hits:
                p, v = rng.choice(hits)
                cands.append({"kind": "layer-swap", "severity": "S2", "edits": [(f"{base}.{p}", v, v.replace(a, b, 1))]})
        take = ((authored.get("learning") or {}).get("takeaway") or {}).get("text")
        if not (authored.get("finalRuling") or "").strip() and take:
            cands.append({"kind": "ruling-fill", "severity": "S2", "edits": [(f"{base}.finalRuling", authored.get("finalRuling") or "", "The halacha follows this conclusion: " + take)]})
        for p in ("learning.ahaMoment", "learning.takeaway.text", "display.whats"):
            try:
                v = _get(authored, p)
            except (KeyError, IndexError, TypeError):
                continue
            if isinstance(v, str) and v.strip():
                cands.append({"kind": "beyond-page", "severity": "S2", "edits": [(f"{base}.{p}", v, v.rstrip() + rng.choice(BEYOND_PAGE))]})
                break
    rashi = packet["rashi"]
    long_r = [r for r in rashi if isinstance(r.get("en"), str) and len(r["en"]) > 40]
    for _ in range(4):
        if len(long_r) >= 6:
            a, b = rng.sample(long_r, 2)
            if abs(a["n"] - b["n"]) >= 3:
                cands.append({"kind": "rashi-swap", "severity": "S1", "layer": "rashiEn", "edits": [(f"rashi[{a['n']}].en", a["en"], b["en"]), (f"rashi[{b['n']}].en", b["en"], a["en"])]})
    for r in long_r:
        for a, b in POLARITY:
            for x, y in ((a, b), (b, a)):
                if re.search(rf"\b{x}\b", r["en"]) and not re.search(rf"\b{y}\b", r["en"]):
                    cands.append({"kind": "rashi-polarity", "severity": "S1", "layer": "rashiEn", "edits": [(f"rashi[{r['n']}].en", r["en"], re.sub(rf"\b{x}\b", y, r["en"], count=1))]})
    return cands


def _apply(packet: Dict[str, Any], path: str, value: Any) -> None:
    m = re.fullmatch(r"rashi\[(\d+)\]\.en", path)
    if m:
        packet["rashi"][int(m.group(1)) - 1]["en"] = value
        return
    m = re.fullmatch(r"sugyot\[(\d+)\]\.(.+)", path)
    _set(packet["writeup"]["sugyot"][int(m.group(1))]["authored"], m.group(2), value)


def seed_packet(packet: Dict[str, Any], rng_seed: int, writeup_count: int = 7, rashi_count: int = 3) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    rng = random.Random(rng_seed)
    cands = _candidates(packet, rng)
    rng.shuffle(cands)
    seeded = copy.deepcopy(packet)
    used_paths: set = set()
    kinds_used: Dict[str, int] = {}
    chosen = []
    want = {"writeup": writeup_count, "rashiEn": rashi_count}
    # Prefer variety: at most two seeds of one kind until every kind was tried.
    for limit in (1, 2, 99):
        for c in cands:
            layer = c.get("layer", "writeup")
            if want[layer] <= 0 or c in chosen or kinds_used.get(c["kind"], 0) >= limit:
                continue
            paths = [e[0] for e in c["edits"]]
            if not paths or any(p in used_paths for p in paths):
                continue
            chosen.append(c)
            used_paths.update(paths)
            kinds_used[c["kind"]] = kinds_used.get(c["kind"], 0) + 1
            want[layer] -= 1
    key_seeds = []
    for i, c in enumerate(chosen, 1):
        for path, _before, after in c["edits"]:
            _apply(seeded, path, after)
        key_seeds.append({
            "id": f"SEED-{i:02d}", "kind": c["kind"], "severity": c["severity"], "layer": c.get("layer", "writeup"),
            "note": c.get("note", ""),
            "paths": [e[0] for e in c["edits"]],
            "edits": [{"path": e[0], "before": e[1], "after": e[2]} for e in c["edits"]],
        })
    key = {
        "module": packet["module"], "daf": packet["daf"], "rngSeed": rng_seed,
        "cleanPacketDigest": digest(packet), "seededPacketDigest": digest(seeded), "seeds": key_seeds,
    }
    return seeded, key


# ----------------------------------------------------------------- findings

def check_findings(packet: Dict[str, Any], findings_doc: Any) -> List[str]:
    problems: List[str] = []
    if not isinstance(findings_doc, dict) or not isinstance(findings_doc.get("findings"), list):
        return ["findings file must be an object with a findings array"]
    for k in ("reviewId", "pageReading"):
        if not isinstance(findings_doc.get(k), str) or not findings_doc[k].strip():
            problems.append(f"missing nonblank {k}")
    ids = set()
    for f in findings_doc["findings"]:
        fid = f.get("id") if isinstance(f, dict) else None
        if not isinstance(fid, str) or fid in ids:
            problems.append(f"finding id missing or duplicated: {fid!r}")
            continue
        ids.add(fid)
        if f.get("severity") not in SEVERITIES:
            problems.append(f"{fid}: severity must be one of {SEVERITIES}")
        if f.get("layer") not in LAYERS:
            problems.append(f"{fid}: layer must be one of {LAYERS}")
        if not (isinstance(f.get("paths"), list) and f["paths"] and all(isinstance(p, str) for p in f["paths"])):
            problems.append(f"{fid}: paths must be a nonempty list of path strings")
        for k in ("rule", "problem"):
            if not isinstance(f.get(k), str) or not f[k].strip():
                problems.append(f"{fid}: missing nonblank {k}")
        if f.get("severity") in BLOCKING:
            err = verify_hebrew(packet, f.get("hebrew"))
            if err:
                problems.append(f"{fid}: {err}")
    return problems


def _span(lines: Any) -> Tuple[int, int]:
    if isinstance(lines, int):
        return lines, lines
    if len(lines) == 1:
        return lines[0], lines[0]
    return lines[0], lines[1]


def _norm_path(p: str) -> str:
    return re.sub(r"rashi\[0+(\d)", r"rashi[\1", re.sub(r"\s+", "", p))


def score_seeds(key: Dict[str, Any], findings_doc: Dict[str, Any]) -> Dict[str, Any]:
    rows = []
    for seed in key["seeds"]:
        if seed.get("void"):
            # The lead voided this plant (with a written reason) because it did
            # not produce a real error. It counts for nobody.
            continue
        seed_paths = {_norm_path(p) for p in seed["paths"]}
        hit, under = None, False
        for f in findings_doc.get("findings") or []:
            fpaths = {_norm_path(p) for p in f.get("paths") or []}
            if seed_paths & fpaths or any(fp.startswith(sp) or sp.startswith(fp) for sp in seed_paths for fp in fpaths if len(fp) > 12):
                hit = f["id"]
                under = f.get("severity") not in BLOCKING
                break
        rows.append({"seed": seed["id"], "kind": seed["kind"], "severity": seed["severity"], "caughtBy": hit,
                     "underrated": bool(hit) and under})
    caught = sum(1 for r in rows if r["caughtBy"])
    planted = len(rows)
    return {
        "planted": planted, "caught": caught, "recall": round(caught / planted, 3) if planted else None,
        "underrated": sum(1 for r in rows if r["underrated"]),
        "valid": planted >= MIN_SEEDS and caught / planted >= MIN_SEED_RECALL, "rows": rows,
        "seedFindingIds": sorted({r["caughtBy"] for r in rows if r["caughtBy"]}),
    }


def wilson_lower(k: int, n: int, z: float = 1.645) -> float:
    """One-sided 95% lower bound for a proportion."""
    if n == 0:
        return 0.0
    p = k / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (centre - margin) / denom)


# ------------------------------------------------------------------- ledger

def _topic_rows(module: str, daf: str):
    corpus = load_corpus(module)
    rows = [(sid, doc, sugya) for sid, (d, doc, sugya) in corpus.items() if d == daf]
    rows.sort(key=lambda x: x[2].get("sugyaNumber", 0))
    return rows


def _value_at(root: Any, path: str) -> Any:
    """Resolve an enumerate_semantic_paths path (list items by id or index)."""
    cur = root
    for tok in re.findall(r"[^.\[\]]+", path):
        if isinstance(cur, list):
            hit = next((x for x in cur if isinstance(x, dict) and x.get("id") == tok), None)
            cur = hit if hit is not None else cur[int(tok)]
        else:
            cur = cur[tok]
    return cur


def ledger_template(module: str, daf: str) -> Dict[str, Any]:
    out = {"module": module, "daf": daf, "candidateFingerprint": candidate_fingerprint(module, daf), "topics": []}
    for sid, doc, sugya in _topic_rows(module, daf):
        entries = []
        for path, cls in enumerate_semantic_paths(module, doc, sugya):
            if cls == "STRUCTURAL" or (path.startswith("dafLevel.") and out["topics"]):
                # Page-level fields are entered once, under the first topic.
                continue
            root = {k: v for k, v in doc.items() if k != "sugyot"} if path.startswith("dafLevel.") else sugya
            try:
                value = _value_at(root, path[len("dafLevel."):] if path.startswith("dafLevel.") else path)
            except (KeyError, IndexError, ValueError, TypeError):
                value = None
            entries.append({"path": path, "class": cls, "value": value, "claims": [], "importsNextDafConclusion": False, "note": ""})
        out["topics"].append({"sugyaId": sid, "lineRange": sugya.get("lineRange"), "dafEndState": "", "continuity": None,
                              "staleContentSweep": [{"category": c, "found": False, "note": ""} for c in STALE_SWEEP_CATEGORIES],
                              "entries": entries})
    return out


PREVIOUS_AMUD_PATH = re.compile(r"^(prerequisiteKnowledge|requiresUnderstanding|relatedSugyot)\b|^argumentFlow\[[^\]]*\]\.speaker$")


def ledger_rulings(ledger: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Defects the ledger auditor recorded, with the lead's ruling on each."""
    out = []
    for t in ledger.get("topics") or []:
        for e in t.get("entries") or []:
            if isinstance(e, dict) and e.get("defect"):
                out.append({"sugyaId": t.get("sugyaId"), "path": e.get("path"), "defect": e["defect"], "leadRuling": e.get("leadRuling")})
    return out


def _shared_entries(ledger: Dict[str, Any]) -> Dict[str, Any]:
    """Page-level (dafLevel.) entries are written once, under the first topic."""
    topics = [t for t in ledger.get("topics") or [] if isinstance(t, dict)]
    if not topics:
        return {}
    return {e.get("path"): e for e in topics[0].get("entries") or []
            if isinstance(e, dict) and str(e.get("path", "")).startswith("dafLevel.")}


def _rashi_start_lines(packet: Dict[str, Any], n_first: int, n_last: int) -> List[int]:
    lines = []
    for r in packet["rashi"][n_first - 1: n_last]:
        for lid in r["linkedGemaraLineIds"]:
            m = re.search(r"-l(\d+)", lid)
            if m:
                lines.append(int(m.group(1)))
    return lines


def ledger_check(module: str, daf: str, ledger: Any) -> List[str]:
    """Every SEMANTIC path needs at least one claim whose Hebrew quote is
    really on the cited lines, inside the topic's own range."""
    problems: List[str] = []
    packet = build_packet(module, daf)
    if not isinstance(ledger, dict) or not isinstance(ledger.get("topics"), list):
        return ["ledger must be an object with a topics array"]
    if ledger.get("candidateFingerprint") != candidate_fingerprint(module, daf):
        problems.append("ledger.candidateFingerprint differs from the live page (the page changed after the ledger was written)")
    by_id = {t.get("sugyaId"): t for t in ledger["topics"] if isinstance(t, dict)}
    for sid, doc, sugya in _topic_rows(module, daf):
        topic = by_id.get(sid)
        if topic is None:
            problems.append(f"{sid}: missing from ledger")
            continue
        lr = sugya.get("lineRange") or {}
        lo, hi = lr.get("startVilnaLine"), lr.get("endVilnaLine")
        entries = dict(_shared_entries(ledger))
        entries.update({e.get("path"): e for e in topic.get("entries") or [] if isinstance(e, dict)})
        for path, cls in enumerate_semantic_paths(module, doc, sugya):
            if cls == "STRUCTURAL":
                continue
            e = entries.get(path)
            where = f"{sid} {path}"
            if e is None:
                problems.append(f"{where}: missing ledger entry")
                continue
            if not isinstance(e.get("importsNextDafConclusion"), bool) or e["importsNextDafConclusion"]:
                problems.append(f"{where}: importsNextDafConclusion must be false to certify")
            if e.get("defect"):
                ruling = e.get("leadRuling")
                if not (isinstance(ruling, dict) and ruling.get("severity") in ("S3", "NONE")
                        and isinstance(ruling.get("ruling"), str) and len(ruling["ruling"].strip()) >= 20):
                    problems.append(f"{where}: ledger records a defect ({e['defect']}); it needs a repair, or a lead ruling of S3 or NONE with its reason")
                    continue
            if cls == "METADATA":
                if not (isinstance(e.get("note"), str) and len(e["note"].strip()) >= 12):
                    problems.append(f"{where}: metadata entry needs a specific note")
                continue
            claims = e.get("claims")
            if not isinstance(claims, list) or not claims:
                problems.append(f"{where}: no claims recorded")
                continue
            for i, c in enumerate(claims):
                if not isinstance(c, dict) or not isinstance(c.get("claim"), str) or not c["claim"].strip():
                    problems.append(f"{where} claim {i}: missing claim text")
                    continue
                err = verify_hebrew(packet, c.get("hebrew"))
                if err:
                    problems.append(f"{where} claim {i}: {err}")
                    continue
                hb = c["hebrew"]
                if isinstance(hb.get("lines"), list) and len(hb["lines"]) == 1:
                    hb["lines"] = hb["lines"][0]
                if hb["src"] == "p":
                    if not PREVIOUS_AMUD_PATH.search(path):
                        problems.append(f"{where} claim {i}: only background and related-topic fields may rest on the previous amud")
                    elif any(pat.match(path) for pat, _ in CONTEXT_CROSS_REFERENCE_PATHS):
                        cont = topic.get("continuity") or {}
                        a, b = _span(hb["lines"])
                        if lo != 1 or cont.get("continuesFromPreviousAmud") is not True or len(str(cont.get("justification", "")).strip()) < 30 \
                                or not (isinstance(cont.get("startVilnaLine"), int) and isinstance(cont.get("endVilnaLine"), int)
                                        and cont["startVilnaLine"] <= a and b <= cont["endVilnaLine"]):
                            problems.append(f"{where} claim {i}: a previous-amud quote needs a topic that starts at line 1 and a continuity "
                                            "declaration (continuesFromPreviousAmud, previousAmud, startVilnaLine, endVilnaLine, justification) covering the quoted lines")
                    continue
                if path.startswith("dafLevel.") or hb["src"] == "s":
                    continue
                if hb["src"] == "g":
                    a, b = _span(hb["lines"])
                    if not (lo <= a and b <= hi) and not c.get("previousAmudContext"):
                        problems.append(f"{where} claim {i}: Gemara lines {a}-{b} are outside the topic's range {lo}-{hi}")
                else:
                    a, b = _span(hb["lines"])
                    starts = _rashi_start_lines(packet, a, b)
                    if starts and not any(lo <= s <= hi for s in starts):
                        problems.append(f"{where} claim {i}: Rashi entries {a}-{b} are not linked to this topic's lines")
    return problems


def ledger_to_final_audits(module: str, daf: str, ledger: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Derive the schema-2.0 final audit of every topic from a checked ledger."""
    packet = build_packet(module, daf)
    raw_lines = [x["he"] for x in packet["vilnaLines"]]
    by_id = {t["sugyaId"]: t for t in ledger["topics"]}
    out: Dict[str, Dict[str, Any]] = {}
    for sid, doc, sugya in _topic_rows(module, daf):
        topic = by_id[sid]
        lr = sugya["lineRange"]
        lo, hi = lr["startVilnaLine"], lr["endVilnaLine"]
        entries = dict(_shared_entries(ledger))
        entries.update({e["path"]: e for e in topic["entries"]})
        inventory, sweep = [], []
        for path, cls in enumerate_semantic_paths(module, doc, sugya):
            if cls == "STRUCTURAL":
                inventory.append({"path": path, "verdict": "NONFACTUAL", "boundarySafe": True, "crossReference": False, "supportingLines": [],
                                  "note": "Identifier or coordinate; checked mechanically by the source-reference and schema gates."})
                continue
            e = entries[path]
            note = (e.get("note") or "").strip()
            if cls == "METADATA":
                inventory.append({"path": path, "verdict": "REVIEWED", "boundarySafe": True, "crossReference": False, "supportingLines": [], "note": note})
            else:
                spans, prev_spans, quotes = [], [], []
                for c in e["claims"]:
                    hb = c["hebrew"]
                    quotes.append(hb["quote"])
                    if hb["src"] == "p":
                        a, b = _span(hb["lines"])
                        prev_spans.append({"daf": packet["context"]["previousAmud"], "startVilnaLine": a, "endVilnaLine": b})
                        continue
                    if hb["src"] == "g":
                        a, b = _span(hb["lines"])
                    elif hb["src"] == "r":
                        r0, r1 = _span(hb["lines"])
                        starts = [s for s in _rashi_start_lines(packet, r0, r1) if path.startswith("dafLevel.") or lo <= s <= hi] or [lo]
                        a, b = min(starts), max(starts)
                    else:
                        seg = next(s for s in packet["segments"] if s["id"] == hb["lines"])
                        a = b = seg["startVilnaLine"]
                        if not path.startswith("dafLevel."):
                            a = b = min(max(a, lo), hi)
                    spans.append({"daf": daf, "startVilnaLine": a, "endVilnaLine": b})
                role = next((r for pat, r in CONTEXT_CROSS_REFERENCE_PATHS if pat.match(path)), None)
                entry = {"path": path, "verdict": "SUPPORTED", "boundarySafe": True, "crossReference": bool(prev_spans),
                         "supportingLines": spans + prev_spans,
                         "note": (note + " " if note else "") + "Verified Hebrew: " + " | ".join(quotes)}
                if prev_spans and role:
                    # The certification core allows a speaker or a background item to rest on the
                    # previous amud only when every supporting line is there (continuation rule).
                    entry["supportingLines"] = prev_spans
                    entry["supportRole"] = role
                    if role == "background":
                        entry["backgroundOnly"] = True
                inventory.append(entry)
            sweep.append({"path": path, "importsNextDafConclusion": False,
                          "note": note or "Claims rest only on the lines quoted in this entry; nothing from the next amud is stated."})
        audit = {
            "dafBoundary": {"rawLineCount": len(raw_lines), "finalRawLine": raw_lines[-1], "dafEndState": topic["dafEndState"]},
            "fieldInventory": inventory,
            "boundaryLeakageSweep": sweep,
            "staleContentSweep": {"entries": topic["staleContentSweep"]},
        }
        if topic.get("continuity"):
            audit["continuity"] = topic["continuity"]
        out[sid] = audit
    return out


# ------------------------------------------------------------------- record

def validate_record(module: str, rec: Any, live: bool = True) -> Tuple[str, List[str]]:
    """Return (state, problems). States: MEASURED, STALE, INCOMPLETE, INVALID."""
    problems: List[str] = []
    if not isinstance(rec, dict):
        return "INVALID", ["record must be an object"]
    for k in ("schemaVersion", "standardVersion", "module", "daf", "candidateFingerprint", "layerFingerprints", "reviews", "openFindings", "limitations"):
        if k not in rec:
            problems.append(f"missing {k}")
    if problems:
        return "INVALID", problems
    if rec["schemaVersion"] != RECORD_SCHEMA or rec["module"] != module:
        return "INVALID", ["schemaVersion or module mismatch"]
    if digest(rec["layerFingerprints"]) != rec["candidateFingerprint"]:
        return "INVALID", ["candidateFingerprint is not the digest of layerFingerprints"]
    reviews = rec["reviews"]
    contexts = [r.get("contextId") for r in reviews]
    if len(set(contexts)) != len(contexts) or not all(isinstance(c, str) and c.strip() for c in contexts):
        problems.append("every review needs its own nonblank contextId")
    for r in reviews:
        rid = r.get("reviewId")
        if r.get("role") not in ROLES:
            problems.append(f"{rid}: unknown role")
        for k in ("confirmed", "seeds"):
            if not isinstance(r.get(k), dict):
                problems.append(f"{rid}: missing {k}")
        if isinstance(r.get("seeds"), dict):
            s = r["seeds"]
            if not all(isinstance(s.get(k), int) for k in ("planted", "caught")) or s["caught"] > s["planted"]:
                problems.append(f"{rid}: seeds.planted and seeds.caught must be integers")
        if isinstance(r.get("confirmed"), dict) and not all(isinstance(r["confirmed"].get(s), int) for s in SEVERITIES):
            problems.append(f"{rid}: confirmed must count S1, S2 and S3")
    if problems:
        return "INVALID", problems

    def valid_clean(r: Dict[str, Any]) -> bool:
        s = r["seeds"]
        return (r.get("candidateFingerprint") == rec["candidateFingerprint"] and r["role"] in ("confirmation", "ledger")
                and r["confirmed"]["S1"] == 0 and r["confirmed"]["S2"] == 0
                and s["planted"] >= MIN_SEEDS and s["caught"] / s["planted"] >= MIN_SEED_RECALL)

    clean = [r for r in reviews if valid_clean(r)]
    incomplete: List[str] = []
    if len(clean) < REQUIRED_CLEAN_REVIEWS:
        incomplete.append(f"{len(clean)} of {REQUIRED_CLEAN_REVIEWS} required clean, valid reviews of the final candidate")
    if not any(r["role"] == "ledger" and r.get("ledgerCheck") == "PASS" and r.get("candidateFingerprint") == rec["candidateFingerprint"] for r in reviews):
        incomplete.append("no passing claim ledger for the final candidate")
    of = rec["openFindings"]
    if of.get("S1", 0) or of.get("S2", 0):
        incomplete.append("open S1 or S2 findings remain")
    for r in reviews:
        if r["role"] == "blind-recheck" and r.get("candidateFingerprint") == rec["candidateFingerprint"] and (r["confirmed"]["S1"] or r["confirmed"]["S2"]):
            incomplete.append(f"blind recheck {r.get('reviewId')} confirmed S1 or S2 findings on the final candidate")
    if incomplete:
        return "INCOMPLETE", incomplete
    if live:
        from content_lints import lint_daf

        lint_hits = [h for h in lint_daf(rec["daf"], load_built_content(module)["dc"][rec["daf"]])
                     if h["rule"] != "segment-continuity"]
        if lint_hits:
            return "INCOMPLETE", [f"content lint hit on a measured page: {h['key']}" for h in lint_hits]
        fp = layer_fingerprints(module, rec["daf"])
        changed = sorted(k for k in fp if rec["layerFingerprints"].get(k) != fp[k])
        if changed:
            return "STALE", [f"layers changed since measurement: {', '.join(changed)}"]
    return "MEASURED", []


def measured_numbers(rec: Dict[str, Any], pooled: Tuple[int, int] | None = None) -> Dict[str, Any]:
    """The numbers a certificate publishes instead of the word 'perfect'."""
    final = [r for r in rec["reviews"] if r.get("candidateFingerprint") == rec["candidateFingerprint"] and r["role"] in ("confirmation", "ledger")]
    planted = sum(r["seeds"]["planted"] for r in rec["reviews"])
    caught = sum(r["seeds"]["caught"] for r in rec["reviews"])
    pk, pn = pooled if pooled else (caught, planted)
    low = wilson_lower(pk, pn)
    # Only reviews that carried planted errors count here: an unseeded ledger or recheck has no measured recall.
    k = sum(1 for r in final if r["confirmed"]["S1"] == 0 and r["confirmed"]["S2"] == 0 and r["seeds"]["planted"] >= MIN_SEEDS)
    return {
        "seedsPlanted": planted, "seedsCaught": caught,
        "seedRecall": round(caught / planted, 3) if planted else None,
        "pooledSeedRecall": round(pk / pn, 3) if pn else None,
        "pooledSeedRecallLower95": round(low, 3),
        "cleanReviewsOfFinalCandidate": k,
        "chancePlantedStyleErrorSurvivesAllCleanReviews": round((1 - low) ** k, 4) if k else None,
        "note": "Upper bound for errors of the kinds we plant, assuming reviewers miss independently. Real errors can be subtler than planted ones, so the true figure can be higher.",
    }


def pooled_seed_counts(module: str) -> Tuple[int, int]:
    k = n = 0
    d = assurance_dir(module)
    for p in sorted(d.glob("*.json")) if d.exists() else []:
        for r in json.loads(p.read_text(encoding="utf-8")).get("reviews") or []:
            k += r["seeds"]["caught"]
            n += r["seeds"]["planted"]
    return k, n


# ---------------------------------------------------------------------- cli

def _load(path: str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _dump(obj: Any, out: str | None) -> None:
    text = json.dumps(obj, indent=1, ensure_ascii=False) + "\n"
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name: str, *args: str):
        p = sub.add_parser(name)
        p.add_argument("--module", default="yoma")
        for a in args:
            p.add_argument(a, required=a not in ("--out",))
        return p

    add("packet", "--daf", "--out")
    p = add("seed", "--packet", "--out", "--key")
    p.add_argument("--rng", type=int, required=True)
    add("check-findings", "--packet", "--findings")
    add("score", "--key", "--findings")
    add("fingerprint", "--daf")
    add("ledger-template", "--daf", "--out")
    add("ledger-check", "--daf", "--ledger")
    add("ledger-to-final-audit", "--daf", "--ledger", "--out-dir")
    add("validate")
    add("status")
    args = ap.parse_args()

    if args.cmd == "packet":
        _dump(build_packet(args.module, args.daf), args.out)
    elif args.cmd == "seed":
        seeded, key = seed_packet(_load(args.packet), args.rng)
        _dump(seeded, args.out)
        _dump(key, args.key)
        print(f"planted {len(key['seeds'])} errors", file=sys.stderr)
    elif args.cmd == "check-findings":
        problems = check_findings(_load(args.packet), _load(args.findings))
        for x in problems:
            print("PROBLEM:", x)
        return 1 if problems else 0
    elif args.cmd == "score":
        _dump(score_seeds(_load(args.key), _load(args.findings)), None)
    elif args.cmd == "fingerprint":
        _dump({"candidateFingerprint": candidate_fingerprint(args.module, args.daf), "layers": layer_fingerprints(args.module, args.daf)}, None)
    elif args.cmd == "ledger-template":
        _dump(ledger_template(args.module, args.daf), args.out)
    elif args.cmd == "ledger-check":
        problems = ledger_check(args.module, args.daf, _load(args.ledger))
        for x in problems:
            print("PROBLEM:", x)
        print("ledger check:", "FAIL" if problems else "PASS")
        return 1 if problems else 0
    elif args.cmd == "ledger-to-final-audit":
        ledger = _load(args.ledger)
        problems = ledger_check(args.module, args.daf, ledger)
        if problems:
            print("ledger does not pass ledger-check; refusing to derive final audits", file=sys.stderr)
            return 1
        for sid, audit in ledger_to_final_audits(args.module, args.daf, ledger).items():
            _dump(audit, str(Path(args.out_dir) / f"{sid}-final-audit.json"))
    elif args.cmd in ("validate", "status"):
        d = assurance_dir(args.module)
        bad = 0
        pooled = pooled_seed_counts(args.module)
        files = sorted(d.glob("*.json"), key=lambda p: daf_sort_key(p.stem)) if d.exists() else []
        for path in files:
            rec = json.loads(path.read_text(encoding="utf-8"))
            state, problems = validate_record(args.module, rec)
            if path.stem != rec.get("daf"):
                state, problems = "INVALID", ["file name does not match daf"]
            nums = measured_numbers(rec, pooled) if state != "INVALID" else {}
            print(f"{path.stem:>4}  {state:<10} clean reviews {nums.get('cleanReviewsOfFinalCandidate', '-')}, "
                  f"planted errors caught {nums.get('seedsCaught', '-')}/{nums.get('seedsPlanted', '-')}")
            for x in problems:
                print(f"      - {x}")
            if state == "INVALID":
                bad += 1
        print(f"{len(files)} assurance record(s); pooled planted-error recall {pooled[0]}/{pooled[1]}")
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
