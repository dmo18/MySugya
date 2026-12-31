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
  adjudication-template   list the reviewer findings that need a lead ruling
  record        assemble the assurance record from the evidence files; every
                number in it is computed, none is typed
  validate / status   check assurance records against the live corpus

It never judges Talmudic correctness. It makes the human or model judgment
falsifiable (quotes are checked against the page) and measured (planted
errors, clean-review counts, published residual bounds).
"""
from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple

from semantic_certification import (
    CONTEXT_CROSS_REFERENCE_PATHS,
    CROSS_REFERENCE_ALLOWED_SEMANTIC_TOP_KEYS,
    NON_SEMANTIC_KEYS,
    REPO,
    STALE_SWEEP_CATEGORIES,
    daf_sort_key,
    enumerate_semantic_paths,
    corpus_status,
    learning_dir,
    load_registry,
    raw_dir,
)

STANDARD_VERSION = "1.2"
# Rules added in standard 1.2 (2026-12-17, after an outside audit by another
# vendor's model and a real-error benchmark on 11a to 15b) apply to records
# that declare standardVersion 1.2 or later; records assembled under 1.1 keep
# the meaning they were validated with.
V12 = (1, 2)
PACKET_FORMAT = "1.1"
RECORD_SCHEMA = "1.1"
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
# Stop rule. One page gets at most this many versions put in front of
# reviewers (the page as found plus repaired candidates). A page that is still
# not clean after that is held for the owner with its open findings; it is not
# repaired and reviewed again without the owner's written go-ahead.
MAX_CANDIDATES = 4
# Automated escalation (owner decision 2026-12-16: "How long until we have an
# automated system before asking me to review things?"). A page that is still
# not clean after MAX_CANDIDATES versions goes to one independent blind
# adjudicator on a different model than every reviewer of the page, who rules
# on each open S1/S2 finding from the Hebrew. The page may then take further
# repaired versions up to this hard cap, each measured in full exactly as
# before. Past the cap the page is held and listed for the owner; nothing
# about the bar or the measurement changes.
ESCALATION_MAX_CANDIDATES = 6
VERDICTS = ("CONFIRMED", "REJECTED", "SPILLOVER")
# 1.2: a finding matched to a planted error still gets a lead ruling. PLANTED
# says it reports only the planted error. The 11a to 15b benchmark found 28
# real errors whose only report was a finding the scorer had filed as a
# planted catch, so the lead never saw them.
VERDICTS_V12 = VERDICTS + ("PLANTED",)
# 1.2: at most this many confirmation reviews of one version of a page. A
# lead cannot keep replacing reviewers until two come back clean.
MAX_CONFIRMATIONS_PER_CANDIDATE = 4
AGENT_ID = re.compile(r"a[0-9a-f]{16}")
# Certificates land in a content pull request and the record follows in the
# next docs pull request, so one page may be in flight. More than that fails.
MAX_PENDING_RECORDS = 1
MEASURED_ID_PREFIX = "mc1"


KNOWN_STANDARD_VERSIONS = ("1.1", "1.2")
V11_PINS = Path(__file__).resolve().parent / "baselines" / "measured_v11_pins.json"


def is_v12(rec: Dict[str, Any]) -> bool:
    return str(rec.get("standardVersion")) == "1.2"


def _pins(module: str) -> Dict[str, Any]:
    if not V11_PINS.exists():
        return {}
    return json.loads(V11_PINS.read_text(encoding="utf-8")).get(module) or {}


def legacy_pinned(module: str, rec: Dict[str, Any]) -> bool:
    """A record keeps the 1.1 rules only while it is exactly the record that
    was frozen when standard 1.2 came in (red-team 2026-12-17: setting
    standardVersion back to 1.1 switched every 1.2 rule off)."""
    pin = (_pins(module).get("records") or {}).get(str(rec.get("daf")))
    return bool(pin) and pin == digest(rec)


def pinned_evidence(module: str, daf: str) -> set:
    return {Path(k).name for k in (_pins(module).get("evidence") or {}) if k.startswith(f"evidence/{daf}/")}


MODEL_FAMILIES = ("opus", "sonnet", "haiku", "fable", "gpt", "gemini", "llama", "mistral", "grok", "deepseek")


def legacy_review(module: str, daf: str, rid: str) -> bool:
    """A review whose evidence was frozen with the 1.1 records. Under 1.2 it
    must still be listed and still counts (versions, findings, limits), but
    it is judged by the 1.1 rules it was made under and never counts as one
    of the clean final reviews (fourth red-team 2026-12-17: pinned names were
    exempt from listing and counting)."""
    pinned = pinned_evidence(module, daf)
    return f"{rid}.findings.json" in pinned or f"{rid}.key.json" in pinned


def model_family(name: Any) -> str:
    """Canonical model family, so "opus", "Claude-Opus-4-1" and "opus" with a
    hidden character are one model (red-team 2026-12-17). A name that is not
    plain ASCII or names no known family returns "", which every 1.2 check
    treats as missing (second red-team: a Cyrillic letter or an unknown name
    made a second "family")."""
    raw = str(name or "")
    if not raw.isascii():
        return ""
    flat = re.sub(r"[^a-z0-9]", "", raw.lower())
    found = [fam for fam in MODEL_FAMILIES if fam in flat]
    return found[0] if len(found) == 1 else ""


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
        # The packet format, not the standard in force: it is part of the
        # packet digest every review is bound to, so it stays fixed.
        "standardVersion": PACKET_FORMAT,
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


def verify_hebrew(packet: Dict[str, Any], hebrew: Any, whole_words: bool = False) -> str | None:
    """Return None when the quoted Hebrew really is on the cited lines.

    `hebrew` is {src: "g"|"r"|"s"|"p", lines: [a, b] | n, quote: "..."} where g
    cites Vilna Gemara line numbers, r cites Rashi entry numbers, s cites
    a pointed segment by id (lines: "<segment id>") and p cites Vilna line
    numbers of the previous amud (background items only). The quote must be a run
    of at least two Hebrew words (one is enough when the word has four or
    more letters, or when it is the whole text of a single cited line) found
    on those lines after stripping vowels and punctuation.
    `whole_words` also refuses a quote that starts or ends inside a word (the
    outside audit of 2026-12-27: "they" was accepted out of "both of them").
    It is asked of every new findings file and ledger, not of the committed
    ones, where about one quote in 600 leaves off a one-letter prefix.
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
    too_short = len(words) < 2 and len(words[0]) < 4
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
    if too_short and q != hay:
        # A short quote identifies a place only when it is the whole cited
        # line (24b Rashi 65 is the single catchword שלא; two blind reviewers
        # could quote nothing longer, 2026-12-21).
        return "hebrew.quote is too short to identify a place on the page"
    if q not in hay:
        return f"quoted Hebrew is not on the cited lines ({src} {lines})"
    if whole_words and f" {q} " not in f" {hay} ":
        return f"quoted Hebrew starts or ends inside a word ({src} {lines}); copy whole words, with their prefixes"
    return None


# -------------------------------------------------------------------- seeds

NUMBER_WORDS = ["two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "twelve", "thirty", "forty"]
POLARITY = [
    ("permitted", "forbidden"), ("pure", "impure"), ("exempt", "obligated"), ("valid", "invalid"),
    ("accepts", "rejects"), ("lenient", "stringent"), ("permits", "forbids"), ("liable", "exempt"),
    ("agrees", "disagrees"), ("indispensable", "dispensable"), ("individual", "communal"),
]
# Seed scheme 2 (2026-12-22): Yoma 51b printed "there was not there / only one
# curtain" for "there was only one curtain", and both final reviewers passed
# it. Until then a planted Rashi error was a line exchanged with a distant one
# or one of the POLARITY words, never a "not" lost or added. A key made
# before then carries no seedScheme and still recomputes under scheme 1.
# Seed scheme 3 (2026-12-30): 23% of all plants were one of four stock
# sentences that occur nowhere on the site, so a text search found them
# without the Hebrew. A filled-in ruling now names a sage of the topic, and an
# added sentence is taken from another topic of the same page.
SEED_SCHEME = 3
RULING_FORMS = ("The halacha is in accordance with {}.", "The halacha follows {}.", "{}'s view is the halacha.")
RASHI_NOT = re.compile(r"\b(is|was|are|were|will|does|did|can|may|should|would|must|has|have|do) not (?!only\b)")
RASHI_ONLY = re.compile(r"\b(is|was|are|were) only\b")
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


UNPLANTABLE = re.compile(r"(distractors|misconceptions\[\d+\]\.misconception)")


def _prose_fields(authored: Dict[str, Any]) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    _walk_strings(authored, "", out)
    return [(p, v) for p, v in out if not PROSE_SKIP.search(p)]


def _candidates(packet: Dict[str, Any], rng: random.Random, scheme: int = SEED_SCHEME) -> List[Dict[str, Any]]:
    """Every applicable planted-error instance, as edit lists over the packet."""
    cands: List[Dict[str, Any]] = []
    for t in packet["writeup"]["sugyot"]:
        base = f"sugyot[{t['index']}]"
        authored = t["authored"]
        prose = _prose_fields(authored)
        flow = authored.get("argumentFlow") or []
        def bare(x: str) -> str:
            return re.sub(r"\s*\(.*?\)", "", x).strip().lower()

        def who(x: str) -> str:
            # The named speaker without its qualifier: "Gemara, citing a
            # baraita" and "Gemara" name the same speaker.
            return re.split(r"[,;(]", bare(x))[0].strip()

        speakers = sorted({s.get("speaker") for s in flow if s.get("speaker")})
        if len({who(x) for x in speakers}) >= 2:
            # Several steps, so a page with one or two topics still reaches the minimum number of plants.
            for i in rng.sample(range(len(flow)), min(3, len(flow))):
                # A plant must name a different speaker. Dropping a qualifier
                # ("Gemara, citing a baraita" to "Gemara") or naming one of
                # several speakers already listed is not an error a reviewer
                # can be blamed for missing (missed-plant analysis 2026-12-16).
                cur = flow[i].get("speaker") or ""
                others = [s for s in speakers if cur and who(s) != who(cur) and who(s) not in bare(cur)
                          and who(cur) not in bare(s)]
                if others:
                    other = rng.choice(others)
                    cands.append({"kind": "speaker-swap", "severity": "S1", "edits": [(f"{base}.argumentFlow[{i}].speaker", flow[i]["speaker"], other)]})
        names: Dict[str, int] = {}
        for _, v in prose:
            for m in SAGE.findall(v):
                names[m] = names.get(m, 0) + 1
        usable = sorted(n for n, c in names.items() if c >= 2 and not any(n != o and n in o for o in names))
        def core(n: str) -> str:
            # Spelling variants of one name (Abahu, Abbahu) are the same sage.
            return re.sub(r"(.)\1", r"\1", re.sub(r"^(R\.|Rabbi|Rav) ", "", n).lower())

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
        # Wrong answers and misconceptions state something false on purpose, so
        # flipping or relabelling a word in them is not a real error; and a
        # background item about the previous amud cannot be checked from this
        # packet. Plants stay out of those fields (missed-plant analysis
        # 2026-12-16: 12 of the 23 misses on 2a to 10b were plants of this kind).
        plantable = [(p, v) for p, v in prose if not UNPLANTABLE.search(p)
                     and not (p.startswith("prerequisiteKnowledge") and v.lstrip().lower().startswith("background"))]
        for a, b in POLARITY:
            for x, y in ((a, b), (b, a)):
                hits = [(p, v) for p, v in plantable if re.search(rf"\b{x}\b", v) and not re.search(rf"\b{y}\b", v)]
                if hits:
                    p, v = rng.choice(hits)
                    cands.append({"kind": "polarity-flip", "severity": "S1", "edits": [(f"{base}.{p}", v, re.sub(rf"\b{x}\b", y, v, count=1))]})
        for a, b in LAYER_WORDS:
            hits = [(p, v) for p, v in plantable if a in v]
            if hits:
                p, v = rng.choice(hits)
                cands.append({"kind": "layer-swap", "severity": "S2", "edits": [(f"{base}.{p}", v, v.replace(a, b, 1))]})
        take = ((authored.get("learning") or {}).get("takeaway") or {}).get("text")
        if scheme >= 3:
            sages = sorted({m for _, v in plantable for m in SAGE.findall(v)})
            sages = [n for n in sages if not any(n != o and n in o for o in sages)]
            if not (authored.get("finalRuling") or "").strip() and sages:
                cands.append({"kind": "ruling-fill", "severity": "S2", "edits": [(f"{base}.finalRuling", authored.get("finalRuling"), rng.choice(RULING_FORMS).format(rng.choice(sages)))]})
        elif not (authored.get("finalRuling") or "").strip() and take:
            cands.append({"kind": "ruling-fill", "severity": "S2", "edits": [(f"{base}.finalRuling", authored.get("finalRuling"), "The halacha follows this conclusion: " + take)]})
        for p in ("learning.ahaMoment", "learning.takeaway.text", "display.whats"):
            try:
                v = _get(authored, p)
            except (KeyError, IndexError, TypeError):
                continue
            if isinstance(v, str) and v.strip() and scheme >= 3:
                # A true sentence of another topic, set where its lines are
                # out of range.
                far = [o["authored"] for o in packet["writeup"]["sugyot"] if abs(o["index"] - t["index"]) >= 1]
                texts = [((o.get("learning") or {}).get("takeaway") or {}).get("text") for o in far]
                texts = [x.strip() for x in texts if isinstance(x, str) and x.strip()]
                if texts:
                    cands.append({"kind": "out-of-range", "severity": "S2", "edits": [(f"{base}.{p}", v, v.rstrip() + " " + rng.choice(texts))]})
            elif isinstance(v, str) and v.strip():
                cands.append({"kind": "beyond-page", "severity": "S2", "edits": [(f"{base}.{p}", v, v.rstrip() + rng.choice(BEYOND_PAGE))]})
    rashi = packet["rashi"]
    long_r = [r for r in rashi if isinstance(r.get("en"), str) and len(r["en"]) > 40]
    for _ in range(12):
        if len(long_r) >= 6:
            a, b = rng.sample(long_r, 2)
            if abs(a["n"] - b["n"]) >= 3:
                cands.append({"kind": "rashi-swap", "severity": "S1", "layer": "rashiEn", "edits": [(f"rashi[{a['n']}].en", a["en"], b["en"]), (f"rashi[{b['n']}].en", b["en"], a["en"])]})
    for r in long_r:
        for a, b in POLARITY:
            for x, y in ((a, b), (b, a)):
                if re.search(rf"\b{x}\b", r["en"]) and not re.search(rf"\b{y}\b", r["en"]):
                    cands.append({"kind": "rashi-polarity", "severity": "S1", "layer": "rashiEn", "edits": [(f"rashi[{r['n']}].en", r["en"], re.sub(rf"\b{x}\b", y, r["en"], count=1))]})
    if scheme >= 2:
        # A question can carry its "not" either way ("is it not ...?"), so a
        # line in or beside one is left alone.
        asks = {r["n"] for r in rashi if "?" in (r.get("en") or "")}
        for r in long_r:
            if asks & {r["n"] - 1, r["n"], r["n"] + 1}:
                continue
            for rx, to in ((RASHI_NOT, r"\1 "), (RASHI_ONLY, r"\1 not only")):
                if rx.search(r["en"]):
                    cands.append({"kind": "rashi-negation", "severity": "S1", "layer": "rashiEn",
                                  "edits": [(f"rashi[{r['n']}].en", r["en"], rx.sub(to, r["en"], count=1))]})
    return cands


def _apply(packet: Dict[str, Any], path: str, value: Any) -> None:
    m = re.fullmatch(r"rashi\[(\d+)\]\.en", path)
    if m:
        packet["rashi"][int(m.group(1)) - 1]["en"] = value
        return
    m = re.fullmatch(r"sugyot\[(\d+)\]\.(.+)", path)
    _set(packet["writeup"]["sugyot"][int(m.group(1))]["authored"], m.group(2), value)


def seed_packet(packet: Dict[str, Any], rng_seed: int, writeup_count: int = 7, rashi_count: int = 3,
                scheme: int = SEED_SCHEME) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    rng = random.Random(rng_seed)
    cands = _candidates(packet, rng, scheme)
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
    # Short pages: when one layer cannot supply its share, fill from the other.
    total = writeup_count + rashi_count
    for c in cands:
        if len(chosen) >= total:
            break
        paths = [e[0] for e in c["edits"]]
        if c in chosen or not paths or any(p in used_paths for p in paths):
            continue
        chosen.append(c)
        used_paths.update(paths)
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
    if scheme >= 2:
        key["seedScheme"] = scheme
    return seeded, key


def hollow_name_swap(sd: Dict[str, Any]) -> bool:
    """True when a planted name exchange changes the meaning of fewer than
    half of the fields it touches: "Rav and Shmuel" turned into "Shmuel and
    Rav" says the same thing, so no reviewer can catch it (71a to 80b,
    2026-12-22). Text after "which was" in a glossary entry is ignored."""
    if sd.get("kind") != "coherent-name-swap":
        return False
    name = r"((?:R\.|Rabbi|Rav|Rabba|Rava|Abaye|Shmuel)(?: [A-Z][\w.]*)*)"

    def meaning(text: Any) -> str:
        t = re.sub(rf"\b{name} and {name}", lambda m: " & ".join(sorted(m.groups())), str(text))
        return re.sub(r"which was .*", "", t)

    edits = sd["edits"]
    real = sum(1 for e in edits
               if not e["path"].endswith("].misconception") and meaning(e["before"]) != meaning(e["after"]))
    return real * 2 < len(edits)


def seed_avoiding(packet: Dict[str, Any], rng_seed: int, avoid: List[str], tries: int = 500):
    """seed_packet with the rng stepped up until no plant is a hollow name
    swap and none touches a path that matches one of the `avoid` regexes (16a to 20b, 2026-12-17: plants in a
    previous-amud background item were re-rolled by hand). Re-rolling before
    the packet goes out is the standard's own remedy; the key keeps the seed
    it was made with, so recompute_key_problems still reproduces it."""
    rxs = [re.compile(a) for a in avoid]
    for r in range(rng_seed, rng_seed + tries):
        seeded, key = seed_packet(packet, r)
        if any(hollow_name_swap(sd) for sd in key["seeds"]):
            continue
        if not any(rx.search(pth) for rx in rxs for sd in key["seeds"] for pth in sd["paths"]):
            return seeded, key
    return None


# ----------------------------------------------------------------- findings

def check_findings(packet: Dict[str, Any], findings_doc: Any, whole_words: bool = False) -> List[str]:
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
            err = verify_hebrew(packet, f.get("hebrew"), whole_words)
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
    # The packet nests every authored field under writeup.sugyot[i].authored,
    # so a reviewer who copies the packet's own nesting writes
    # sugyot[i].authored.<field> or writeup.sugyot[i].authored.<field>. Both
    # name the same field as the seed key's sugyot[i].<field> (blind recheck
    # 2026-12-16: a review that caught nine plants scored two on this alone).
    p = re.sub(r"\s+", "", p)
    p = re.sub(r"^writeup\.", "", p)
    p = re.sub(r"^(sugyot\[\d+\])\.authored\.", r"\1.", p)
    return re.sub(r"rashi\[0+(\d)", r"rashi[\1", p)


MAX_SEEDS_PER_FINDING = 2


def _touches(seed_paths: set, fpaths: set) -> bool:
    return bool(seed_paths & fpaths) or any(
        fp.startswith(sp) or sp.startswith(fp) for sp in seed_paths for fp in fpaths if len(fp) > 12)


def quotes_plant(finding: Dict[str, Any], seed: Dict[str, Any]) -> bool:
    """The finding's quote holds text the plant put in and the clean page
    does not have."""
    pieces = [x.strip(" .,;:") for x in _QUOTE_SPLIT.split(str(finding.get("quote") or ""))]
    for x in (x for x in pieces if len(x) >= 3):
        for e in seed.get("edits") or []:
            after, before = str(e.get("after") or ""), str(e.get("before") or "")
            if _has_phrase(after, x):
                # A quote of whole words is looked for as whole words.
                if not _has_phrase(before, x):
                    return True
            elif x in after and x not in before:
                # A quote cut mid-word is compared as it was cut.
                return True
    return False


def _has_phrase(text: str, phrase: str) -> bool:
    """The phrase stands in the text as whole words. A bare substring test
    read the quote "agrees with the mishnayot" as already in the clean text
    "disagrees with the mishnayot", so a reviewer who caught that planted
    polarity flip was scored as missing it (Yoma 14b d1 F4, 2026-12-17)."""
    return re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text) is not None


