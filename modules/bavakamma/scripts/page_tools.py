#!/usr/bin/env python3
"""
page_tools.py - write a new page of Bava Kamma without typing coordinates.

  python3 scripts/page_tools.py packet 2a --out packet.json
      The author's packet: every printed Gemara line, every Sefaria segment
      with its line id and the printed lines it covers, every printed Rashi
      line, and the edges of the neighbouring pages. It needs no topic
      division, so it can be written before anything about the page exists.

  python3 scripts/page_tools.py assemble 2a --draft draft.json [--check]
      Turn the author's draft into assets/pages/2a.json and
      assets/learning/bavakamma/2a.learning.json. Ids, line numbers, ranges,
      Sefaria references and the page-end catchword are filled in here; the
      author gives only words, topic sizes, line ids and printed lines.
      It stops with a list of every problem and writes nothing.

  python3 scripts/page_tools.py draft 2a --out draft.json
      The way back: the draft form of a page that is already assembled.

Draft form:

  {"topic": "<daf topic line, 60 to 140 characters>",
   "summary": "...",
   "glossary": [{"he": "...", "translit": "...", "en": "..."}],
   "sugyot": [{
      "segments": 5,                      number of Sefaria segments, in order
      "display": {"title", "whats", "hint"},
      "learning": {"learnerQuestion", "coreTension", "coreMove", "resolution",
                   "takeaway": {"type", "text"}, "ahaMoment", "learningBlocker", "memoryAnchor"},
      "steps": [{"type", "label", "speaker", "text", "refs": [["l06", 7, "note"]]}],
      "prerequisiteKnowledge": [], "misconceptions": [{"misconception", "correction"}],
      "requiresUnderstanding": [], "relatedSugyot": [{"daf", "sugyaId", "reason"}],
      "visualizableElements": [{"type", "item"}],
      "quizSeeds": [{"question", "answer", "refs": [...]}],
      "finalRuling": "", "difficulty": "...", "alternateAngles": [], "topicTags": []}],
   "rashi": [{"n": 1, "en": "...", "links": ["l01a"]}]}

A ref is [line id without the page prefix, printed line, note]. The printed
line must be one of the lines that segment covers.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import init_source_store as store  # noqa: E402
from pages import ROOT, TRACTATE, PAGES_DIR  # noqa: E402

LEARN = ROOT / "assets" / "learning" / "bavakamma"
RAW = ROOT / "assets" / "talmuddev"
SUGYA_KEYS = {"segments", "display", "learning", "steps", "prerequisiteKnowledge", "misconceptions",
              "requiresUnderstanding", "relatedSugyot", "visualizableElements", "quizSeeds", "finalRuling",
              "difficulty", "alternateAngles", "topicTags"}
LEARNING_KEYS = {"learnerQuestion", "coreTension", "coreMove", "resolution", "takeaway", "ahaMoment",
                 "learningBlocker", "memoryAnchor"}
DASH = re.compile("[\u2013\u2014]")


def pad(daf):
    return f"{int(daf[:-1]):03d}{daf[-1]}"


def raw(daf):
    return json.loads((RAW / f"{daf}.json").read_text(encoding="utf-8"))


def segments(daf):
    """Every source line of the page with its final id. The page-end catchword
    is the last one and carries "catchword": true."""
    snap = json.loads((store.SNAP / f"{daf}.json").read_text(encoding="utf-8"))
    rows, _ = store.place_page(daf, [len(snap["he"])])
    seen, freq = Counter(), Counter(r[0] for r in rows)
    out = []
    for i, (vl, he, en, kind) in enumerate(rows, 1):
        suffix = ""
        if freq[vl] > 1:
            suffix = chr(ord("a") + seen[vl])
            seen[vl] += 1
        row = {"id": f"l{vl:02d}{suffix}", "kind": kind, "printedLines": [vl, vl + he.count("\n")], "he": he.replace("\n", " / "), "en": en}
        if i > len(snap["he"]):
            row["catchword"] = True
        else:
            row["segment"] = i
        out.append(row)
    return out


def rashi_lines(daf):
    return [r for r in raw(daf).get("rashi", []) if r and r.strip()]


def packet(daf):
    i = TRACTATE.index(daf)
    doc = {
        "daf": daf,
        "printedGemara": [f"{n}: {t}" for n, t in enumerate(raw(daf)["lines"], 1)],
        "segments": segments(daf),
        "printedRashi": [f"{n}: {t}" for n, t in enumerate(rashi_lines(daf), 1)],
    }
    if i:
        doc["previousAmud"] = {"daf": TRACTATE[i - 1], "printedGemara": [f"{n}: {t}" for n, t in enumerate(raw(TRACTATE[i - 1])["lines"], 1)][-14:]}
    if i + 1 < len(TRACTATE):
        doc["nextAmud"] = {"daf": TRACTATE[i + 1], "printedGemara": [f"{n}: {t}" for n, t in enumerate(raw(TRACTATE[i + 1])["lines"], 1)][:5],
                           "printedRashi": [f"{n}: {t}" for n, t in enumerate(rashi_lines(TRACTATE[i + 1]), 1)][:3]}
    return doc


def strings(value, path=""):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings(v, f"{path}.{k}")
    elif isinstance(value, list):
        for n, v in enumerate(value):
            yield from strings(v, f"{path}[{n}]")


def assemble(daf, draft):
    """(page file, learning file, problems)"""
    segs = segments(daf)
    real = [s for s in segs if not s.get("catchword")]
    by_id = {s["id"]: s for s in segs}
    bad = []
    prefix = f"bavakamma-{pad(daf)}-"

    def refs(rows, where):
        out = []
        for r in rows or []:
            if not (isinstance(r, list) and len(r) == 3):
                bad.append(f"{where}: a ref is [line id, printed line, note], not {r!r}")
                continue
            lid, line, note = r
            s = by_id.get(lid)
            if not s:
                bad.append(f"{where}: no line {lid} on this page")
            elif not s["printedLines"][0] <= line <= s["printedLines"][1]:
                bad.append(f"{where}: {lid} covers printed lines {s['printedLines']}, not {line}")
            elif lid not in own:
                bad.append(f"{where}: {lid} is not in this topic")
            out.append({"sourceType": "gemara", "lineId": prefix + lid, "vilnaLine": line, "note": note})
        return out

    for where, text in strings(draft):
        if DASH.search(text):
            bad.append(f"{where}: em or en dash")
        if text != text.strip() or "  " in text:
            bad.append(f"{where}: outer or double space")
    counts = [s.get("segments") for s in draft["sugyot"]]
    if not all(type(c) is int and c > 0 for c in counts) or sum(counts) != len(real):
        return None, None, bad + [f"topic sizes {counts} must add up to {len(real)} segments"]
    sugyot, k = [], 0
    for n, s in enumerate(draft["sugyot"], 1):
        where = f"sugyot[{n - 1}]"
        if set(s) != SUGYA_KEYS:
            bad.append(f"{where}: keys missing {sorted(SUGYA_KEYS - set(s))}, unknown {sorted(set(s) - SUGYA_KEYS)}")
            k += s["segments"]
            continue
        if set(s["learning"]) != LEARNING_KEYS or set(s["learning"].get("takeaway") or {}) != {"type", "text"}:
            bad.append(f"{where}.learning: must hold exactly {sorted(LEARNING_KEYS)}, takeaway with type and text")
        if set(s["display"]) != {"title", "whats", "hint"}:
            bad.append(f"{where}.display: must hold exactly title, whats, hint")
        mine = real[k:k + s["segments"]]
        k += s["segments"]
        if n == len(draft["sugyot"]):
            mine = mine + segs[len(real):]
        own = {x["id"] for x in mine}
        # The catchword takes the number after the last segment; Sefaria has no such line.
        sref = [f"Bava_Kamma.{daf}.{x.get('segment', len(real) + 1)}" for x in mine]
        lines = [{"vilnaLine": x["printedLines"][0], "sefariaRef": ref} for x, ref in zip(mine, sref)]
        sugyot.append({
            "sugyaNumber": n,
            "id": f"{prefix}s{n:02d}",
            "lineRange": {"startVilnaLine": mine[0]["printedLines"][0], "endVilnaLine": mine[-1]["printedLines"][1]},
            "lines": lines,
            "sefariaRefs": sref,
            "display": s["display"],
            "learning": s["learning"],
            "argumentFlow": [{"id": f"s{n:02d}-step-{i:02d}", "type": t["type"], "label": t["label"], "speaker": t["speaker"],
                              "text": t["text"], "sourceRefs": refs(t.get("refs"), f"{where}.steps[{i - 1}]")}
                             for i, t in enumerate(s["steps"], 1)],
            "conceptRefs": [],
            "requiresUnderstanding": s["requiresUnderstanding"],
            "prerequisiteKnowledge": s["prerequisiteKnowledge"],
            "misconceptions": s["misconceptions"],
            "relatedSugyot": s["relatedSugyot"],
            "visualizableElements": s["visualizableElements"],
            "quizSeeds": [{"question": q["question"], "answer": q["answer"], "sourceRefs": refs(q.get("refs"), f"{where}.quizSeeds[{i}]")}
                          for i, q in enumerate(s["quizSeeds"])],
            "finalRuling": s["finalRuling"],
            "difficulty": s["difficulty"],
            "alternateAngles": s["alternateAngles"],
            "topicTags": s["topicTags"],
            "review": {"content": "ai_generated", "sourceRefs": "ai_generated"},
        })
        for i, t in enumerate(s["steps"]):
            if not t.get("refs"):
                bad.append(f"{where}.steps[{i}]: no source ref")
        for lid in s["requiresUnderstanding"]:
            if not re.fullmatch(r"bavakamma-\d{3}[ab]-s\d{2}", lid):
                bad.append(f"{where}.requiresUnderstanding: {lid!r} is not a topic id")
    printed = rashi_lines(daf)
    rashi = draft.get("rashi") or []
    if [r.get("n") for r in rashi] != list(range(1, len(printed) + 1)):
        bad.append(f"rashi must have one entry for each of the {len(printed)} printed lines, in order")
    for r in rashi:
        if not (r.get("en") or "").strip():
            bad.append(f"rashi {r.get('n')}: no English")
        if not r.get("links"):
            bad.append(f"rashi {r.get('n')}: no link")
        for lid in r.get("links") or []:
            if lid not in by_id:
                bad.append(f"rashi {r.get('n')}: no line {lid} on this page")
    page = {"topic": draft["topic"], "counts": counts}
    learning = {
        "daf": daf, "canonicalRef": f"Bava Kamma {daf}", "summary": draft["summary"],
        "review": {"learning": "ai_generated", "argumentFlow": "ai_generated", "sourceRefs": "ai_generated"},
        "glossary": draft["glossary"], "sugyot": sugyot,
        "rashiTranslations": [{"vilnaLine": r["n"], "en": r["en"], "linkedGemaraLineIds": [prefix + x for x in r["links"]]} for r in rashi],
    }
    return page, learning, bad


def to_draft(daf):
    page = json.loads((PAGES_DIR / f"{daf}.json").read_text(encoding="utf-8"))
    doc = json.loads((LEARN / f"{daf}.learning.json").read_text(encoding="utf-8"))
    cut = len(f"bavakamma-{pad(daf)}-")

    def refs(rows):
        return [[r["lineId"][cut:], r["vilnaLine"], r.get("note", "")] for r in rows or []]

    out = {"topic": page["topic"], "summary": doc["summary"], "glossary": doc["glossary"], "sugyot": []}
    for s, c in zip(doc["sugyot"], page["counts"]):
        row = {"segments": c, "display": s["display"], "learning": s["learning"],
               "steps": [{"type": t["type"], "label": t["label"], "speaker": t["speaker"], "text": t["text"], "refs": refs(t.get("sourceRefs"))}
                         for t in s["argumentFlow"]],
               "quizSeeds": [{"question": q["question"], "answer": q["answer"], "refs": refs(q.get("sourceRefs"))} for q in s["quizSeeds"]]}
        for key in SUGYA_KEYS - set(row):
            row[key] = s.get(key, "" if key == "finalRuling" else [])
        out["sugyot"].append(row)
    out["rashi"] = [{"n": r["vilnaLine"], "en": r["en"], "links": [x[cut:] for x in r["linkedGemaraLineIds"]]} for r in doc["rashiTranslations"]]
    return out


def dump(doc, path, indent):
    Path(path).write_text(json.dumps(doc, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("packet", "assemble", "draft"))
    ap.add_argument("daf")
    ap.add_argument("--out")
    ap.add_argument("--draft")
    ap.add_argument("--check", action="store_true", help="assemble: report problems, write nothing")
    a = ap.parse_args()
    if a.daf not in TRACTATE:
        ap.error(f"{a.daf} is not a page of the tractate")
    if a.cmd in ("packet", "draft"):
        dump((packet if a.cmd == "packet" else to_draft)(a.daf), a.out, 1)
        return 0
    page, learning, bad = assemble(a.daf, json.loads(Path(a.draft).read_text(encoding="utf-8")))
    if bad:
        print(f"{len(bad)} problem(s), nothing written:\n  " + "\n  ".join(bad))
        return 1
    if not a.check:
        PAGES_DIR.mkdir(parents=True, exist_ok=True)
        dump(page, PAGES_DIR / f"{a.daf}.json", 1)
        dump(learning, LEARN / f"{a.daf}.learning.json", 2)
    print(f"OK: {a.daf}, {len(learning['sugyot'])} topic(s), {len(learning['rashiTranslations'])} Rashi lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
