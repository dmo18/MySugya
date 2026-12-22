#!/usr/bin/env python3
"""
test_validate_source_refs.py - unit tests for the sourceRefs integrity
classifier and the dry-run migration preview.

Runs against synthetic fixtures so each defect class is exercised
deliberately, plus a small number of corpus-level assertions that would
catch the classifier silently drifting away from the real data.

Run: cd modules/yoma && python3 scripts/test_validate_source_refs.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import validate_source_refs as vsr
import preview_source_refs_migration as pre

FAILURES = []


def check(name, cond, detail=""):
    if cond:
        print(f"  PASS  {name}")
    else:
        print(f"  FAIL  {name}{(' - ' + detail) if detail else ''}")
        FAILURES.append(name)


def sugya(sid, daf, lines, steps):
    """Build a synthetic sugya. lines is [(vilnaLine, sefariaRef)];
    steps is [[ref, ...]]."""
    return {
        "id": sid, "_daf": daf,
        "lines": [{"vilnaLine": vl, "sefariaRef": sr} for vl, sr in lines],
        "argumentFlow": [{"id": f"step-{i+1:02d}", "sourceRefs": refs}
                         for i, refs in enumerate(steps)],
    }


def classes(sugyot, daf="10a"):
    counts, findings = vsr.classify_daf(daf, sugyot)
    return counts, findings


# ---------------------------------------------------------------- derivation
print("line-id derivation")

s = sugya("s1", "2a", [(1, "Yoma.2a.1"), (4, "Yoma.2a.2")], [])
ids = [l["id"] for l in vsr.derive_line_ids([s])]
check("pads daf and vilna line", ids == ["yoma-002a-l01", "yoma-002a-l04"], str(ids))

s = sugya("s1", "3a", [(1, "Yoma.3a.1"), (1, "Yoma.3a.2"), (5, "Yoma.3a.3")], [])
ids = [l["id"] for l in vsr.derive_line_ids([s])]
check("suffixes repeated vilna lines",
      ids == ["yoma-003a-l01a", "yoma-003a-l01b", "yoma-003a-l05"], str(ids))

s = sugya("s1", "100b", [(7, "Yoma.100b.1")], [])
check("three-digit daf needs no extra padding",
      vsr.derive_line_ids([s])[0]["id"] == "yoma-100b-l07")

# derivation must match the real generated bundle
ok, msg = vsr.verify_line_id_derivation()
check("derivation reproduces learning_data.js", ok, msg)

# ---------------------------------------------------------------- intervals
print("\nanchor intervals")

t = vsr.build_anchor_table(vsr.derive_line_ids(
    [sugya("s1", "10a", [(1, "r1"), (4, "r2"), (9, "r3")], [])]))
check("interval runs to the next line", [(a["start"], a["end"]) for a in t[:2]] ==
      [(1, 4), (4, 9)], str([(a["start"], a["end"]) for a in t]))
check("last interval is open-ended", t[-1]["end"] == vsr.VILNA_CEILING)

t = vsr.build_anchor_table(vsr.derive_line_ids(
    [sugya("s1", "10a", [(1, "r1"), (1, "r2"), (6, "r3")], [])]))
check("split sub-lines share one interval, not an empty one",
      (t[0]["start"], t[0]["end"]) == (1, 6) and (t[1]["start"], t[1]["end"]) == (1, 6),
      str([(a["start"], a["end"]) for a in t]))

# ---------------------------------------------------------------- string refs
print("\nstring refs")

base = [(1, "Yoma.10a.1"), (4, "Yoma.10a.2"), (9, "Yoma.10a.3")]
c, _ = classes([sugya("s1", "10a", base, [["Yoma.10a.2"]])])
check("resolvable string ref", c["STRING_RESOLVABLE"] == 1, str(dict(c)))

c, _ = classes([sugya("s1", "10a", base, [["Yoma.10a.99"]])])
check("string ref with no matching segment", c["STRING_UNRESOLVABLE"] == 1, str(dict(c)))

c, _ = classes([sugya("s1", "10a", base, [["Yoma.11b.1"]])])
check("string ref naming another daf", c["STRING_CROSS_DAF"] == 1, str(dict(c)))

c, _ = classes([sugya("s1", "10a", base, [["Berakhot.2a.1"]])])
check("malformed string ref", c["STRING_MALFORMED"] == 1, str(dict(c)))

# two lines sharing one sefariaRef would make a string ref ambiguous
c, _ = classes([sugya("s1", "10a", [(1, "Yoma.10a.1"), (4, "Yoma.10a.1")],
                      [["Yoma.10a.1"]])])
check("string ref matching two lines is ambiguous, not resolvable",
      c["STRING_AMBIGUOUS"] == 1, str(dict(c)))

# ---------------------------------------------------------------- object refs
print("\nobject refs")

def oref(line_id, vilna, **kw):
    return {"sourceType": "gemara", "lineId": line_id, "vilnaLine": vilna, **kw}

c, _ = classes([sugya("s1", "10a", base, [[oref("yoma-010a-l04", 4)]])])
check("vilnaLine on its own line id is sound", c["OK"] == 1, str(dict(c)))

c, _ = classes([sugya("s1", "10a", base, [[oref("yoma-010a-l04", 6)]])])
check("vilnaLine inside its line id's interval is sound", c["OK"] == 1, str(dict(c)))

c, f = classes([sugya("s1", "10a", base, [[oref("yoma-10a-l04", 4)]])])
check("unpadded daf in lineId is a repairable dangling ref",
      c["OBJECT_DANGLING_REPAIRABLE"] == 1 and f[0]["wouldBecome"] == "yoma-010a-l04",
      str(dict(c)))

c, f = classes([sugya("s1", "10a", base, [[oref("yoma-010a-l02", 4)]])])
check("sequential-index lineId is repaired via its vilnaLine",
      c["OBJECT_DANGLING_REPAIRABLE"] == 1 and f[0]["wouldBecome"] == "yoma-010a-l04",
      str(dict(c)))

split = [(1, "Yoma.10a.1"), (1, "Yoma.10a.2"), (6, "Yoma.10a.3")]
c, f = classes([sugya("s1", "10a", split, [[oref("yoma-010a-l01", 1)]])])
check("dangling ref over a split line is ambiguous, never guessed",
      c["OBJECT_DANGLING_AMBIGUOUS"] == 1 and
      f[0]["candidates"] == ["yoma-010a-l01a", "yoma-010a-l01b"], str(dict(c)))

c, f = classes([sugya("s1", "10a", base, [[oref("yoma-010a-l01", 9)]])])
check("lineId and vilnaLine naming different real lines is a conflict",
      c["OBJECT_COORDINATE_CONFLICT"] == 1 and
      f[0]["vilnaLineResolvesTo"] == ["yoma-010a-l09"], str(dict(c)))

c, _ = classes([sugya("s1", "10a", base,
                      [[{"sourceType": "gemara", "lineId": "yoma-010a-l04"}]])])
check("object ref without vilnaLine", c["OBJECT_NO_VILNALINE"] == 1, str(dict(c)))

# A segment's own last printed row, shared with the next segment. base is
# lines at 1, 4, 9: with three printed rows l01 ends on row 3 (not shared),
# with four it ends on row 4, the row l04 starts on.
def with_rows(rows, line_id, vl):
    c, _ = vsr.classify_daf("10a", [sugya("s1", "10a", base, [[oref(line_id, vl)]])],
                            printed_rows=rows)
    return c

check("shared last row of the named segment is accepted when its rows reach it",
      with_rows({"yoma-010a-l01": 4}, "yoma-010a-l01", 4)["OK"] == 1)
check("the same row is refused when the segment ends before it",
      with_rows({"yoma-010a-l01": 3}, "yoma-010a-l01", 4)["OBJECT_COORDINATE_CONFLICT"] == 1)
check("the same row is refused when the printed rows are unknown",
      with_rows({}, "yoma-010a-l01", 4)["OBJECT_COORDINATE_CONFLICT"] == 1 and
      classes([sugya("s1", "10a", base, [[oref("yoma-010a-l01", 4)]])])[0]
      ["OBJECT_COORDINATE_CONFLICT"] == 1)
check("a row past the shared row is refused even if the row count claims it",
      with_rows({"yoma-010a-l01": 9}, "yoma-010a-l01", 5)["OBJECT_COORDINATE_CONFLICT"] == 1 and
      with_rows({"yoma-010a-l01": 9}, "yoma-010a-l01", 9)["OBJECT_COORDINATE_CONFLICT"] == 1)
check("a row before the named segment is still refused",
      with_rows({"yoma-010a-l04": 6}, "yoma-010a-l04", 3)["OBJECT_COORDINATE_CONFLICT"] == 1)
check("rows inside the half-open interval are unaffected",
      with_rows({"yoma-010a-l01": 4}, "yoma-010a-l01", 2)["OK"] == 1)

shared_row = [sugya("s1", "10a", base, [[oref("yoma-010a-l01", 4)]])]
_, b_ok, _ = pre.plan_for_daf("10a", shared_row, printed_rows={"yoma-010a-l01": 4})
_, b_no, _ = pre.plan_for_daf("10a", shared_row, printed_rows={"yoma-010a-l01": 3})
check("the migration preview accepts and refuses the shared row exactly as the validator does",
      len(b_ok) == 0 and len(b_no) == 1, f"{len(b_ok)} / {len(b_no)}")

rows_table = vsr.load_printed_rows()
built_ids = __import__("re").findall(r'\{ id: "(yoma-\d{3}[ab]-l\d{2}[a-z]?)"',
                                     (vsr.ROOT / "learning_data.js").read_text(encoding="utf-8"))
check("printed rows are read for every built line id",
      len(built_ids) > 0 and set(built_ids) == set(rows_table) and len(built_ids) == len(rows_table),
      f"{len(built_ids)} ids, {len(rows_table)} with rows")

c, f = classes([sugya("s1", "10a", base, [[oref("yoma-010a-l04", 4, sourceType="talmud")]])])
check("sourceType outside the legal set is flagged even with sound geometry",
      c["OBJECT_SOURCETYPE_INVALID"] == 1 and f[0]["legalValues"] == ["gemara", "mishnah", "unknown"],
      str(dict(c)))

c, _ = classes([sugya("s1", "10a", base, [[oref("yoma-010a-l04", 4, sourceType="mishnah")]])])
check("legal sourceType 'mishnah' passes", c["OK"] == 1, str(dict(c)))

c, _ = classes([sugya("s1", "10a", base, [[oref("yoma-010a-l04", 4, sourceType="unknown")]])])
check("the contract's explicit 'unknown' sourceType is legal",
      c["OK"] == 1, str(dict(c)))

c, _ = classes([sugya("s1", "10a", base, [[42]])])
check("ref that is neither string nor object", c["REF_NOT_STRING_OR_OBJECT"] == 1,
      str(dict(c)))

c, _ = classes([sugya("s1", "10a", base, [[]])])
check("empty sourceRefs contributes nothing", sum(c.values()) == 0, str(dict(c)))

# ---------------------------------------------------------------- multi-ref steps
print("\nmulti-ref steps")

# A compound step whose text states two distinct clauses may carry two
# ordered sourceRefs, one per clause, rather than being forced onto a
# single segment or split into two steps - the exact shape used to repair
# yoma-044b-l01 (see docs/reports/sourcerefs-final-two-resolution.md).
# split's two sub-lines share vilna line 1, mirroring yoma-044b-l01a/l01b.
c, f = classes([sugya("s1", "10a", split,
                      [[oref("yoma-010a-l01a", 1), oref("yoma-010a-l01b", 1)]])])
check("a compound step's two ordered refs both resolve, same daf, no defect",
      c["OK"] == 2 and not f, str(dict(c)))

c, f = classes([sugya("s1", "10a", base,
                      [[oref("yoma-010a-l04", 4), oref("yoma-010a-l09", 9)]])])
check("two refs to different, non-split segments on one step also both resolve",
      c["OK"] == 2 and not f, str(dict(c)))

# ---------------------------------------------------------------- crossDaf refs
print("\ncrossDaf object refs")


def cref(target_daf, target_line_id, target_vilna=None, **kw):
    ref = {"refType": "crossDaf", "targetDaf": target_daf, "targetLineId": target_line_id}
    if target_vilna is not None:
        ref["targetVilnaLine"] = target_vilna
    ref.update(kw)
    return ref


def classes_multi(sugyot_by_daf, classify_daf_key):
    """sugyot_by_daf: {daf: [sugya, ...]}. Builds a global anchor table
    across all supplied daf, then classifies classify_daf_key's own daf
    against it - the shape a real cross-daf validation run needs."""
    global_anchors = {
        d: vsr.build_anchor_table(vsr.derive_line_ids(s))
        for d, s in sugyot_by_daf.items()
    }
    return vsr.classify_daf(classify_daf_key, sugyot_by_daf[classify_daf_key], global_anchors)


adjacent_target = {"11a": [sugya("t1", "11a", [(1, "Yoma.11a.1"), (5, "Yoma.11a.2")], [])]}
far_target = {"50b": [sugya("t1", "50b", [(1, "Yoma.50b.1"), (5, "Yoma.50b.2")], [])]}

c, _ = classes_multi(
    {**adjacent_target,
     "10a": [sugya("s1", "10a", base, [[cref("11a", "yoma-011a-l05", 5)]])]},
    "10a")
check("valid adjacent-daf reference resolves as sound crossDaf",
      c["OK_CROSSDAF"] == 1, str(dict(c)))

c, _ = classes_multi(
    {**far_target,
     "10a": [sugya("s1", "10a", base, [[cref("50b", "yoma-050b-l05", 5)]])]},
    "10a")
check("valid non-adjacent cross-daf reference is equally sound",
      c["OK_CROSSDAF"] == 1, str(dict(c)))

c, _ = classes_multi(
    {**adjacent_target,
     "10a": [sugya("s1", "10a", base, [[cref("11a", "yoma-011a-l99")]])]},
    "10a")
check("missing target line id is CROSSDAF_TARGET_NOT_FOUND",
      c["CROSSDAF_TARGET_NOT_FOUND"] == 1, str(dict(c)))

c, _ = classes_multi(
    {**adjacent_target,
     "10a": [sugya("s1", "10a", base, [[cref("12b", "yoma-011a-l05", 5)]])]},
    "10a")
check("targetDaf disagreeing with the target id's own embedded daf is a mismatch",
      c["CROSSDAF_TARGET_DAF_MISMATCH"] == 1, str(dict(c)))

c, _ = classes_multi(
    {"10a": [sugya("s1", "10a", base, [[cref("10a", "yoma-010a-l04", 4)]])]},
    "10a")
check("a same-daf target mislabeled crossDaf is caught, not silently accepted",
      c["CROSSDAF_SAME_DAF_MISLABELED"] == 1, str(dict(c)))

c, f = classes_multi(
    {**adjacent_target,
     "10a": [sugya("s1", "10a", base, [[cref("11a", "yoma-011a-l01", 10)]])]},
    "10a")
check("targetVilnaLine outside the target line id's real interval is a mismatch",
      c["CROSSDAF_VILNA_MISMATCH"] == 1 and f[0]["targetVilnaLineResolvesTo"] == ["yoma-011a-l05"],
      str(dict(c)))

c, _ = classes_multi(
    {**adjacent_target,
     "10a": [sugya("s1", "10a", base, [[cref("11a", "yoma-011a-l05", 5, sourceType="talmud")]])]},
    "10a")
check("an unsupported sourceType on a crossDaf ref is rejected, same rule as same-daf",
      c["OBJECT_SOURCETYPE_INVALID"] == 1, str(dict(c)))

c, _ = classes_multi(
    {**adjacent_target,
     "10a": [sugya("s1", "10a", base, [[cref("11a", "yoma-011a-l05", 5)]])]},
    "10a")
check("a crossDaf ref may omit sourceType entirely, unlike same-daf refs",
      c["OK_CROSSDAF"] == 1, str(dict(c)))

c, _ = classes([sugya("s1", "10a", base,
                      [[{"refType": "sameDaf", "lineId": "yoma-010a-l04", "vilnaLine": 4}]])])
check("an unrecognised refType value is a distinct defect, not silently same-daf",
      c["OBJECT_REFTYPE_INVALID"] == 1, str(dict(c)))

c, _ = classes_multi(
    {**adjacent_target,
     "10a": [sugya("s1", "10a", base, [[{"refType": "crossDaf", "targetDaf": "11a"}]])]},
    "10a")
check("a crossDaf ref missing targetLineId is malformed",
      c["CROSSDAF_MALFORMED"] == 1, str(dict(c)))

# ---------------------------------------------------------------- preview
print("\nmigration preview")

p, b, st = pre.plan_for_daf("10a", [sugya("s1", "10a", base, [[oref("yoma-10a-l04", 4)]])])
check("repairable ref yields exactly one proposal", len(p) == 1 and not b, f"{len(p)},{len(b)}")
check("proposal only changes lineId",
      p[0]["after"]["lineId"] == "yoma-010a-l04" and
      p[0]["after"]["vilnaLine"] == p[0]["before"]["vilnaLine"] and
      p[0]["after"]["sourceType"] == p[0]["before"]["sourceType"], str(p[0]["after"]))
check("proposal carries evidence", bool(p[0]["evidence"]))

p, b, st = pre.plan_for_daf("10a", [sugya("s1", "10a", base, [["Yoma.10a.2"]])])
check("string ref is blocked, never converted by inventing sourceType",
      not p and len(b) == 1 and b[0]["undeterminable"] == ["sourceType"], str(b))
check("blocked string ref still reports what IS derivable",
      b[0]["derivable"]["lineId"] == "yoma-010a-l04", str(b))

p, b, st = pre.plan_for_daf("10a", [sugya("s1", "10a", split, [[oref("yoma-010a-l01", 1)]])])
check("ambiguous split ref is blocked with its candidates",
      not p and len(b) == 1 and len(b[0]["candidates"]) == 2, str(b))

p, b, st = pre.plan_for_daf(
    "10a", [sugya("s1", "10a", base, [[cref("11a", "yoma-011a-l05", 5)]])])
check("crossDaf ref is neither proposed nor blocked by the mechanical preview",
      not p and not b and st["crossdaf_not_previewed"] == 1, str(dict(st)))

p, b, st = pre.plan_for_daf("10a", [sugya("s1", "10a", base, [[oref("yoma-010a-l01", 9)]])])
check("coordinate conflict is blocked, not silently resolved",
      not p and len(b) == 1 and "disagree" in b[0]["reason"], str(b))

p, b, st = pre.plan_for_daf("10a", [sugya("s1", "10a", base, [[oref("yoma-010a-l04", 4)]])])
check("already-canonical ref produces neither proposal nor block",
      not p and not b and st["already_canonical"] == 1, str(dict(st)))

# losslessness must actually fail when an invariant is broken
good = [{"kind": "dangling-lineid-repair", "evidence": "x",
         "before": {"sourceType": "gemara", "lineId": "a", "vilnaLine": 4},
         "after": {"sourceType": "gemara", "lineId": "b", "vilnaLine": 4}}]
check("losslessness passes a clean proposal set",
      all(ok for _, ok, _ in pre.losslessness_report(good)))

bad = [{"kind": "dangling-lineid-repair", "evidence": "x",
        "before": {"sourceType": "gemara", "lineId": "a", "vilnaLine": 4},
        "after": {"sourceType": "gemara", "lineId": "b", "vilnaLine": 9}}]
check("losslessness catches a moved vilnaLine",
      not all(ok for _, ok, _ in pre.losslessness_report(bad)))

bad = [{"kind": "dangling-lineid-repair", "evidence": "x",
        "before": {"sourceType": "gemara", "lineId": "a", "vilnaLine": 4, "note": "n"},
        "after": {"sourceType": "gemara", "lineId": "b", "vilnaLine": 4}}]
check("losslessness catches a dropped note",
      not all(ok for _, ok, _ in pre.losslessness_report(bad)))

# ---------------------------------------------------------------- corpus
print("\ncorpus-level invariants")

paths = sorted(vsr.LEARN_DIR.glob("*.learning.json"))
counts, findings = vsr.run(paths)
total = sum(counts.values())
check("every daf is classified", len(paths) == 173, str(len(paths)))
check("no ref escapes classification",
      total == counts["OK"] + sum(counts[c] for c in vsr.DEFECT_CLASSES) +
      counts["STRING_RESOLVABLE"] + counts["OK_CROSSDAF"], str(dict(counts)))
check("no unresolvable or malformed string refs remain",
      counts["STRING_MALFORMED"] == 0 and counts["STRING_UNRESOLVABLE"] == 0 and
      counts["STRING_AMBIGUOUS"] == 0 and counts["STRING_CROSS_DAF"] == 0,
      str(dict(counts)))
check("no dangling ref lacks a containing anchor",
      counts["OBJECT_DANGLING_NO_ANCHOR"] == 0 and
      counts["OBJECT_DANGLING_NO_VILNA"] == 0, str(dict(counts)))
check("every finding names a real daf, sugya and step",
      all(f["daf"] and f["sugyaId"] and f["stepId"] for f in findings))

props, blocked = [], []
for path in paths:
    daf, sugyot = vsr.load_daf(path)
    p, b, _ = pre.plan_for_daf(daf, sugyot)
    props.extend(p)
    blocked.extend(b)
check("preview proposes exactly the mechanically repairable refs",
      len(props) == counts["OBJECT_DANGLING_REPAIRABLE"], f"{len(props)} vs {counts['OBJECT_DANGLING_REPAIRABLE']}")
check("preview blocks every judgment-class ref plus every string ref",
      len(blocked) == counts["OBJECT_DANGLING_AMBIGUOUS"] +
      counts["OBJECT_COORDINATE_CONFLICT"] + counts["STRING_RESOLVABLE"], str(len(blocked)))
check("corpus proposal set is lossless",
      all(ok for _, ok, _ in pre.losslessness_report(props)),
      str([(c, n) for c, ok, n in pre.losslessness_report(props) if not ok]))

# ------------------------------------------------- final two sourceRefs
print("\nfinal two sourceRefs blockers (44b, 63a) resolved in the live corpus")

check("corpus has zero sourceRefs defects of any class",
      sum(counts[c] for c in vsr.DEFECT_CLASSES) == 0, str(dict(counts)))
print(f"  (informational) corpus sourceRefs counts: {dict(counts)}, total={total}")

daf_44b, sugyot_44b = vsr.load_daf(vsr.LEARN_DIR / "44b.learning.json")
step_44b = next(
    step for sugya in sugyot_44b if sugya["id"] == "yoma-044b-s01"
    for step in sugya["argumentFlow"] if step["id"] == "yoma-044b-l01")
# A measured page may cite more printed lines of the same two segments, so the
# segments and their order are pinned, not the number of lines.
check("44b compound step carries its two segments, in authored order",
      list(dict.fromkeys(r["lineId"] for r in step_44b["sourceRefs"])) ==
      ["yoma-044b-l01a", "yoma-044b-l01b"], str(step_44b["sourceRefs"]))
_, findings_44b = vsr.classify_daf(daf_44b, sugyot_44b)
check("both 44b refs resolve on the same daf with no defect finding",
      not [f for f in findings_44b if f["stepId"] == "yoma-044b-l01"],
      str(findings_44b))

daf_63a, sugyot_63a = vsr.load_daf(vsr.LEARN_DIR / "63a.learning.json")
# The old defect: a step spoken by Rav Dimi cited a line he does not speak in.
# The step may be rewritten when the page is measured, so the rule is checked on
# every step that names him, not on the wording of one step.
dimi_63a = [step for sugya in sugyot_63a for step in sugya["argumentFlow"]
            if "Rav Dimi" in (step.get("speaker") or "")]
cited_63a = [r["lineId"] for step in dimi_63a for r in step["sourceRefs"]]
check("63a: Rav Dimi's steps cite his transmission (yoma-063a-l10) and no line before it",
      "yoma-063a-l10" in cited_63a and min(cited_63a) == "yoma-063a-l10",
      str([(step["id"], step["sourceRefs"]) for step in dimi_63a]))
findings_63a = [f for f in findings if f["daf"] == daf_63a]
check("the 63a refs resolve on the same daf with no defect finding",
      not findings_63a,
      str(findings_63a))

print()
if FAILURES:
    print(f"FAILED: {len(FAILURES)} check(s): {', '.join(FAILURES)}")
    sys.exit(1)
print("All sourceRefs validator and preview checks passed.")