def score_seeds(key: Dict[str, Any], findings_doc: Dict[str, Any], quote_required: bool = False) -> Dict[str, Any]:
    """Under standard 1.2 (quote_required) a finding catches a planted error
    only if it also quotes the planted text: one finding per path with junk
    text no longer passes the test (fourth red-team 2026-12-17)."""
    live = [seed for seed in key["seeds"] if not seed.get("void")]
    # The lead may void a plant (with a written reason) that did not produce a
    # real error. It counts for nobody.
    seed_paths = {seed["id"]: {_norm_path(p) for p in seed["paths"]} for seed in live}
    eligible = []
    catch_all = []
    for f in findings_doc.get("findings") or []:
        fpaths = {_norm_path(p) for p in f.get("paths") or []}
        touched = [sid for sid, sp in seed_paths.items() if _touches(sp, fpaths)]
        if quote_required:
            by_id = {seed["id"]: seed for seed in live}
            touched = [sid for sid in touched if quotes_plant(f, by_id[sid])]
        if len(touched) > MAX_SEEDS_PER_FINDING:
            # One finding spread over many planted errors found none of them in particular.
            catch_all.append(f.get("id"))
        elif touched:
            eligible.append((f, set(touched)))
    rows = []
    for seed in live:
        hit, under = None, False
        for f, touched in eligible:
            if seed["id"] in touched:
                # Every planted error is S1 or S2. A finding rated S3 does not
                # catch it: S3 never blocks a page, so a review could otherwise
                # pass its planted-error test by logging an S3 on every path
                # without reading the page (re-review 2026-12-11).
                if f.get("severity") not in BLOCKING:
                    under = True
                    continue
                hit = f["id"]
                break
        rows.append({"seed": seed["id"], "kind": seed["kind"], "severity": seed["severity"], "caughtBy": hit,
                     "underrated": under and not hit})
    caught = sum(1 for r in rows if r["caughtBy"])
    planted = len(rows)
    return {
        "planted": planted, "caught": caught, "recall": round(caught / planted, 3) if planted else None,
        "underrated": sum(1 for r in rows if r["underrated"]),
        "valid": planted >= MIN_SEEDS and caught / planted >= MIN_SEED_RECALL, "rows": rows,
        "seedFindingIds": sorted({f["id"] for f, _ in eligible}),
        "catchAllFindingIds": sorted(x for x in catch_all if x),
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
    # Only this page's file: reading the whole tractate here made every check of
    # many pages slower with each page. Ids are checked across the tractate by
    # load_corpus, which corpus_status runs once per command.
    if not (learning_dir(module) / f"{daf}.learning.json").exists():
        return []
    doc = learning_doc(module, daf)
    rows = [(sugya["id"], doc, sugya) for sugya in doc.get("sugyot", [])]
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


def ledger_shape_problems(module: str, daf: str, ledger: Dict[str, Any]) -> List[str]:
    """Every defect anywhere in the ledger is seen (fifth red-team
    2026-12-17: defects on structural paths, under a duplicate path entry or
    under an unknown topic id were never read). Each topic id must be a topic
    of the page, each path appears once per topic, and every recorded defect
    needs a repair or a lead ruling of S3 or NONE with its reason."""
    probs: List[str] = []
    known = {sid for sid, _, _ in _topic_rows(module, daf)}
    seen_topics = set()
    for t in ledger.get("topics") or []:
        if not isinstance(t, dict):
            probs.append("ledger topics must be objects")
            continue
        sid = t.get("sugyaId")
        if sid not in known:
            probs.append(f"ledger topic {sid!r} is not a topic of this page")
        if sid in seen_topics:
            probs.append(f"ledger topic {sid!r} appears twice")
        seen_topics.add(sid)
        paths = set()
        for e in t.get("entries") or []:
            if not isinstance(e, dict):
                probs.append(f"{sid}: ledger entries must be objects")
                continue
            if e.get("path") in paths:
                probs.append(f"{sid} {e.get('path')}: path appears twice in the ledger")
            paths.add(e.get("path"))
            if e.get("defect"):
                ruling = e.get("leadRuling")
                if not (isinstance(ruling, dict) and ruling.get("severity") in ("S3", "NONE")
                        and isinstance(ruling.get("ruling"), str) and len(ruling["ruling"].strip()) >= 20):
                    probs.append(f"{sid} {e.get('path')}: ledger records a defect ({e['defect']}); it needs a repair, "
                                 "or a lead ruling of S3 or NONE with its reason")
    return probs


def ledger_check(module: str, daf: str, ledger: Any, new: bool = False) -> List[str]:
    """Every SEMANTIC path needs at least one claim whose Hebrew quote is
    really on the cited lines, inside the topic's own range.

    `new` adds the rules of 2026-12-27 for a ledger that is being written now:
    whole words, and no quote whose place the final audit would have to make
    up (a Rashi entry shown under none of the topic's lines, a segment that
    starts outside its range). Committed ledgers keep the meaning they were
    accepted with: seven claims on Yoma 2a and 3a quote a page-end line that way."""
    problems: List[str] = []
    packet = build_packet(module, daf)
    if not isinstance(ledger, dict) or not isinstance(ledger.get("topics"), list):
        return ["ledger must be an object with a topics array"]
    if ledger.get("candidateFingerprint") != candidate_fingerprint(module, daf):
        problems.append("ledger.candidateFingerprint differs from the live page (the page changed after the ledger was written)")
    problems.extend(ledger_shape_problems(module, daf, ledger))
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
                    # Keep checking its quotes, so the auditor sees every
                    # problem now and not after the lead has ruled (40a).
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
                err = verify_hebrew(packet, c.get("hebrew"), new)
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
                if path.startswith("dafLevel."):
                    continue
                if hb["src"] == "s":
                    seg = next(x for x in packet["segments"] if x["id"] == hb["lines"])
                    if seg.get("topic") != sid:
                        problems.append(f"{where} claim {i}: segment {hb['lines']} belongs to another topic")
                    elif new and not (lo <= seg["startVilnaLine"] <= hi):
                        problems.append(f"{where} claim {i}: segment {hb['lines']} starts on line {seg['startVilnaLine']}, outside the "
                                        f"topic's range {lo}-{hi}; quote it by its printed line (src g)")
                    continue
                if hb["src"] == "g":
                    a, b = _span(hb["lines"])
                    # The context flag is for background and related-topic
                    # fields only (sixth red-team 2026-12-17).
                    if not (lo <= a and b <= hi) and not (c.get("previousAmudContext") and PREVIOUS_AMUD_PATH.search(path)):
                        problems.append(f"{where} claim {i}: Gemara lines {a}-{b} are outside the topic's range {lo}-{hi}")
                else:
                    a, b = _span(hb["lines"])
                    starts = _rashi_start_lines(packet, a, b)
                    # An entry shown under no line has no place on this topic either.
                    if (starts or new) and not any(lo <= s <= hi for s in starts):
                        problems.append(f"{where} claim {i}: Rashi entries {a}-{b} are not linked to this topic's lines")
    problems.extend(_stock_problems(ledger))
    return problems


# Stock-answer limits, set from the genuine ledgers of 2b, 6b and 8b: there a
# topic's key quote supports at most 47% of its entries and one claim text at
# most 21%. An auto-filled ledger sits near 100% on both.
MAX_QUOTE_SHARE = 0.6
MAX_CLAIM_SHARE = 0.3
MAX_NOTE_REUSE = 4
STOCK_MIN_ENTRIES = 8


def _stock_problems(ledger: Dict[str, Any]) -> List[str]:
    """A ledger that covers most of a topic with one quote, one claim text or
    one note is a stock answer, not a claim-by-claim check."""
    problems: List[str] = []
    for t in ledger.get("topics") or []:
        quotes: Dict[str, int] = {}
        claims: Dict[str, int] = {}
        notes: Dict[str, int] = {}
        claimed = 0
        for e in t.get("entries") or []:
            if not isinstance(e, dict):
                continue
            seen = set()
            seen_text = set()
            if e.get("claims"):
                claimed += 1
            for c in e.get("claims") or []:
                if not isinstance(c, dict):
                    continue
                hb = c.get("hebrew") if isinstance(c.get("hebrew"), dict) else {}
                q = heb_norm(str(hb.get("quote", "")))
                if q not in seen:
                    seen.add(q)
                    quotes[q] = quotes.get(q, 0) + 1
                text = re.sub(r"\s+", " ", str(c.get("claim", "")).strip().lower())
                if text not in seen_text:
                    seen_text.add(text)
                    claims[text] = claims.get(text, 0) + 1
            if e.get("class") == "METADATA":
                n = re.sub(r"\s+", " ", str(e.get("note", "")).strip().lower())
                notes[n] = notes.get(n, 0) + 1
        if claimed >= STOCK_MIN_ENTRIES:
            for label, table, share in (("quote", quotes, MAX_QUOTE_SHARE), ("claim text", claims, MAX_CLAIM_SHARE)):
                for k, n in table.items():
                    if k and n > share * claimed:
                        problems.append(f"{t.get('sugyaId')}: the same {label} is used by {n} of {claimed} entries "
                                        f"(limit {int(share * 100)}%): {k[:60]!r}")
        for k, n in notes.items():
            if k and n > MAX_NOTE_REUSE:
                problems.append(f"{t.get('sugyaId')}: the same metadata note is used by {n} entries (limit {MAX_NOTE_REUSE}): {k[:60]!r}")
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
                xref = False
                for c in e["claims"]:
                    hb = c["hebrew"]
                    quotes.append(hb["quote"])
                    if hb["src"] == "p":
                        a, b = _span(hb["lines"])
                        prev_spans.append({"daf": packet["context"]["previousAmud"], "startVilnaLine": a, "endVilnaLine": b})
                        continue
                    if hb["src"] == "g":
                        a, b = _span(hb["lines"])
                        # A related-topic reason may quote another topic's lines on this
                        # daf when the auditor flags the claim as context; ledger_check
                        # allows exactly that, so the audit marks it a cross-reference,
                        # which the certification core permits for relatedSugyot only.
                        if (not path.startswith("dafLevel.") and not (lo <= a and b <= hi) and c.get("previousAmudContext")
                                and path.split("[")[0].split(".")[0] in CROSS_REFERENCE_ALLOWED_SEMANTIC_TOP_KEYS):
                            xref = True
                    elif hb["src"] == "r":
                        r0, r1 = _span(hb["lines"])
                        starts = [s for s in _rashi_start_lines(packet, r0, r1) if path.startswith("dafLevel.") or lo <= s <= hi]
                        if not starts:
                            # Never invent a place (outside audit 2026-12-27, V10).
                            if not path.startswith("dafLevel."):
                                raise ValueError(f"{sid} {path}: Rashi {r0}-{r1} is shown under none of this topic's lines")
                            starts = [lo]
                        a, b = min(starts), max(starts)
                    else:
                        seg = next(s for s in packet["segments"] if s["id"] == hb["lines"])
                        a = b = seg["startVilnaLine"]
                        if not path.startswith("dafLevel.") and not (lo <= a <= hi):
                            # Never move a quote into range (ledger_check asks for the printed line).
                            raise ValueError(f"{sid} {path}: segment {hb['lines']} is outside the topic")
                    spans.append({"daf": daf, "startVilnaLine": a, "endVilnaLine": b})
                role = next((r for pat, r in CONTEXT_CROSS_REFERENCE_PATHS if pat.match(path)), None)
                entry = {"path": path, "verdict": "SUPPORTED", "boundarySafe": True, "crossReference": bool(prev_spans) or xref,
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

def evidence_dir(module: str, daf: str) -> Path:
    return assurance_dir(module) / "evidence" / daf


def ledger_path(module: str, daf: str) -> Path:
    return assurance_dir(module) / "ledgers" / f"{daf}.json"


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(REPO))
    except ValueError:
        return str(path)


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_packet_value(packet: Dict[str, Any], path: str) -> Any:
    m = re.fullmatch(r"rashi\[(\d+)\]\.en", path)
    if m:
        return packet["rashi"][int(m.group(1)) - 1]["en"]
    m = re.fullmatch(r"sugyot\[(\d+)\]\.(.+)", path)
    return _get(packet["writeup"]["sugyot"][int(m.group(1))]["authored"], m.group(2))


# Measured on the 180 planted-error catches of the 11a to 15b discovery
# reviews: 169 quote within 60 characters of the change (171 with no limit).
PLANT_CONTEXT = 60
_QUOTE_SPLIT = re.compile(r"\.\.\.|\u2026|[\"\u201c\u201d]")
_PIECE_SPLIT = re.compile(r"\.\.\.|\u2026|[\"\u201c\u201d\u2018\u2019'()\n]|\s-\s")


def reports_plant(finding: Dict[str, Any], key: Dict[str, Any] | None) -> bool:
    """True when the finding is only about a planted error: every path it
    names touches a planted error, and every piece of its quote stands in the
    planted text, at least one of them where the clean page differs. A
    finding that also quotes clean text, or names a path no plant touched, may
    report a real error too, so the lead cannot call it PLANTED alone
    (red-team 2026-12-17: a combined finding hid a real error)."""
    if not key:
        return False
    seeds = [s for s in key.get("seeds") or [] if not s.get("void")]
    fpaths = {_norm_path(p) for p in finding.get("paths") or []}
    if not fpaths:
        return False
    touched = [s for s in seeds if _touches({_norm_path(p) for p in s.get("paths") or []}, fpaths)]
    for fp in fpaths:
        # Exact planted paths only: a container path also covers fields the
        # plant did not touch (fifth red-team 2026-12-17).
        if not any(fp in {_norm_path(p) for p in s.get("paths") or []} for s in touched):
            return False
    pieces = [x.strip(" .,;:") for x in _QUOTE_SPLIT.split(str(finding.get("quote") or ""))]
    pieces = [x for x in pieces if len(x) >= 4]
    if not pieces:
        return False
    afters = [(str(e.get("after") or ""), str(e.get("before") or "")) for s in touched for e in s.get("edits") or []]
    # Every quoted piece must stand in the planted text within PLANT_CONTEXT
    # characters of what the plant changed, and one piece must not be on the
    # clean page at all (second red-team 2026-12-17: a quote of the field's
    # unchanged remainder let a real error elsewhere in the field pass as a
    # plant). A real error right beside a plant can still hide this way; the
    # brief tells reviewers to file it separately.
    def near(x: str, a: str, b: str) -> bool:
        i = a.find(x)
        if i < 0:
            return False
        pre = 0
        while pre < min(len(a), len(b)) and a[pre] == b[pre]:
            pre += 1
        suf = 0
        while suf < min(len(a), len(b)) - pre and a[-1 - suf] == b[-1 - suf]:
            suf += 1
        lo, hi = pre - PLANT_CONTEXT, len(a) - suf + PLANT_CONTEXT
        return i >= lo and i + len(x) <= hi
    if not all(any(near(x, a, b) for a, b in afters) for x in pieces):
        return False
    return any(x in a and x not in b for x in pieces for a, b in afters)


def needs_independent_ruling(finding: Dict[str, Any], ruling: Dict[str, Any], key: Dict[str, Any] | None) -> bool:
    """1.2: the lead may not on its own take a reviewer's S1 or S2 off the
    page. Rejecting it, calling it spillover, lowering it to S3, or calling a
    finding about clean text a planted catch needs a ruling by an independent
    blind adjudicator on a different model (outside audit 2026-12-16)."""
    v = ruling.get("verdict")
    if finding.get("severity") not in BLOCKING:
        # Owner spot-check of 8a (2026-12-17): a reviewer caught a real S1 in
        # the Rashi English but rated it S3, and the lead logged it as S3
        # alone. A reviewer's S3 is therefore ruled on by the independent
        # adjudicator too, unless it touches a planted error, so an
        # underrated error cannot stay on the page as "minor".
        return v != "PLANTED"
    if v in ("REJECTED", "SPILLOVER"):
        return True
    if v == "CONFIRMED":
        return ruling.get("severity", finding.get("severity")) not in BLOCKING
    if v == "PLANTED":
        # Second outside audit (2026-12-17): a real error in the clean text can
        # sit beside a plant in the same field, and a finding that quotes the
        # plant then hides it. Every S1 or S2 the lead calls a planted catch
        # is therefore ruled by the independent adjudicator on the clean text.
        return True
    return False


OWNER_LAYERS = ("segmentEn",)
_OWNER_PATH = re.compile(r"segments\[([A-Za-z0-9._-]+)\]\.en")


def _plain_en(text: Any) -> str:
    text = re.sub(r"<[^>]+>", "", str(text or ""))
    return re.sub(r"\s+", " ", text).strip().lower()


def _strings(node: Any):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v)


