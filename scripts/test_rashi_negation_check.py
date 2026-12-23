#!/usr/bin/env python3
"""The negation check and its planted error catch the Yoma 51b class."""
import sys

import measured_cert as mc
import rashi_negation_check as rn

failures = 0


def check(ok, name, detail=""):
    global failures
    failures += not ok
    print(f"  {'ok  ' if ok else 'FAIL'} {name}{'' if ok else f': {detail}'}")


RASHI = [
    {"he": "רבי יוסי היא. דאמר במתני' לא היתה שם", "en": "'It is Rabbi Yosei' - who says there was"},
    {"he": "אלא פרוכת אחת: בין שלחן", "en": "only one curtain there. 'Between the table'"},
    {"he": "למזבח:", "en": "and the altar."},
]
cs = rn.comments(RASHI)
check([c[:2] for c in cs] == [(1, 2), (2, 3)], "a line where one comment closes and the next opens belongs to both", cs)
check([c[:2] for c in rn.comments([{"he": "א ב:"}, {"he": "ג"}, {"he": "ד:"}])] == [(1, 1), (2, 3)], "a line that closes a comment is not repeated")
check(cs[0][3].startswith("'It is Rabbi Yosei' - who says there was / only one"), "the joined English is what the reader sees")
neg = rn.negatives(RASHI)
check(len(neg) == 2, "every comment that shares the line with the negative is asked for", neg)
check(rn.negatives(RASHI[2:]) == {}, "a comment without a negative is not")
check(all(rn.NEGATIVE.search(w) for w in ("ולא", "דאין לו", "שאינו", "אלא", "דלית ליה")), "prefixed negatives count")
check(not any(rn.NEGATIVE.search(w) for w in ("הלאה", "מלאכה", "אלף", "אינש")), "words that only contain the letters do not")

dgs = sorted(neg)
two = {"module": "m", "daf": "2a", "checks": [{"agentId": "a", "model": "opus", "comments": dgs},
                                              {"agentId": "b", "model": "sonnet", "comments": dgs}]}
content, rec = {"2a": {"rashiLines": RASHI}}, {"2a": {}}
check(rn.problems("m", content, rec, {"2a": two}) == [], "read by two models passes")
check(len(rn.problems("m", content, rec, {"2a": None})) == 2, "never read fails")
same = {**two, "checks": [dict(c, model="opus") for c in two["checks"]]}
check(len(rn.problems("m", content, rec, {"2a": same})) == 2, "two readers on one model fail")
anon = {**two, "checks": [dict(two["checks"][0], agentId=""), two["checks"][1]]}
check(len(rn.problems("m", content, rec, {"2a": anon})) == 2, "a reading without an agent id does not count")
for k, v in (("en", "'It is Rabbi Yosei' - who says there was not"), ("he", RASHI[0]["he"] + " שם")):
    edited = [dict(RASHI[0], **{k: v}), *RASHI[1:]]
    check(len(rn.problems("m", {"2a": {"rashiLines": edited}}, rec, {"2a": two})) == 1, f"a changed {k} makes the comment unread")
other = [*RASHI[:2], dict(RASHI[2], he="למזבח:"), {"he": "הדרן:", "en": "we return."}]
check(rn.problems("m", {"2a": {"rashiLines": other}}, rec, {"2a": two}) == [], "a change elsewhere on the page does not")
check(rn.problems("m", content, {"2a": {"withdrawn": {"date": "x"}}}, {}) == [], "a withdrawn page is not asked for")
check(rn.problems("m", content, {}, {}) == [], "a page without a record is not asked for")
check(rn.problems("m", content, rec, {"2a": dict(two, daf="3a")}) != [], "a file of another page is refused")

late = {("2a", dgs[0])}
one = {**two, "checks": [dict(c, comments=dgs[1:]) for c in two["checks"]]}
check(rn.problems("m", content, rec, {"2a": one}, late) == [], "a comment on the backlog is waited for")
check(len(rn.problems("m", content, rec, {"2a": two}, late)) == 1, "a backlog entry that has been read must go")
check(len(rn.problems("m", {"2a": {"rashiLines": other[3:]}}, rec, {}, late)) == 1, "a backlog entry whose comment changed must go")
check(rn.problems("m", {}, {}, {}, late) == [], "a page not in the reader yet keeps its entries")
check(rn.load_backlog('{"m": {"2a": ["x"]}}', "m") == {("2a", "x")} and rn.load_backlog(None, "m") == set(), "the backlog is read per tractate")
check(rn.backlog_growth("m", {("2a", "x")}, None) == [], "no base, no growth check")

# The planted error (seed scheme 2).
filler = "the priest would walk along the northern side of the Sanctuary"
rashi = [{"n": i, "he": "", "en": filler} for i in range(1, 9)]
rashi[2]["en"] = "and in the First Temple there was only one curtain before the Ark"
rashi[4]["en"] = "the bull that is not brought from his own property at all"
rashi[6]["en"] = "is it not so, that he was not allowed to enter from there?"
packet = {"module": "yoma", "daf": "2a", "writeup": {"sugyot": []}, "rashi": rashi}
plants = {}
for r in range(1, 40):
    _, key = mc.seed_packet(packet, r)
    for s in key["seeds"]:
        if s["kind"] == "rashi-negation":
            plants[s["paths"][0]] = s["edits"][0]["after"]
check(plants == {"rashi[3].en": "and in the First Temple there was not only one curtain before the Ark",
                 "rashi[5].en": "the bull that is brought from his own property at all"},
      "a lost not and a not before only are planted, never beside a question", plants)
_, key = mc.seed_packet(packet, 3)
_, old = mc.seed_packet(packet, 3, scheme=1)
check(key["seedScheme"] == 2 and "seedScheme" not in old and all(s["kind"] != "rashi-negation" for s in old["seeds"]),
      "keys made before scheme 2 keep the errors they had")

print("rashi negation check tests: " + ("FAILED" if failures else "OK"))
sys.exit(1 if failures else 0)