def owner_layer_finding(f: Dict[str, Any], packet: Dict[str, Any] | None) -> bool:
    """A finding is about the owner-only Gemara English when it says so, every
    path is the shown English of a segment that exists on the reviewed packet
    and is Sefaria's own text (not a project correction), and its Hebrew is
    quoted from one of those segments. Layout findings are not exempted: the
    layout fingerprint also carries topic placement, which overlaps the line
    ranges the certification repairs (red-team 2026-12-17)."""
    if not isinstance(packet, dict) or f.get("layer") not in OWNER_LAYERS:
        return False
    paths = f.get("paths")
    if not (isinstance(paths, list) and paths):
        return False
    segs = {s.get("id"): s for s in packet.get("segments") or [] if isinstance(s, dict)}
    ids = []
    for x in paths:
        m = _OWNER_PATH.fullmatch(x) if isinstance(x, str) else None
        if not m or m.group(1) not in segs or segs[m.group(1)].get("enIsProjectCorrection"):
            return False
        ids.append(m.group(1))
    # The English the finding quotes must be in a cited segment's shown
    # English and nowhere in the write-up or the Rashi English, so a write-up
    # or Rashi error cannot be filed under a segment path (second red-team of
    # PR 859, 2026-12-17).
    quote = _plain_en(f.get("quote"))
    if len(quote) < 8 or not any(quote in _plain_en(segs[i].get("enShown")) for i in ids):
        return False
    if any(quote in _plain_en(t) for t in _strings(packet.get("writeup"))) or any(
            quote in _plain_en(r.get("en")) for r in packet.get("rashi") or [] if isinstance(r, dict)):
        return False
    heb = f.get("hebrew")
    if not isinstance(heb, dict):
        return False
    if heb.get("src") == "s":
        return heb.get("lines") in ids
    if heb.get("src") == "r":
        # Rashi's comment on the segment is evidence for what the segment's
        # Hebrew means (Yoma 30a line 33, 2026-12-22): accepted only when every
        # cited Rashi line is linked to a cited segment. The English quote
        # test above already keeps a Rashi English error out of this class.
        lines = heb.get("lines")
        lines = lines if isinstance(lines, list) else [lines]
        linked = {r.get("n"): set(r.get("linkedGemaraLineIds") or []) for r in packet.get("rashi") or []
                  if isinstance(r, dict)}
        return bool(lines) and all(isinstance(n, int) and linked.get(n, set()) & set(ids) for n in lines)
    if heb.get("src") == "g":
        lines = heb.get("lines")
        lines = lines if isinstance(lines, list) else [lines]
        for sid in ids:
            seg = segs[sid]
            first = seg.get("startVilnaLine")
            if not isinstance(first, int):
                continue
            last = first + str(seg.get("he") or "").count("\n")
            if lines and all(isinstance(n, int) and first <= n <= last for n in lines):
                return True
    return False


def adjudicated_counts(findings_doc: Dict[str, Any], score: Dict[str, Any] | None, rulings: Any,
                       v12: bool = False, key: Dict[str, Any] | None = None,
                       independent: Any = None, packet: Dict[str, Any] | None = None) -> Tuple[Dict[str, int], List[str]]:
    """Count the confirmed real findings of one review from the reviewer's own
    file and the lead's written rulings. A finding matched to a planted error
    is not a real finding. A reviewer S1 or S2 that is not a planted error
    always needs a written ruling; an S3 with no ruling counts as logged.

    Under standard 1.2 every S1 or S2 finding needs a ruling, planted match or
    not, and a ruling that takes an S1 or S2 off the page is replaced by the
    independent adjudicator's ruling, which must exist."""
    problems: List[str] = []
    counts = {sev: 0 for sev in SEVERITIES}
    rulings = rulings if isinstance(rulings, dict) else {}
    independent = independent if isinstance(independent, dict) else {}
    planted = set((score or {}).get("seedFindingIds") or [])
    verdicts = VERDICTS_V12 if v12 else VERDICTS
    ids = set()
    for f in findings_doc.get("findings") or []:
        fid = f.get("id")
        if v12 and fid in ids:
            problems.append(f"finding id {fid!r} is used twice in one findings file")
        ids.add(fid)
        if v12 and f.get("severity") not in SEVERITIES:
            # "S1 ", "s1" or a missing severity would otherwise count as S3
            # (red-team 2026-12-17).
            problems.append(f"finding {fid}: severity {f.get('severity')!r} is not one of {', '.join(SEVERITIES)}")
            continue
        ruling = rulings.get(fid)
        if fid in planted and (not v12 or (ruling is None and f.get("severity") not in BLOCKING)):
            continue
        if ruling is None:
            if v12 and fid not in planted:
                problems.append(f"finding {fid} ({f.get('severity')}) has no lead ruling")
                continue
            if f.get("severity") in BLOCKING:
                what = "matches a planted error" if fid in planted else "is not a planted error"
                problems.append(f"finding {fid} ({f.get('severity')}) {what} and has no lead ruling")
            else:
                counts["S3"] += 1
            continue
        if not (isinstance(ruling, dict) and ruling.get("verdict") in verdicts
                and isinstance(ruling.get("reason"), str) and len(ruling["reason"].strip()) >= 20):
            problems.append(f"finding {fid}: a ruling needs a verdict ({', '.join(verdicts)}) and a reason of at least 20 characters")
            continue
        if ruling["verdict"] == "PLANTED" and fid not in planted:
            problems.append(f"finding {fid}: PLANTED is only for a finding that touches a planted error")
            continue
        owner = (v12 and ruling.get("verdict") == "CONFIRMED" and f.get("severity") in BLOCKING
                 and ruling.get("severity", f.get("severity")) in BLOCKING and owner_layer_finding(f, packet))
        if v12 and owner and not needs_independent_ruling(f, ruling, key) and not isinstance(independent.get(fid), dict):
            # The lead confirmed it as a real error; without an independent
            # confirmation that it is the owner's layer it simply counts in full.
            owner = False
        if v12 and (owner or needs_independent_ruling(f, ruling, key)):
            ind = independent.get(fid)
            ind_verdicts = VERDICTS_V12 if ruling.get("verdict") == "PLANTED" else VERDICTS
            if not (isinstance(ind, dict) and ind.get("verdict") in ind_verdicts
                    and len(str(ind.get("reason") or "").strip()) >= 20):
                if f.get("severity") not in BLOCKING:
                    problems.append(f"finding {fid}: a reviewer S3 needs an independent adjudicator's ruling on its severity")
                    continue
                problems.append(f"finding {fid}: the lead's {ruling['verdict']} "
                                f"{ruling.get('severity', '')} takes a reviewer {f.get('severity')} off the page "
                                + ("as an owner-layer flag " if owner else "")
                                + "and needs an independent adjudicator's ruling")
                continue
            if ruling.get("verdict") == "PLANTED" and ind.get("verdict") in ("PLANTED", "REJECTED"):
                continue  # the adjudicator found the clean text right: a planted catch, not a real finding
            if owner and not (ind.get("verdict") == "CONFIRMED" and ind.get("ownerLayer") is True):
                owner = False  # the adjudicator did not confirm it is Sefaria's English, so it counts in full
            elif (not owner and ruling.get("verdict") == "CONFIRMED" and f.get("severity") not in BLOCKING
                  and ruling.get("severity", f.get("severity")) not in BLOCKING
                  and ind.get("verdict") == "CONFIRMED" and ind.get("ownerLayer") is True
                  and ind.get("severity") in BLOCKING and owner_layer_finding(f, packet)):
                # A reviewer S3 on Sefaria's English that the lead left at S3
                # and the independent adjudicator raised to S1 or S2 with
                # ownerLayer true is in the owner's layer like any other: it
                # is flagged for the owner, not counted against the page
                # (Yoma 30a, 2026-12-22). The lead still cannot raise an S3
                # into this class.
                owner = True
            ruling = dict(ind, severity=ind.get("severity", f.get("severity")))
        if v12 and ruling["verdict"] == "REJECTED" and f.get("severity") in BLOCKING:
            counts["rejectedBlocking"] = counts.get("rejectedBlocking", 0) + 1
        if ruling["verdict"] == "CONFIRMED":
            sev = ruling.get("severity", f.get("severity"))
            if v12 and "severity" in ruling and ruling["severity"] not in SEVERITIES:
                sev = None
            if sev not in SEVERITIES:
                problems.append(f"finding {fid}: confirmed ruling needs a severity")
                continue
            if v12 and owner and sev in BLOCKING:
                # Standard: findings in the two owner-only layers (the Gemara
                # English shown and the Hebrew layout) are flagged for the
                # owner and never block a page. They are counted apart and
                # the record must list each one in ownerLayerFlags.
                counts["ownerFlagged"] = counts.get("ownerFlagged", 0) + 1
                counts.setdefault("ownerFlaggedIds", []).append(fid)
                continue
            counts[sev] += 1
    for fid in sorted(set(rulings) - ids):
        problems.append(f"ruling for unknown finding {fid}")
    return counts, problems


def independent_rulings_path(module: str, daf: str) -> Path:
    return evidence_dir(module, daf) / "independent-rulings.json"


def load_independent(module: str, daf: str, adjudication: Dict[str, Any]) -> Tuple[Dict[str, Dict[str, Any]], List[str]]:
    """1.2: rulings by independent blind adjudicators, merged by review id.

    Each adjudication names its id (mc1-<daf>-i<n>), its model (never the
    lead's model, which adjudication.json declares as leadModel), the agent
    id the harness gave it, and its verbatim hand-back file."""
    path = independent_rulings_path(module, daf)
    if not path.exists():
        return {}, []
    probs: List[str] = []
    doc = json.loads(path.read_text(encoding="utf-8"))
    lead_model = model_family(adjudication.get("leadModel"))
    merged: Dict[str, Dict[str, Any]] = {}
    ids_seen = set()
    for a in doc.get("adjudications") or []:
        aid = str(a.get("adjudicatorId") or "")
        if not re.fullmatch(rf"{MEASURED_ID_PREFIX}-{re.escape(daf)}-i\d+", aid):
            probs.append(f"independent adjudication {aid!r}: id must be {MEASURED_ID_PREFIX}-{daf}-i<n>")
        if aid in ids_seen:
            probs.append(f"{aid}: adjudicator id used twice")
        ids_seen.add(aid)
        model = model_family(a.get("adjudicatorModel"))
        if not model or not lead_model or model == lead_model:
            probs.append(f"{aid}: adjudicatorModel must be named and differ from the lead's model (leadModel in adjudication.json)")
        if not AGENT_ID.fullmatch(str(a.get("agentId") or "")):
            probs.append(f"{aid}: agentId must be the harness agent id")
        hb = evidence_dir(module, daf) / f"{aid}.handback.txt"
        if not hb.exists() or len(hb.read_text(encoding="utf-8").strip()) < 200 or aid not in hb.read_text(encoding="utf-8"):
            probs.append(f"{aid}: verbatim hand-back {_rel(hb)} is missing, too short or does not name its id")
        for rid, rows in (a.get("rulings") or {}).items():
            for fid, ruling in (rows or {}).items():
                if fid in merged.setdefault(rid, {}):
                    # One independent ruling per finding: a later adjudicator
                    # may not override an earlier one (red-team 2026-12-17).
                    probs.append(f"{aid}: {rid}/{fid} was already ruled by another independent adjudicator")
                    continue
                merged[rid][fid] = ruling
    return merged, probs


def _no_provenance(rec: Dict[str, Any], r: Dict[str, Any]) -> bool:
    """A discovery review of an earlier version whose session id and
    hand-back were not kept (reviews made before standard 1.2). It still
    counts as a version, is listed and ruled on, and can never be a clean
    final review, so its missing provenance cannot help a page pass."""
    return (r.get("provenance") == "not-recorded" and r.get("role") == "discovery"
            and r.get("candidateFingerprint") != rec.get("candidateFingerprint"))


def _review_evidence(module: str, daf: str, rid: str, role: str, adjudication: Dict[str, Any],
                     v12: bool = False, no_provenance: bool = False) -> Tuple[Dict[str, Any], List[str]]:
    """Recompute everything a review entry states from its evidence files."""
    problems: List[str] = []
    ev = evidence_dir(module, daf)
    if v12 and legacy_review(module, daf, rid):
        v12 = False
    out: Dict[str, Any] = {"seeds": {"planted": 0, "caught": 0}, "confirmed": {sev: 0 for sev in SEVERITIES}, "evidence": {}}
    rulings = (adjudication.get("reviews") or {}).get(rid)
    if role == "ledger":
        lp = ledger_path(module, daf)
        if v12:
            # 1.2: each ledger audit keeps its own immutable copy, and a
            # defect the lead leaves on the page needs an independent ruling
            # (fourth red-team 2026-12-17: the shared ledger file could be
            # rewritten and defects dismissed by the lead alone).
            lp = ev / f"{rid}.ledger.json"
        if not lp.exists():
            return out, [f"{rid}: ledger file {_rel(lp)} is missing"]
        ledger = json.loads(lp.read_text(encoding="utf-8"))
        out["evidence"] = {"ledger": file_sha256(lp)}
        out["ledgerEntries"] = sum(len(t.get("entries") or []) for t in ledger.get("topics") or [])
        out["ledgerClaims"] = sum(len(e.get("claims") or []) for t in ledger.get("topics") or [] for e in t.get("entries") or [])
        out["confirmed"]["S3"] = sum(1 for r in ledger_rulings(ledger) if (r.get("leadRuling") or {}).get("severity") == "S3")
        if v12:
            _handback(ev, rid, out, problems)
            merged, iprobs = load_independent(module, daf, adjudication)
            problems.extend(iprobs)
            ind = merged.get(rid) or {}
            counts = {sev: 0 for sev in SEVERITIES}
            for d in ledger_rulings(ledger):
                lead_sev = (d.get("leadRuling") or {}).get("severity")
                if lead_sev not in ("S3", "NONE"):
                    continue  # repaired, so the ledger check of the live page decides
                fid = f"{d.get('sugyaId')}|{d.get('path')}"
                r = ind.get(fid)
                if not (isinstance(r, dict) and r.get("verdict") in VERDICTS and len(str(r.get("reason") or "").strip()) >= 20):
                    problems.append(f"{rid}: ledger defect {fid} left on the page needs an independent adjudicator's ruling")
                    continue
                if r["verdict"] == "CONFIRMED":
                    sev = r.get("severity")
                    if sev not in SEVERITIES:
                        problems.append(f"{rid}: independent ruling on {fid} needs a severity")
                        continue
                    counts[sev] += 1
            out["confirmed"] = counts
        return out, problems
    fpath = ev / f"{rid}.findings.json"
    kpath = ev / f"{rid}.key.json"
    if not fpath.exists():
        return out, [f"{rid}: findings file {_rel(fpath)} is missing"]
    findings = json.loads(fpath.read_text(encoding="utf-8"))
    if v12 and not (isinstance(findings, dict) and isinstance(findings.get("findings"), list)
                    and all(isinstance(f, dict) for f in findings["findings"])):
        # Fifth red-team 2026-12-17: a misspelled "findings" key read as no findings.
        return out, [f"{rid}: findings file must hold a findings list of objects"]
    if findings.get("reviewId") != rid:
        problems.append(f"{rid}: findings file names review {findings.get('reviewId')!r}")
    out["evidence"]["findings"] = file_sha256(fpath)
    score = None
    key = None
    reviewed_packet = None
    if v12 and not no_provenance:
        _handback(ev, rid, out, problems)
    if kpath.exists():
        key = json.loads(kpath.read_text(encoding="utf-8"))
        if key.get("daf") != daf or key.get("module") != module:
            problems.append(f"{rid}: seed key belongs to another page")
        if v12:
            problems.extend(f"{rid}: {x}" for x in key_problems(key))
            problems.extend(f"{rid}: {x}" for x in recompute_key_problems(module, daf, key))
        score = score_seeds(key, findings, quote_required=v12)
        if v12:
            stored = load_stored_packet(module, daf, str(key.get("cleanPacketDigest") or ""))
            reviewed_packet = stored
            if stored is not None:
                problems.extend(f"{rid}: {x}" for x in check_findings(stored, findings))
        out["seeds"] = {"planted": score["planted"], "caught": score["caught"]}
        out["evidence"]["key"] = file_sha256(kpath)
    independent = {}
    if v12:
        merged, iprobs = load_independent(module, daf, adjudication)
        problems.extend(iprobs)
        independent = merged.get(rid) or {}
    counts, probs = adjudicated_counts(findings, score, rulings, v12=v12, key=key, independent=independent,
                                       packet=reviewed_packet)
    out["confirmed"] = counts
    problems.extend(f"{rid}: {x}" for x in probs)
    return out, problems


MAX_VOID_SEEDS = 2
MAX_SEEDS_PER_KEY = 12


def key_problems(key: Dict[str, Any]) -> List[str]:
    """1.2 checks on a seed key (second red-team 2026-12-17: voids were
    unlimited and needed no reason, and a key with no packet digest added no
    version to the count)."""
    probs: List[str] = []
    if not re.fullmatch(r"[0-9a-f]{64}", str(key.get("cleanPacketDigest") or "")):
        probs.append("seed key has no cleanPacketDigest")
    seeds = key.get("seeds") or []
    if len(seeds) > MAX_SEEDS_PER_KEY:
        probs.append(f"{len(seeds)} planted errors in one packet (at most {MAX_SEEDS_PER_KEY})")
    if any(x.get("void") for x in seeds):
        # Third red-team 2026-12-17: voids decided after the review lowered
        # the bar. Under 1.2 a plant that is not a real error is re-rolled
        # (another --rng) before the packet goes out, never voided after.
        probs.append("planted errors may not be voided under standard 1.2; re-roll the packet instead")
    return probs


def packet_path(module: str, daf: str, packet_digest: str) -> Path:
    return evidence_dir(module, daf) / f"packet-{packet_digest[:16]}.json.gz"


def store_packet(module: str, daf: str, packet: Dict[str, Any]) -> Path:
    """Keep the clean packet of a reviewed version beside its evidence, so its
    seed key can be recomputed and the version is on record (third red-team
    2026-12-17: a key's planted errors and packet digest were trusted as
    typed). Key order is kept: seeding walks the packet in order, so the
    stored packet must be the exact file the key was planted from."""
    path = packet_path(module, daf, digest(packet))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(packet, ensure_ascii=False).encode("utf-8"), 9, mtime=0))
    return path


def load_stored_packet(module: str, daf: str, packet_digest: str) -> Dict[str, Any] | None:
    path = packet_path(module, daf, packet_digest)
    if not path.exists():
        return None
    return json.loads(gzip.decompress(path.read_bytes()).decode("utf-8"))


def recompute_key_problems(module: str, daf: str, key: Dict[str, Any]) -> List[str]:
    """1.2: the key must be exactly what seed_packet makes from the stored
    clean packet with the key's own rng seed."""
    dg = str(key.get("cleanPacketDigest") or "")
    packet = load_stored_packet(module, daf, dg)
    if packet is None:
        return [f"the clean packet {dg[:16]} this key was planted in is not stored in the evidence"]
    if digest(packet) != dg:
        return [f"stored packet {dg[:16]} does not match its digest"]
    if packet.get("daf") != daf or packet.get("module") != module:
        return [f"stored packet {dg[:16]} belongs to another page"]
    try:
        _, again = seed_packet(packet, int(key.get("rngSeed")), scheme=int(key.get("seedScheme", 1)))
    except (TypeError, ValueError):
        return ["seed key has no usable rngSeed or seedScheme"]
    if digest(again) != digest(key):
        return ["seed key is not what seed_packet makes from its packet and rng seed"]
    return []


def _handback(ev: Path, rid: str, out: Dict[str, Any], problems: List[str]) -> None:
    """1.2: the reviewer's verbatim final report, as the harness delivered it,
    is kept beside its findings. It cannot prove the review took place (no
    file written by the lead's session can), but it makes a review that never
    ran something a person has to forge in prose, and an outside auditor can
    read it against the findings."""
    hb = ev / f"{rid}.handback.txt"
    if not hb.exists() or len(hb.read_text(encoding="utf-8").strip()) < 200:
        problems.append(f"{rid}: verbatim hand-back {_rel(hb)} is missing or too short")
    elif rid not in hb.read_text(encoding="utf-8"):
        problems.append(f"{rid}: hand-back does not name its review id")
    else:
        out["evidence"]["handback"] = file_sha256(hb)


def _load_adjudication(module: str, daf: str) -> Tuple[Dict[str, Any], Path]:
    path = evidence_dir(module, daf) / "adjudication.json"
    return (json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}), path


def adjudication_template(module: str, daf: str, review_ids: List[str]) -> Dict[str, Any]:
    """Every reviewer finding that is not a planted error, for the lead to rule on."""
    adjudication, _ = _load_adjudication(module, daf)
    out: Dict[str, Any] = {"module": module, "daf": daf, "reviews": {}}
    ev = evidence_dir(module, daf)
    for rid in review_ids:
        fpath, kpath = ev / f"{rid}.findings.json", ev / f"{rid}.key.json"
        if not fpath.exists():
            continue
        findings = json.loads(fpath.read_text(encoding="utf-8"))
        score = score_seeds(json.loads(kpath.read_text(encoding="utf-8")), findings,
                            quote_required=STANDARD_VERSION == "1.2") if kpath.exists() else None
        planted = set((score or {}).get("seedFindingIds") or [])
        have = (adjudication.get("reviews") or {}).get(rid) or {}
        rows = {}
        for f in findings.get("findings") or []:
            # 1.2: findings matched to a planted error are listed too, marked,
            # so a real error reported at a planted path reaches the lead.
            if f["id"] in planted and f.get("severity") not in BLOCKING:
                continue
            rows[f["id"]] = have.get(f["id"]) or {
                "verdict": "", "severity": f.get("severity"), "reason": "",
                "_reviewer": {"severity": f.get("severity"), "paths": f.get("paths"), "problem": f.get("problem"),
                              "quote": f.get("quote"), "plantMatch": f["id"] in planted,
                              "quotesPlantedText": reports_plant(f, json.loads(kpath.read_text(encoding="utf-8"))) if kpath.exists() else False},
            }
        out["reviews"][rid] = rows
    return out


def earlier_ledger_files(module: str, daf: str, ledger_ids: set, probs: List[str]) -> set:
    """The filed drafts of earlier ledgers that belong in the evidence folder:
    each is named by an adjudication, carries the id of a ledger audit in the
    record, is unchanged since it was filed, and is a ledger and no review."""
    path = independent_rulings_path(module, daf)
    out = set()
    for a in json.loads(path.read_text(encoding="utf-8")).get("adjudications") or [] if path.exists() else []:
        e = a.get("earlierLedgerDraftRulings") or {}
        name = f"earlier-ledger-{e.get('ledgerId')}.json"
        f = evidence_dir(module, daf) / name
        if e.get("file") != name or e.get("ledgerId") not in ledger_ids or not f.exists():
            continue
        doc = json.loads(f.read_text(encoding="utf-8"))
        if e.get("sha256") != file_sha256(f) or not isinstance(doc.get("topics"), list) or doc.get("findings"):
            probs.append(f"{name}: not the ledger draft that was filed")
        out.add(name)
    return out


def earlier_ledger_open(module: str, daf: str, fingerprint: Any, probs: List[str]) -> set:
    """Defects a claim ledger found on the escalated version, as "<ledger id>/<topic>|<path>".

    An auditor who carries one ledger on to a later version leaves a draft for
    the earlier one. When an independent adjudicator confirmed a defect of
    that draft as S1 or S2, it kept that version open as much as a reviewer's
    finding does (Yoma 64b, 2026-12-30). Only a defect that the filed draft
    itself records, on this exact version of the page, counts."""
    path = independent_rulings_path(module, daf)
    if not path.exists():
        return set()
    out = set()
    for a in json.loads(path.read_text(encoding="utf-8")).get("adjudications") or []:
        e = a.get("earlierLedgerDraftRulings") or {}
        if not e.get("file"):
            continue
        lid = str(e.get("ledgerId") or "")
        f = evidence_dir(module, daf) / f"earlier-ledger-{lid}.json"
        if not re.fullmatch(rf"{MEASURED_ID_PREFIX}-{re.escape(daf)}-l\d+", lid) or e.get("file") != f.name or not f.exists():
            probs.append(f"{a.get('adjudicatorId')}: the earlier ledger draft is missing or misnamed")
            continue
        if e.get("sha256") != file_sha256(f):
            probs.append(f"{f.name} changed since it was filed")
            continue
        draft = json.loads(f.read_text(encoding="utf-8"))
        if draft.get("candidateFingerprint") != fingerprint:
            continue
        defects = {f"{t.get('sugyaId')}|{x.get('path')}" for t in draft.get("topics") or []
                   for x in t.get("entries") or [] if x.get("defect")}
        out |= {f"{lid}/{k}" for k, v in (e.get("rulings") or {}).items() if k in defects
                and v.get("verdict") == "CONFIRMED" and v.get("severity") in BLOCKING}
    return out


def escalation_problems(module: str, daf: str, rec: Dict[str, Any], candidates: set) -> List[str]:
    """Check the escalation block that lets a page past MAX_CANDIDATES.

    The adjudicator must be on a different model than every reviewer of the
    page, must have ruled on every finding it was given with a reason, and its
    file must be the one the record was assembled with. Like every evidence
    file it is written by the lead's session, so this proves consistency, not
    that the adjudication took place (see the standard)."""
    esc = rec.get("escalation")
    if not isinstance(esc, dict):
        return ["no escalation block"]
    probs: List[str] = []
    model = str(esc.get("adjudicatorModel") or "").strip().lower()
    reviewers = [str(m).strip().lower() for m in esc.get("reviewerModels") or [] if str(m).strip()]
    if is_v12(rec):
        # 1.2: the models are taken from the reviews themselves, not from a
        # list the lead types, and the adjudicator is a real session with
        # its own hand-back (red-team 2026-12-17).
        model = model_family(esc.get("adjudicatorModel"))
        reviewers = sorted({model_family(r.get("reviewerModel")) for r in rec.get("reviews") or []} - {""})
        if not AGENT_ID.fullmatch(str(esc.get("agentId") or "")):
            probs.append("agentId must be the harness agent id of the adjudicator's session")
        hb = evidence_dir(module, daf) / f"{esc.get('adjudicatorId')}.handback.txt"
        if not hb.exists() or len(hb.read_text(encoding="utf-8").strip()) < 200 or str(esc.get("adjudicatorId")) not in hb.read_text(encoding="utf-8"):
            probs.append("the adjudicator's verbatim hand-back is missing, too short or does not name its id")
    if not model:
        probs.append("adjudicatorModel missing")
    if not reviewers:
        probs.append("reviewerModels missing")
    if model and model in reviewers:
        probs.append("the adjudicator's model also reviewed this page")
    if not re.fullmatch(rf"{MEASURED_ID_PREFIX}-{re.escape(daf)}-x\d+", str(esc.get("adjudicatorId") or "")):
        probs.append(f"adjudicatorId must be {MEASURED_ID_PREFIX}-{daf}-x<n>")
    fname = esc.get("file")
    epath = evidence_dir(module, daf) / str(fname or "")
    if not fname or not epath.exists():
        probs.append("escalation file missing")
        return probs
    if esc.get("sha256") != file_sha256(epath):
        probs.append("escalation file changed since the record was assembled")
    try:
        doc = _load(str(epath))
    except (OSError, ValueError):
        return probs + ["escalation file is not JSON"]
    if doc.get("candidateFingerprint") not in candidates:
        probs.append("the escalation ruled on a version of the page no review saw")
    rulings = doc.get("rulings")
    if not isinstance(rulings, list) or not rulings:
        probs.append("escalation file has no rulings")
    else:
        for r in rulings:
            if not isinstance(r, dict) or r.get("verdict") not in VERDICTS or len(str(r.get("reason") or "").strip()) < 20 \
                    or not str(r.get("finding") or "").strip():
                probs.append(f"escalation ruling {r.get('finding') if isinstance(r, dict) else r!r} needs finding, verdict and reason")
    if is_v12(rec):
        # The escalation must rule on every S1 or S2 finding that is not a
        # planted catch on the version it escalates, and on nothing else
        # (second red-team 2026-12-17: a ruling on a made-up finding passed).
        if not model:
            probs.append("adjudicatorModel must name one known model family")
        ev = evidence_dir(module, daf)
        independent, _ = load_independent(module, daf, _load_adjudication(module, daf)[0])
        need, lifted = set(), set()
        for r in rec.get("reviews") or []:
            if r.get("candidateFingerprint") != doc.get("candidateFingerprint"):
                continue
            fp = ev / f"{r.get('reviewId')}.findings.json"
            kp = ev / f"{r.get('reviewId')}.key.json"
            if not fp.exists():
                continue
            fdoc = json.loads(fp.read_text(encoding="utf-8"))
            planted = set(score_seeds(json.loads(kp.read_text(encoding="utf-8")), fdoc, quote_required=True)["seedFindingIds"]) if kp.exists() else set()
            need |= {f"{r.get('reviewId')}/{f.get('id')}" for f in fdoc.get("findings") or []
                     if f.get("severity") in BLOCKING and f.get("id") not in planted}
            # An S3 that an independent adjudicator raised to S1 or S2 and
            # that counts against the page is as open as one the reviewer
            # rated so (71b, 2026-12-22).
            flagged = set((r.get("confirmed") or {}).get("ownerFlaggedIds") or [])
            raised = independent.get(str(r.get("reviewId"))) or {}
            lifted |= {f"{r.get('reviewId')}/{f.get('id')}" for f in fdoc.get("findings") or []
                       if f.get("severity") not in BLOCKING and f.get("id") not in planted | flagged
                       and (raised.get(f.get("id")) or {}).get("verdict") == "CONFIRMED"
                       and (raised.get(f.get("id")) or {}).get("severity") in BLOCKING}
        lifted |= earlier_ledger_open(module, daf, doc.get("candidateFingerprint"), probs)
        got = {str(r.get("finding")) for r in rulings or [] if isinstance(r, dict)}
        # Lifted findings may always be ruled on, and must all be when they are
        # what keeps the version open. (21b was escalated before this rule and
        # leaves one unruled beside a reviewer S2 that it did rule on.)
        need = need or lifted
        if not need:
            probs.append("the escalated version has no open S1 or S2 finding to rule on")
        if need - got:
            probs.append(f"escalation leaves findings unruled: {', '.join(sorted(need - got))}")
        if got - (need | lifted):
            probs.append(f"escalation rules on findings that are not open on that version: {', '.join(sorted(got - (need | lifted)))}")
    return probs


def build_record(module: str, daf: str, meta: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """Assemble the assurance record. `meta` carries what only the lead knows
    (which review saw which candidate, the context ids, findings before repair,
    limitations). Every count comes from the evidence files."""
    problems: List[str] = []
    adjudication, apath = _load_adjudication(module, daf)
    layers = layer_fingerprints(module, daf)
    rec: Dict[str, Any] = {
        "schemaVersion": RECORD_SCHEMA, "standardVersion": STANDARD_VERSION, "module": module, "daf": daf,
        "candidateFingerprint": digest(layers), "layerFingerprints": layers, "reviews": [],
    }
    v12 = is_v12(rec)
    for r in meta.get("reviews") or []:
        row_nf = {"provenance": r.get("provenance"), "role": r.get("role"),
                  "candidateFingerprint": r.get("candidateFingerprint") or rec["candidateFingerprint"]}
        computed, probs = _review_evidence(module, daf, r["reviewId"], r["role"], adjudication, v12=v12,
                                           no_provenance=_no_provenance(rec, row_nf))
        problems.extend(probs)
        ctx = r.get("contextId") or r.get("agentId") or (f"not-recorded:{r['reviewId']}" if r.get("provenance") == "not-recorded" else None)
        row = {"reviewId": r["reviewId"], "contextId": ctx, "role": r["role"],
               "candidateFingerprint": r.get("candidateFingerprint") or rec["candidateFingerprint"]}
        for k in ("reviewerModel", "agentId", "provenance", "provenanceNote"):
            if k in r:
                row[k] = r[k]
        row.update(computed)
        if r["role"] == "ledger" and row["candidateFingerprint"] == rec["candidateFingerprint"]:
            row["ledgerCheck"] = "FAIL" if ledger_check(module, daf, _load(str(ledger_path(module, daf)))) else "PASS"
        rec["reviews"].append(row)
    if apath.exists():
        rec["adjudicationSha256"] = file_sha256(apath)
    ipath = independent_rulings_path(module, daf)
    if v12 and ipath.exists():
        rec["independentRulingsSha256"] = file_sha256(ipath)
    final = [r for r in rec["reviews"] if r["candidateFingerprint"] == rec["candidateFingerprint"]]
    rec["openFindings"] = {sev: max((r["confirmed"][sev] for r in final), default=0) if sev in BLOCKING
                           else sum(r["confirmed"][sev] for r in final) for sev in SEVERITIES}
    owner_flagged = [f"{r['reviewId']} {fid}" for r in rec["reviews"] for fid in r["confirmed"].get("ownerFlaggedIds") or []]
    if owner_flagged:
        rec["ownerFlaggedFindings"] = owner_flagged
    for k in ("leadFindingsBeforeRepair", "ownerLayerFlags", "limitations", "notes", "roundLimitWaiver", "escalation"):
        if k in meta:
            rec[k] = copy.deepcopy(meta[k])
    esc = rec.get("escalation")
    if isinstance(esc, dict) and isinstance(esc.get("file"), str):
        epath = evidence_dir(module, daf) / esc["file"]
        if epath.exists():
            esc["sha256"] = file_sha256(epath)
        else:
            problems.append(f"escalation file {esc['file']} not found")
    rec.setdefault("limitations", [])
    return rec, problems


MAX_REJECTED_BLOCKING = 5


def _valid_clean(rec: Dict[str, Any], r: Dict[str, Any]) -> bool:
    s = r["seeds"]
    # 1.2: a reviewer whose S1/S2 findings were rejected more than
    # MAX_REJECTED_BLOCKING times is guessing, not reading (sixth red-team
    # 2026-12-17: a spray of planted-vocabulary findings passed the test).
    return (r.get("candidateFingerprint") == rec["candidateFingerprint"] and r["role"] == "confirmation"
            and r["confirmed"]["S1"] == 0 and r["confirmed"]["S2"] == 0
            and r["confirmed"].get("rejectedBlocking", 0) <= MAX_REJECTED_BLOCKING
            and s["planted"] >= MIN_SEEDS and s["caught"] / s["planted"] >= MIN_SEED_RECALL)


def committed_packet_digests(module: str, daf: str) -> set:
    out = set()
    for kp in sorted(evidence_dir(module, daf).glob("*.key.json")):
        try:
            out.add(json.loads(kp.read_text(encoding="utf-8")).get("cleanPacketDigest"))
        except ValueError:
            out.add(kp.name)
    out.discard(None)
    return out


def committed_versions(module: str, daf: str) -> set:
    """The versions of the page that the committed keys show a reviewer saw.

    Packets that differ only in `context`, the few lines of the neighbouring
    amudim, are one version of the page: a correction on the neighbour, or
    the neighbour's text arriving, changes the packet and not the page
    (Kiddushin 42a, 2026-12-22, a fourth version whose packet gained the
    lines of 41b). A packet that is not stored, or does not match its digest,
    counts by itself, so nothing can leave the count this way."""
    out = set()
    for dg in committed_packet_digests(module, daf):
        packet = load_stored_packet(module, daf, str(dg))
        if packet is None or digest(packet) != dg:
            out.add(str(dg))
        else:
            out.add("page:" + digest({k: v for k, v in packet.items() if k != "context"}))
    return out


def ledger_count_problems(ledgers: Dict[str, int], final_fp: Any, waived: bool) -> List[str]:
    """At most two ledger audits of one version. An owner's round-limit
    waiver also covers extra ledger audits of an earlier, superseded version
    (owner decision on 8a and 15b, 2026-12-17); the final version stays at
    two, waiver or not."""
    return [f"{n} ledger audits of one version (limit 2)" for fp, n in ledgers.items()
            if n > 2 and not (waived and fp != final_fp)]


def waiver_problems(w: Any) -> List[str]:
    """1.2: a waiver names the owner's decision (the message or decision card
    id where the owner said go ahead), its date and the reason. The repository
    cannot authenticate the owner; history-check additionally refuses a new or
    changed waiver unless the pull request's manifest carries the owner's
    authorization."""
    if not (isinstance(w, dict) and re.fullmatch(r"cmsg_[0-9A-Za-z]{10,}", str(w.get("ownerDecision") or ""))
            and str(w.get("date") or "").strip() and len(str(w.get("reason") or "").strip()) >= 30):
        return ["roundLimitWaiver must be {ownerDecision: <the owner's message id>, date, reason of at least 30 characters}"]
    return []


def same_outside_context(module: str, daf: str, digests: Iterable[str]) -> bool:
    """True when the stored packets with these digests differ in nothing but
    `context`, the few lines of the neighbouring amudim. A version label is
    the hash of the page's own layers, so a letter corrected on the
    neighbour gives a new packet and the same label (24b, 2026-12-22, when
    the first Rashi line of 25a was corrected)."""
    seen = set()
    for dg in digests:
        packet = load_stored_packet(module, daf, str(dg))
        if packet is None or digest(packet) != dg:
            return False
        seen.add(digest({k: v for k, v in packet.items() if k != "context"}))
    return len(seen) == 1


def old_context_reviews(module: str, daf: str, rec: Dict[str, Any]) -> set:
    """Reviews of the final page made before a neighbouring amud changed.

    The packet of the last keyed review labelled with the final version is
    the final packet; `validate_record` requires it to be the one the live
    page builds. A review of another packet that is the same page outside
    `context` keeps its place in the record, its findings and its share of
    the limits, but it is never one of the two clean final reviews."""
    ev = evidence_dir(module, daf)
    final = {}
    for r in rec["reviews"]:
        kp = ev / f"{r.get('reviewId')}.key.json"
        if r.get("candidateFingerprint") == rec.get("candidateFingerprint") and kp.exists():
            final[r["reviewId"]] = str(_load(str(kp)).get("cleanPacketDigest"))
    if len(set(final.values())) < 2 or not same_outside_context(module, daf, set(final.values())):
        return set()
    last = list(final.values())[-1]
    return {rid for rid, dg in final.items() if dg != last}


def provenance_problems(module: str, daf: str, rec: Dict[str, Any], adjudication: Dict[str, Any]) -> List[str]:
    """1.2 checks of who did what. They make a missing or invented review
    something that has to be forged in several consistent places; they do not
    prove a review took place (see the standard)."""
    probs: List[str] = []
    seen: Dict[str, str] = {}
    ev = evidence_dir(module, daf)
    # Agent ids are unique across reviewers, independent adjudicators and the
    # escalation adjudicator: nobody rules on a page they also reviewed.
    others: List[Tuple[str, str]] = []
    ipath = independent_rulings_path(module, daf)
    if ipath.exists():
        for a in json.loads(ipath.read_text(encoding="utf-8")).get("adjudications") or []:
            others.append((str(a.get("adjudicatorId")), str(a.get("agentId") or "")))
    esc = rec.get("escalation") if isinstance(rec.get("escalation"), dict) else {}
    if esc:
        others.append((str(esc.get("adjudicatorId")), str(esc.get("agentId") or "")))
    for oid, aid in others:
        if aid in seen:
            probs.append(f"{oid}: agentId {aid} also ran {seen[aid]}")
        elif aid:
            seen[aid] = oid
    hb_digests: Dict[str, str] = {}
    for hb in sorted(ev.glob("*.handback.txt")):
        if hb.name in pinned_evidence(module, daf):
            continue
        d = file_sha256(hb)
        if d in hb_digests:
            probs.append(f"{hb.name}: same text as {hb_digests[d]}; every hand-back is its own session's report")
        hb_digests[d] = hb.name
    for r in rec["reviews"]:
        rid = r.get("reviewId")
        if not re.fullmatch(rf"{MEASURED_ID_PREFIX}-{re.escape(daf)}-[a-z]+\d*[a-z0-9]*", str(rid or "")):
            # Sixth red-team 2026-12-17: "../" in a review id moved its files
            # out of the immutable evidence folder.
            probs.append(f"{rid!r}: review id must be {MEASURED_ID_PREFIX}-{daf}-<letters><digits>")
            continue
        if legacy_review(module, daf, str(rid)):
            continue
        if r.get("provenance") == "not-recorded":
            if not _no_provenance(rec, r) or len(str(r.get("provenanceNote") or "").strip()) < 30:
                probs.append(f"{rid}: provenance not-recorded is only for a discovery review of an earlier version, with a provenanceNote")
            continue
        aid = str(r.get("agentId") or "")
        if not AGENT_ID.fullmatch(aid):
            probs.append(f"{rid}: agentId must be the id the harness gave the reviewer's own session")
        elif aid in seen:
            probs.append(f"{rid}: agentId {aid} also ran {seen[aid]}; every review needs its own session")
        else:
            seen[aid] = rid
        if r.get("contextId") != aid:
            probs.append(f"{rid}: contextId must equal agentId")
        if not model_family(r.get("reviewerModel")):
            probs.append(f"{rid}: reviewerModel must name one known model family ({', '.join(MODEL_FAMILIES)})")
    if not model_family(adjudication.get("leadModel")):
        probs.append("adjudication.json must name leadModel as a known model family")
    if ipath.exists() and rec.get("independentRulingsSha256") != file_sha256(ipath):
        probs.append("independent rulings file changed since the record was assembled")
    # Every review whose evidence is committed must be in the record, so a
    # review that found something cannot be left out.
    listed = {r.get("reviewId") for r in rec["reviews"]}
    esc_id = esc.get("adjudicatorId")
    esc_file = esc.get("file")
    pinned = pinned_evidence(module, daf)
    ind_ids = {oid for oid, _ in others if oid != esc_id}
    allowed = {"adjudication.json", "independent-rulings.json"}
    final_ledgers = [r.get("reviewId") for r in rec["reviews"]
                     if r.get("role") == "ledger" and r.get("candidateFingerprint") == rec.get("candidateFingerprint")]
    last_final_ledger = final_ledgers[-1] if final_ledgers else None
    for r in rec["reviews"]:
        rid = r.get("reviewId")
        if r.get("role") == "ledger":
            # A ledger entry's findings would never be read (third red-team
            # 2026-12-17: a reviewer listed as "ledger" hid a confirmed S1).
            allowed |= {f"{rid}.handback.txt", f"{rid}.ledger.json"}
            copy_p = ev / f"{rid}.ledger.json"
            lp = ledger_path(module, daf)
            if r.get("candidateFingerprint") == rec.get("candidateFingerprint") and copy_p.exists() and lp.exists():
                if rid == last_final_ledger:
                    if copy_p.read_bytes() != lp.read_bytes():
                        probs.append(f"{rid}: the page's ledger is not this audit's committed copy")
                else:
                    # An earlier ledger audit of the same final page (the
                    # standard allows two per version). Nothing was repaired
                    # after it, so every defect it recorded needs a lead
                    # ruling of S3 or NONE, and through _review_evidence an
                    # independent ruling; none can be skipped as repaired.
                    for d in ledger_rulings(json.loads(copy_p.read_text(encoding="utf-8"))):
                        lr = d.get("leadRuling")
                        if not (isinstance(lr, dict) and lr.get("severity") in ("S3", "NONE")
                                and len(str(lr.get("ruling") or "").strip()) >= 20):
                            probs.append(f"{rid}: earlier ledger audit of the final page records a defect at "
                                         f"{d.get('sugyaId')} {d.get('path')} with no lead ruling of S3 or NONE")
            continue
        allowed |= {f"{rid}.findings.json", f"{rid}.key.json", f"{rid}.handback.txt"}
        kp = ev / f"{rid}.key.json"
        if kp.exists() and kp.name not in pinned:
            dg = str(json.loads(kp.read_text(encoding="utf-8")).get("cleanPacketDigest") or "")
            if dg:
                allowed.add(packet_path(module, daf, dg).name)
    for oid in ind_ids:
        allowed.add(f"{oid}.handback.txt")
    allowed |= earlier_ledger_files(module, daf, {str(r.get("reviewId")) for r in rec["reviews"] if r.get("role") == "ledger"}, probs)
    if esc_id:
        # The escalation file is always <adjudicatorId>.json and the block is
        # validated whenever present (fourth red-team 2026-12-17: an
        # unvalidated block named a hidden review's files).
        if esc_file != f"{esc_id}.json":
            probs.append(f"escalation file must be named {esc_id}.json")
        allowed |= {f"{esc_id}.handback.txt", f"{esc_id}.json"}
    for f in sorted(ev.iterdir()) if ev.exists() else []:
        # Exact names only (second red-team: a review hidden under an
        # adjudicator id or an archive name was never read).
        if f.name not in allowed and not (f.name in pinned and re.fullmatch(r"(adjudication|record)-withdrawn-[0-9a-z-]+\.json", f.name)):
            probs.append(f"{f.name}: evidence file not tied to any review, adjudicator or escalation in the record")
    # A review's version label is bound to the packet its key was built from:
    # one packet, one label, and one label, one packet (red-team 2026-12-17:
    # relabelling reviews of the final page as other versions hid them).
    by_digest: Dict[str, set] = {}
    by_fp: Dict[str, set] = {}
    for r in rec["reviews"]:
        kp = ev / f"{r.get('reviewId')}.key.json"
        if not kp.exists() and legacy_review(module, daf, str(r.get("reviewId"))):
            continue
        if not kp.exists() and r.get("role") == "ledger" and r.get("candidateFingerprint") != rec.get("candidateFingerprint"):
            # A ledger audit has no seed key; it is bound by its own immutable
            # copy, whose fingerprint the template took from the page it
            # audited. It may stand on an earlier version only if that copy
            # names that version and a keyed review of the record names it too
            # (11b, 2026-12-17: ledger audits of repaired earlier versions).
            lp = ev / f"{r.get('reviewId')}.ledger.json"
            lfp = json.loads(lp.read_text(encoding="utf-8")).get("candidateFingerprint") if lp.exists() else None
            keyed = {x.get("candidateFingerprint") for x in rec["reviews"] if (ev / f"{x.get('reviewId')}.key.json").exists()}
            if lfp != r.get("candidateFingerprint") or lfp not in keyed:
                probs.append(f"{r.get('reviewId')}: a ledger audit of an earlier version must be bound by its own ledger copy to a version a keyed review names")
            continue
        if not kp.exists():
            # A review with no seed key cannot be bound to a packet, so it is
            # counted on the final page (second red-team: a keyless S1 review
            # labelled as an older version never blocked).
            if r.get("candidateFingerprint") != rec.get("candidateFingerprint"):
                probs.append(f"{r.get('reviewId')}: a review with no seed key must be labelled with the final version")
            if r.get("role") in ("discovery", "confirmation"):
                probs.append(f"{r.get('reviewId')}: a {r.get('role')} review needs its seed key")
            continue
        dg = json.loads(kp.read_text(encoding="utf-8")).get("cleanPacketDigest")
        by_digest.setdefault(str(dg), set()).add(r.get("candidateFingerprint"))
        by_fp.setdefault(str(r.get("candidateFingerprint")), set()).add(str(dg))
    for dg, fps in by_digest.items():
        if len(fps) > 1:
            probs.append(f"reviews of one packet ({dg[:12]}) carry different version labels")
    for fp, dgs in by_fp.items():
        if len(dgs) > 1 and not same_outside_context(module, daf, dgs):
            probs.append(f"version {fp[:12]} is labelled on reviews of different packets")
    return probs


def registry_problems(module: str, daf: str, details: Dict[str, Dict[str, Any]] | None = None) -> List[str]:
    """The registry must agree: every topic of a measured page is CERTIFIED there.

    details is corpus_status(module)[1] when the caller already has it: it
    covers the whole tractate, so recomputing it for each page made validate
    slower with every measured page."""
    if details is None:
        _, details = corpus_status(module)
    rows = {sid: d for sid, d in details.items() if d.get("daf") == daf}
    bad = sorted(f"{sid} is {d['state']}" for sid, d in rows.items() if d["state"] != "CERTIFIED")
    return [f"registry disagrees: {', '.join(bad)}"] if bad or not rows else []


def measured_prefix_dafs(module: str) -> List[str]:
    """Pages whose registry certificates carry measured-process review ids."""
    out = set()
    for sid, record in (load_registry(module).get("records") or {}).items():
        ids = [str((record.get(k) or {}).get("reviewId", "")) for k in ("firstPass", "secondPass", "finalAudit")]
        if any(i.startswith(MEASURED_ID_PREFIX) for i in ids) and record.get("daf"):
            out.add(record["daf"])
    return sorted(out, key=daf_sort_key)


def validate_record(module: str, rec: Any, live: bool = True,
                    details: Dict[str, Dict[str, Any]] | None = None) -> Tuple[str, List[str]]:
    """Return (state, problems). States: MEASURED, STALE, INCOMPLETE, INVALID, WITHDRAWN.

    Nothing in a record is taken on trust: seed counts are rescored from the
    key and findings files, confirmed counts are recounted from the findings
    and the lead's written rulings, the ledger is checked again, and the
    registry must show every topic CERTIFIED."""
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
    if str(rec.get("standardVersion")) not in KNOWN_STANDARD_VERSIONS:
        return "INVALID", [f"standardVersion must be one of {', '.join(KNOWN_STANDARD_VERSIONS)}"]
    unwithdrawn = {k: v for k, v in rec.items() if k != "withdrawn"}
    if not is_v12(rec) and not legacy_pinned(module, rec) and not (
            rec.get("withdrawn") is not None and legacy_pinned(module, unwithdrawn)):
        # A pinned 1.1 record may still be withdrawn: the withdrawal is the
        # only change history-check allows to an old record, and a withdrawn
        # record never measures its page.
        # Only the records frozen when 1.2 came in keep the 1.1 rules.
        return "INVALID", ["a record below standard 1.2 must be exactly a record pinned in scripts/baselines/measured_v11_pins.json"]
    wd = rec.get("withdrawn")
    if wd is not None:
        # The record is kept as history but no longer measures the page; the
        # page is not checked until it is measured again.
        if not (isinstance(wd, dict) and len(str(wd.get("reason", "")).strip()) >= 30 and str(wd.get("date", "")).strip()):
            return "INVALID", ["withdrawn needs a date and a reason of at least 30 characters"]
        return "WITHDRAWN", [f"withdrawn {wd['date']}: {wd['reason']}"]
    if digest(rec["layerFingerprints"]) != rec["candidateFingerprint"]:
        return "INVALID", ["candidateFingerprint is not the digest of layerFingerprints"]
    reviews = rec["reviews"]
    daf = rec["daf"]
    contexts = [r.get("contextId") for r in reviews]
    if len(set(contexts)) != len(contexts) or not all(isinstance(c, str) and c.strip() for c in contexts):
        problems.append("every review needs its own nonblank contextId")
    rids = [r.get("reviewId") for r in reviews]
    if len(set(rids)) != len(rids):
        problems.append("review ids must be unique")
    adjudication, apath = _load_adjudication(module, daf)
    if apath.exists() and rec.get("adjudicationSha256") != file_sha256(apath):
        problems.append("adjudication file changed since the record was assembled")
    v12 = is_v12(rec)
    if v12:
        problems.extend(provenance_problems(module, daf, rec, adjudication))
    for r in reviews:
        rid = r.get("reviewId")
        if r.get("role") not in ROLES or not isinstance(rid, str):
            problems.append(f"{rid}: unknown role or missing id")
            continue
        computed, probs = _review_evidence(module, daf, rid, r["role"], adjudication, v12=v12,
                                           no_provenance=_no_provenance(rec, r))
        problems.extend(probs)
        for k in ("seeds", "confirmed", "evidence"):
            if r.get(k) != computed[k]:
                problems.append(f"{rid}: recorded {k} {r.get(k)} does not match the evidence files ({computed[k]})")
    if problems:
        return "INVALID", problems

    clean = [r for r in reviews if _valid_clean(rec, r)]
    incomplete: List[str] = []
    candidates = {r["candidateFingerprint"] for r in reviews}
    versions = len(candidates)
    waived = len(str(rec.get("roundLimitWaiver", "")).strip()) >= 30
    if v12:
        # Every key committed for this page is a version some reviewer saw, so
        # a version cannot drop out of the count by leaving its review out of
        # the record (outside audit 2026-12-16). Packets that are the same
        # page with other neighbour lines are one version.
        versions = max(versions, len(committed_versions(module, daf)))
        waived = not waiver_problems(rec.get("roundLimitWaiver")) if "roundLimitWaiver" in rec else False
        if "roundLimitWaiver" in rec and not waived:
            incomplete.extend(waiver_problems(rec.get("roundLimitWaiver")))
        per: Dict[str, int] = {}
        ledgers: Dict[str, int] = {}
        for r in reviews:
            # Every review but the ledger counts, whatever its role label
            # (second red-team: extra reviewers relabelled as rechecks).
            if r["role"] != "ledger":
                per[r["candidateFingerprint"]] = per.get(r["candidateFingerprint"], 0) + 1
            else:
                ledgers[r["candidateFingerprint"]] = ledgers.get(r["candidateFingerprint"], 0) + 1
        incomplete.extend(ledger_count_problems(ledgers, rec.get("candidateFingerprint"), waived))
        for fp, n in per.items():
            if n > MAX_CONFIRMATIONS_PER_CANDIDATE:
                incomplete.append(f"{n} reviews of one version (limit {MAX_CONFIRMATIONS_PER_CANDIDATE}); "
                                  "reviewers are not replaced until two come back clean, the page is held for the owner")
        old_context = old_context_reviews(module, daf, rec)
        clean = [r for r in clean if not legacy_review(module, daf, str(r.get("reviewId"))) and r.get("reviewId") not in old_context]
        models = {model_family(r.get("reviewerModel")) for r in clean}
        if len(clean) < REQUIRED_CLEAN_REVIEWS:
            incomplete.append("the clean reviews of the final page must be reviews made under standard 1.2")
        if "escalation" in rec:
            if versions <= MAX_CANDIDATES:
                incomplete.append("an escalation block on a page within the version limit is not allowed")
            else:
                incomplete.extend("escalation: " + x for x in escalation_problems(module, daf, rec, candidates))
        if len(clean) >= REQUIRED_CLEAN_REVIEWS and len(models) < 2:
            incomplete.append("the clean reviews of the final page must come from at least two different models")
    if versions > MAX_CANDIDATES and not waived:
        if versions > ESCALATION_MAX_CANDIDATES:
            incomplete.append(f"{versions} versions of this page were reviewed (hard cap {ESCALATION_MAX_CANDIDATES} "
                              "with escalation); the page is held for the owner and needs roundLimitWaiver citing the owner's go-ahead")
        else:
            esc_probs = escalation_problems(module, daf, rec, candidates)
            if esc_probs:
                incomplete.append(f"{versions} versions of this page were reviewed (limit {MAX_CANDIDATES}); "
                                  "versions past the limit need a valid blind escalation adjudication: " + "; ".join(esc_probs))
    if len(clean) < REQUIRED_CLEAN_REVIEWS:
        incomplete.append(f"{len(clean)} of {REQUIRED_CLEAN_REVIEWS} required clean, valid reviews of the final candidate")
    final_ledgers = [r for r in reviews if r["role"] == "ledger" and r.get("candidateFingerprint") == rec["candidateFingerprint"]]
    if not any(r.get("ledgerCheck") == "PASS" for r in final_ledgers):
        incomplete.append("no passing claim ledger for the final candidate")
    of = rec["openFindings"]
    if of.get("S1", 0) or of.get("S2", 0):
        incomplete.append("open S1 or S2 findings remain")
    for r in reviews:
        if r.get("candidateFingerprint") == rec["candidateFingerprint"] and (r["confirmed"]["S1"] or r["confirmed"]["S2"]):
            incomplete.append(f"review {r.get('reviewId')} confirmed S1 or S2 findings on the final candidate")
    flags = [str(x).strip() for x in (rec.get("ownerLayerFlags") or [])]
    for r in reviews:
        for fid in (r.get("confirmed") or {}).get("ownerFlaggedIds") or []:
            head = f"{r.get('reviewId')} {fid}"
            # each flag is its own entry that opens with "<reviewId> <findingId>"
            if not any(x.startswith(head) and (len(x) == len(head) or not (x[len(head)].isalnum() or x[len(head)] == "_"))
                       for x in flags):
                incomplete.append(f"owner-layer finding {r.get('reviewId')} {fid} is not listed in ownerLayerFlags")
    if incomplete:
        return "INCOMPLETE", incomplete
    if live:
        fp = layer_fingerprints(module, daf)
        changed = sorted(k for k in fp if rec["layerFingerprints"].get(k) != fp[k])
        if changed:
            return "STALE", [f"layers changed since measurement: {', '.join(changed)}"]
        # The page is the measured one, so the evidence can be bound to it.
        packet = build_packet(module, daf)
        if is_v12(rec):
            for r in reviews:
                kp = evidence_dir(module, daf) / f"{r['reviewId']}.key.json"
                if r.get("candidateFingerprint") != rec["candidateFingerprint"] and kp.exists() \
                        and _load(str(kp)).get("cleanPacketDigest") == digest(packet):
                    return "INVALID", [f"{r['reviewId']}: a review of the final page is labelled as another version"]
        for r in reviews:
            if r.get("candidateFingerprint") != rec["candidateFingerprint"] or "key" not in r["evidence"]:
                continue
            if is_v12(rec) and r["reviewId"] in old_context:
                continue
            key = _load(str(evidence_dir(module, daf) / f"{r['reviewId']}.key.json"))
            # A review counts for the final page only if its packet was built
            # from exactly this page. The planted-value check below cannot see a
            # review of an earlier version relabelled as final (re-review
            # 2026-12-11).
            if key.get("cleanPacketDigest") != digest(packet):
                return "INVALID", [f"{r['reviewId']}: its packet was built from a different page than the measured one "
                                   f"(packet digest {str(key.get('cleanPacketDigest'))[:12]}, page {digest(packet)[:12]})"]
            if r.get("role") == "confirmation":
                fdoc = _load(str(evidence_dir(module, daf) / f"{r['reviewId']}.findings.json"))
                fprobs = check_findings(packet, fdoc)
                if fprobs:
                    return "INVALID", [f"{r['reviewId']}: findings file fails the findings rules: {fprobs[0]}"]
            for seed in key["seeds"]:
                for e in seed["edits"]:
                    try:
                        now = _read_packet_value(packet, e["path"])
                    except (KeyError, IndexError, TypeError, AttributeError):
                        now = None
                    if now != e["before"]:
                        return "INVALID", [f"{r['reviewId']}: planted error {seed['id']} was not planted in this page ({e['path']} differs)"]
        ledger_problems = ledger_check(module, daf, _load(str(ledger_path(module, daf))))
        if ledger_problems:
            return "INCOMPLETE", [f"claim ledger fails on the live page: {ledger_problems[0]}"] + ledger_problems[1:5]
        from content_lints import lint_daf

        lint_hits = [h for h in lint_daf(daf, load_built_content(module)["dc"][daf])
                     if h["rule"] != "segment-continuity"]
        if lint_hits:
            return "INCOMPLETE", [f"content lint hit on a measured page: {h['key']}" for h in lint_hits]
        reg = registry_problems(module, daf, details)
        if reg:
            return "INCOMPLETE", reg
    return "MEASURED", []


REAL_ERROR_BENCHMARK = REPO / "docs" / "reports" / "data" / "real-error-benchmark" / "summary.json"


def measured_numbers(rec: Dict[str, Any], pooled: Tuple[int, int] | None = None) -> Dict[str, Any]:
    """The numbers a certificate publishes instead of the word 'perfect'.

    Planted-error recall and real-error recall are published separately. No
    survival probability is published: planted errors are cruder than real
    ones and reviewers' misses are not independent, so any such figure
    overstates what the reviews show (outside audit 2026-12-16)."""
    final = [r for r in rec["reviews"] if r.get("candidateFingerprint") == rec["candidateFingerprint"] and r["role"] in ("confirmation", "ledger")]
    planted = sum(r["seeds"]["planted"] for r in rec["reviews"])
    caught = sum(r["seeds"]["caught"] for r in rec["reviews"])
    pk, pn = pooled if pooled else (caught, planted)
    low = wilson_lower(pk, pn)
    # Only reviews that passed their own planted-error test count here.
    old = old_context_reviews(rec["module"], rec["daf"], rec) if is_v12(rec) else set()
    k = sum(1 for r in final if _valid_clean(rec, r) and r.get("reviewId") not in old)
    real = None
    if REAL_ERROR_BENCHMARK.exists():
        b = json.loads(REAL_ERROR_BENCHMARK.read_text(encoding="utf-8"))
        real = {x: b.get(x) for x in ("pages", "distinctRealErrors", "perReviewerCaught", "perReviewerChances", "perReviewerRecallLower95", "eitherOfTwoCaught")}
    return {
        "seedsPlanted": planted, "seedsCaught": caught,
        "seedRecall": round(caught / planted, 3) if planted else None,
        "pooledSeedRecall": round(pk / pn, 3) if pn else None,
        "pooledSeedRecallLower95": round(low, 3),
        "cleanReviewsOfFinalCandidate": k,
        "realErrorBenchmark": real,
        "note": "Planted-error recall measures reviewers on crude, known errors and is a ceiling. Real-error recall comes from "
                "the benchmark of real errors found on pages as first written. Neither is a probability that this page is error free.",
    }


def pooled_seed_counts(module: str) -> Tuple[int, int]:
    k = n = 0
    d = assurance_dir(module)
    for p in sorted(d.glob("*.json")) if d.exists() else []:
        for r in json.loads(p.read_text(encoding="utf-8")).get("reviews") or []:
            k += r["seeds"]["caught"]
            n += r["seeds"]["planted"]
    return k, n


WAIVER_AUTH = "ownerApprovedRoundLimitWaiver"


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, check=True, capture_output=True, text=True).stdout


def history_problems(module: str, base: str) -> List[str]:
    """Pull-request check that the measured history only grows (outside audit
    2026-12-16: earlier versions could be left out of the version count).

    Against the base branch: no assurance record disappears; every review and
    every version a base record lists is still listed (a withdrawn record is
    kept whole); every committed findings, key and hand-back file is
    unchanged; no lead ruling or independent ruling already committed is
    changed; and a new or changed roundLimitWaiver needs the owner's
    authorization on the pull request's manifest."""
    probs: List[str] = []
    root = assurance_dir(module).relative_to(REPO).as_posix()
    try:
        base_files = [x for x in _git("ls-tree", "-r", "--name-only", base, "--", root).splitlines() if x]
        # An evidence file equal to the base's has nothing to compare; reading
        # each of several thousand from git took minutes.
        differs = set(_git("diff", "--name-only", "--no-renames", base, "--", root).splitlines())
    except subprocess.CalledProcessError as e:
        return [f"cannot read {base}: {e.stderr.strip()}"]
    for bf in base_files:
        hp = REPO / bf
        if not hp.exists():
            probs.append(f"{bf}: deleted (measured history only grows; withdraw a record instead)")
            continue
        if "/evidence/" in bf and bf not in differs:
            continue
        name = Path(bf).name
        old_text = "" if bf.endswith(".gz") else _git("show", f"{base}:{bf}")
        if "/evidence/" in bf and name not in ("adjudication.json", "independent-rulings.json"):
            # Every evidence file except the two append-only ruling files is
            # immutable once committed (red-team 2026-12-17: an escalation
            # file could be edited after commit).
            old_bytes = subprocess.run(["git", "show", f"{base}:{bf}"], cwd=REPO, check=True, capture_output=True).stdout
            if hp.read_bytes() != old_bytes:
                probs.append(f"{bf}: committed evidence changed")
            continue
        if not bf.endswith(".json"):
            continue
        old, new = json.loads(old_text), json.loads(hp.read_text(encoding="utf-8"))
        if name == "adjudication.json":
            for rid, rows in (old.get("reviews") or {}).items():
                for fid, ruling in (rows or {}).items():
                    if ((new.get("reviews") or {}).get(rid) or {}).get(fid) != ruling:
                        probs.append(f"{bf}: lead ruling {rid}/{fid} changed after it was committed")
            if old.get("leadModel") and new.get("leadModel") != old.get("leadModel"):
                probs.append(f"{bf}: leadModel changed")
        elif "/negation-checks/" in bf:
            # scripts/rashi_negation_check.py: readings are added, never taken back.
            if [c for c in old.get("checks") or [] if c not in (new.get("checks") or [])]:
                probs.append(f"{bf}: a committed negation check changed or was removed")
        elif name == "independent-rulings.json":
            have = {json.dumps(a, sort_keys=True) for a in new.get("adjudications") or []}
            for a in old.get("adjudications") or []:
                if json.dumps(a, sort_keys=True) not in have:
                    probs.append(f"{bf}: independent adjudication {a.get('adjudicatorId')} changed or removed")
        elif "reviews" in old and "/evidence/" not in bf and "/ledgers/" not in bf:
            if new != old and new.get("standardVersion") != STANDARD_VERSION \
                    and {k: v for k, v in new.items() if k != "withdrawn"} != {k: v for k, v in old.items() if k != "withdrawn"}:
                # A record written or rewritten in a pull request is under the
                # standard in force; only a withdrawal may touch an old one
                # (red-team 2026-12-17: standardVersion could be lowered).
                probs.append(f"{bf}: a new or rewritten record must declare standardVersion {STANDARD_VERSION}")
            if old.get("withdrawn") is not None:
                # A withdrawn record may be replaced by a new measurement. Its
                # evidence files stay (checked above), and under 1.2 every
                # committed key counts as a version.
                continue
            new_rids = {r.get("reviewId") for r in new.get("reviews") or []}
            new_fps = {r.get("candidateFingerprint") for r in new.get("reviews") or []}
            new_rows = {r.get("reviewId"): r for r in new.get("reviews") or []}
            for r in old.get("reviews") or []:
                if r.get("reviewId") not in new_rids:
                    probs.append(f"{bf}: review {r.get('reviewId')} dropped from the record")
                    continue
                for k in ("role", "candidateFingerprint", "agentId", "reviewerModel", "contextId"):
                    if k in r and new_rows[r.get("reviewId")].get(k) != r.get(k):
                        # Second red-team 2026-12-17: roles and version labels
                        # of listed reviews could be rewritten.
                        probs.append(f"{bf}: {k} of review {r.get('reviewId')} changed after it was committed")
                if r.get("candidateFingerprint") not in new_fps:
                    probs.append(f"{bf}: reviewed version {str(r.get('candidateFingerprint'))[:12]} dropped from the record")
    for hp in sorted(assurance_dir(module).glob("*.json")):
        rel = hp.relative_to(REPO).as_posix()
        if rel not in base_files and json.loads(hp.read_text(encoding="utf-8")).get("standardVersion") != STANDARD_VERSION:
            probs.append(f"{rel}: a new record must declare standardVersion {STANDARD_VERSION}")
    pins_rel = V11_PINS.relative_to(REPO).as_posix() if V11_PINS.is_relative_to(REPO) else None
    if pins_rel:
        try:
            old_pins = json.loads(_git("show", f"{base}:{pins_rel}")).get(module) or {}
        except subprocess.CalledProcessError:
            old_pins = None
        if old_pins is not None:
            new_pins = _pins(module)
            for part in ("records", "evidence"):
                for k, v in (new_pins.get(part) or {}).items():
                    if (old_pins.get(part) or {}).get(k) != v:
                        probs.append(f"{pins_rel}: {part} pin {k} is new or changed; pins may only be removed")
    manifest = REPO / ".worker-manifest.json"
    auths = set()
    if manifest.exists():
        try:
            base_manifest = _git("show", f"{base}:.worker-manifest.json")
        except subprocess.CalledProcessError:
            base_manifest = None
        # As in ci-check, a manifest counts only when this pull request wrote
        # it (fifth red-team 2026-12-17: a merged authorization was reused).
        if manifest.read_text(encoding="utf-8") != base_manifest:
            auths = set(json.loads(manifest.read_text(encoding="utf-8")).get("authorizations") or [])
    for hp in sorted(assurance_dir(module).glob("*.json")):
        rel = hp.relative_to(REPO).as_posix()
        new_w = json.loads(hp.read_text(encoding="utf-8")).get("roundLimitWaiver")
        old_w = json.loads(_git("show", f"{base}:{rel}")).get("roundLimitWaiver") if rel in base_files else None
        if new_w is not None and new_w != old_w and WAIVER_AUTH not in auths:
            probs.append(f"{rel}: a new or changed roundLimitWaiver needs the {WAIVER_AUTH} authorization on the manifest")
    return probs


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
    p.add_argument("--avoid-path", action="append", default=[],
                   help="regex over packet paths that no plant may touch (for example a previous-amud background "
                        "field the reviewer cannot judge from this amud); the rng seed is stepped up until no plant "
                        "touches one, and the key records the seed used, so it still recomputes")
    add("check-findings", "--packet", "--findings")
    add("score", "--key", "--findings")
    add("fingerprint", "--daf")
    add("ledger-template", "--daf", "--out")
    add("ledger-check", "--daf", "--ledger")
    add("ledger-to-final-audit", "--daf", "--ledger", "--out-dir")
    p = add("adjudication-template", "--daf", "--out")
    p.add_argument("--reviews", nargs="+", required=True)
    add("record", "--daf", "--meta", "--out")
    p = add("validate")
    p.add_argument("--strict", action="store_true", help="also fail on any record that is not MEASURED and on any measured-id page with no MEASURED record (STALE always fails)")
    add("status")
    add("list-checked")
    add("history-check", "--base")
    add("store-packet", "--daf", "--packet")
    args = ap.parse_args()

    if args.cmd == "store-packet":
        pk = _load(args.packet)
        if pk.get("daf") != args.daf:
            print("packet is for another page", file=sys.stderr)
            return 1
        print(store_packet(args.module, args.daf, pk))
        return 0
    if args.cmd == "history-check":
        problems = history_problems(args.module, args.base)
        for x in problems:
            print("PROBLEM:", x)
        print("measured history:", "FAIL" if problems else "only grows")
        return 1 if problems else 0
    if args.cmd == "list-checked":
        # The app's "checked" label (owner decision 2026-12-11): a topic counts as
        # checked only when the registry computes it CERTIFIED (trusted) AND its
        # page has an assurance record that validates as MEASURED right now.
        _, details = corpus_status(args.module)
        d = assurance_dir(args.module)
        measured = set()
        for path in (sorted(d.glob("*.json")) if d.exists() else []):
            rec = json.loads(path.read_text(encoding="utf-8"))
            state, _ = validate_record(args.module, rec, details=details)
            if state == "MEASURED" and path.stem == rec.get("daf"):
                measured.add(path.stem)
        ids = sorted(sid for sid, x in details.items() if x["state"] == "CERTIFIED" and x["daf"] in measured)
        print(json.dumps(ids))
        return 0

    if args.cmd == "packet":
        _dump(build_packet(args.module, args.daf), args.out)
    elif args.cmd == "seed":
        got = seed_avoiding(_load(args.packet), args.rng, args.avoid_path)
        if got is None:
            print("no rng seed in 500 tries keeps the plants off --avoid-path", file=sys.stderr)
            return 1
        seeded, key = got
        rng_seed = key["rngSeed"]
        if rng_seed != args.rng:
            print(f"rng {args.rng} touched an avoided path; used rng {rng_seed}", file=sys.stderr)
        _dump(seeded, args.out)
        _dump(key, args.key)
        print(f"planted {len(key['seeds'])} errors", file=sys.stderr)
        if len(key["seeds"]) < MIN_SEEDS:
            print(f"only {len(key['seeds'])} errors could be planted; a review of this packet cannot be valid (minimum {MIN_SEEDS}). "
                  "Try another --rng value.", file=sys.stderr)
            return 1
    elif args.cmd == "check-findings":
        packet_doc, findings_doc = _load(args.packet), _load(args.findings)
        problems = check_findings(packet_doc, findings_doc, whole_words=True)
        # Path form (not part of validate, so records assembled before
        # 2026-12-16 keep their meaning): every path must exist in this packet
        # and an English quote must stand at one of its paths.
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from reviewer_selfcheck import coverage_problems, path_problems
        problems += path_problems(packet_doc, findings_doc) + coverage_problems(packet_doc, findings_doc)
        for x in problems:
            print("PROBLEM:", x)
        return 1 if problems else 0
    elif args.cmd == "score":
        _dump(score_seeds(_load(args.key), _load(args.findings), quote_required=STANDARD_VERSION == "1.2"), None)
    elif args.cmd == "fingerprint":
        _dump({"candidateFingerprint": candidate_fingerprint(args.module, args.daf), "layers": layer_fingerprints(args.module, args.daf)}, None)
    elif args.cmd == "ledger-template":
        _dump(ledger_template(args.module, args.daf), args.out)
    elif args.cmd == "ledger-check":
        problems = ledger_check(args.module, args.daf, _load(args.ledger), new=True)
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
    elif args.cmd == "adjudication-template":
        _dump(adjudication_template(args.module, args.daf, args.reviews), args.out)
    elif args.cmd == "record":
        rec, problems = build_record(args.module, args.daf, _load(args.meta))
        for x in problems:
            print("PROBLEM:", x, file=sys.stderr)
        if problems:
            print("record not written: fix the evidence first", file=sys.stderr)
            return 1
        _dump(rec, args.out or str(assurance_dir(args.module) / f"{args.daf}.json"))
        state, why = validate_record(args.module, rec)
        print(f"{args.daf}: {state}", file=sys.stderr)
        for x in why:
            print(f"  - {x}", file=sys.stderr)
        return 0 if state == "MEASURED" else 1
    elif args.cmd in ("validate", "status"):
        d = assurance_dir(args.module)
        strict = bool(getattr(args, "strict", False))
        bad = 0
        pooled = pooled_seed_counts(args.module)
        files = sorted(d.glob("*.json"), key=lambda p: daf_sort_key(p.stem)) if d.exists() else []
        states: Dict[str, str] = {}
        counts, details = corpus_status(args.module)
        for path in files:
            rec = json.loads(path.read_text(encoding="utf-8"))
            state, problems = validate_record(args.module, rec, details=details)
            if path.stem != rec.get("daf"):
                state, problems = "INVALID", ["file name does not match daf"]
            states[path.stem] = state
            nums = measured_numbers(rec, pooled) if state != "INVALID" else {}
            print(f"{path.stem:>4}  {state:<10} clean reviews {nums.get('cleanReviewsOfFinalCandidate', '-')}, "
                  f"planted errors caught {nums.get('seedsCaught', '-')}/{nums.get('seedsPlanted', '-')}")
            for x in problems:
                print(f"      - {x}")
            # A STALE record means content of a measured page changed after it was
            # measured. That always fails: the page needs the full measurement again
            # in the same pull request (docs/certification-standard.md). Only a page
            # that has never been measured may wait for its first record (pending).
            if state in ("INVALID", "INCOMPLETE", "STALE") or (strict and state != "MEASURED"):
                bad += 1
        pending = [daf for daf in measured_prefix_dafs(args.module) if daf not in states]
        for daf in pending:
            print(f"{daf:>4}  NO MEASURED RECORD  the registry holds {MEASURED_ID_PREFIX} certificates for this page")
        if len(pending) > (0 if strict else MAX_PENDING_RECORDS):
            bad += 1
            print(f"{len(pending)} page(s) carry {MEASURED_ID_PREFIX} certificates without a MEASURED record "
                  f"(allowed: {0 if strict else MAX_PENDING_RECORDS})")
        measured = sum(1 for v in states.values() if v == "MEASURED")
        print(f"{len(files)} assurance record(s), {measured} MEASURED; pooled planted-error recall {pooled[0]}/{pooled[1]}")
        print("registry topics: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items()))
              + ". A page is done only when it is MEASURED here; CERTIFIED in the registry alone is not enough.")
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
