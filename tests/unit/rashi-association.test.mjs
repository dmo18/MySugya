#!/usr/bin/env node
/**
 * rashi-association.test.mjs - Unit tests for groupRashiByLinkedId
 *
 * Imports the exact production function from shared/rashi_association.js
 * (the same file app.jsx loads in the browser). This file never
 * re-implements or copies the function, so production and test cannot drift.
 */

import { test, describe, it } from "node:test";
import assert from "node:assert";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { groupRashiByLinkedId } = require("../../shared/rashi_association.js");

describe("groupRashiByLinkedId", () => {
  it("should handle empty input", () => {
    const map = groupRashiByLinkedId(null);
    assert.equal(map.size, 0);
  });

  it("should handle undefined input", () => {
    const map = groupRashiByLinkedId(undefined);
    assert.equal(map.size, 0);
  });

  it("should group single-link entries", () => {
    const rashiLines = [
      { id: "r1", linkedGemaraLineIds: ["l1"] }
    ];
    const map = groupRashiByLinkedId(rashiLines);
    assert.equal(map.size, 1);
    assert.equal(map.get("l1").length, 1);
    assert.equal(map.get("l1")[0].id, "r1");
  });

  it("should group multi-link entries under all targets", () => {
    const rashiLines = [
      { id: "r1", linkedGemaraLineIds: ["l1", "l2"] }
    ];
    const map = groupRashiByLinkedId(rashiLines);
    assert.equal(map.size, 2);
    assert.equal(map.get("l1").length, 1);
    assert.equal(map.get("l2").length, 1);
    assert.equal(map.get("l1")[0].id, "r1");
    assert.equal(map.get("l2")[0].id, "r1");
  });

  it("should handle many-to-one mapping (same target)", () => {
    const rashiLines = [
      { id: "r1", linkedGemaraLineIds: ["l1"] },
      { id: "r2", linkedGemaraLineIds: ["l1"] }
    ];
    const map = groupRashiByLinkedId(rashiLines);
    assert.equal(map.size, 1);
    assert.equal(map.get("l1").length, 2);
  });

  it("should not attach entries with empty linkedGemaraLineIds", () => {
    const rashiLines = [
      { id: "r1", linkedGemaraLineIds: [] }
    ];
    const map = groupRashiByLinkedId(rashiLines);
    assert.equal(map.size, 0);
  });

  it("should not use vilnaLine coincidence as fallback", () => {
    const rashiLines = [
      { id: "r1", vilnaLine: 5, linkedGemaraLineIds: [] }
    ];
    const map = groupRashiByLinkedId(rashiLines);
    // Entry should not be attached anywhere, even though vilnaLine looks
    // like it could coincidentally match a Gemara line number.
    assert.equal(map.size, 0);
  });

  it("should distinguish suffixed line IDs", () => {
    const rashiLines = [
      { id: "r1", linkedGemaraLineIds: ["l1a"] },
      { id: "r2", linkedGemaraLineIds: ["l1b"] }
    ];
    const map = groupRashiByLinkedId(rashiLines);
    assert.equal(map.size, 2);
    assert.equal(map.get("l1a").length, 1);
    assert.equal(map.get("l1b").length, 1);
    // A bare "l1" must never be treated as equivalent to "l1a"/"l1b".
    assert.equal(map.has("l1"), false);
  });

  it("should treat Mishnah and Gemara target ids identically (no special-casing)", () => {
    const rashiLines = [
      { id: "r1", linkedGemaraLineIds: ["yoma-002a-l01"] },
      { id: "r2", linkedGemaraLineIds: ["yoma-002a-l02"] }
    ];
    const map = groupRashiByLinkedId(rashiLines);
    assert.equal(map.size, 2);
    assert.equal(map.get("yoma-002a-l01").length, 1);
    assert.equal(map.get("yoma-002a-l02").length, 1);
  });

  it("should never attach an entry under a target it did not declare", () => {
    const rashiA = { id: "rA", he: "he-A", en: "en-A", linkedGemaraLineIds: ["l1"] };
    const rashiB = { id: "rB", he: "he-B", en: "en-B", linkedGemaraLineIds: ["l2"] };
    const map = groupRashiByLinkedId([rashiA, rashiB]);
    // l1 must contain only rA; an unrelated extra target (rB under l1) would
    // mean two entries with disjoint declared targets bled into each other.
    assert.equal(map.get("l1").length, 1);
    assert.equal(map.get("l1")[0].id, "rA");
    assert.equal(map.get("l2").length, 1);
    assert.equal(map.get("l2")[0].id, "rB");
  });

  it("should never pair one entry's Hebrew with another entry's English", () => {
    const rashiA = { id: "rA", he: "he-A", en: "en-A", linkedGemaraLineIds: ["l1"] };
    const rashiB = { id: "rB", he: "he-B", en: "en-B", linkedGemaraLineIds: ["l1"] };
    const map = groupRashiByLinkedId([rashiA, rashiB]);
    const atL1 = map.get("l1");
    assert.equal(atL1.length, 2);
    // Each grouped object must retain its own original he/en pairing - the
    // grouping step must never construct a new object that recombines
    // fields from two different source entries.
    const byId = Object.fromEntries(atL1.map(r => [r.id, r]));
    assert.equal(byId.rA.he, "he-A");
    assert.equal(byId.rA.en, "en-A");
    assert.equal(byId.rB.he, "he-B");
    assert.equal(byId.rB.en, "en-B");
  });

  it("should handle null/undefined entry fields safely", () => {
    const rashiLines = [
      { id: "r1", linkedGemaraLineIds: undefined },
      { id: "r2", linkedGemaraLineIds: null },
      { id: "r3", linkedGemaraLineIds: ["l1"] }
    ];
    const map = groupRashiByLinkedId(rashiLines);
    assert.equal(map.size, 1);
    assert.equal(map.get("l1").length, 1);
    assert.equal(map.get("l1")[0].id, "r3");
  });
});

describe("buildRashiPassages", () => {
  const { buildRashiPassages } = require("../../shared/rashi_association.js");
  const L = (id, he, en, links) => ({ id, he, en, linkedGemaraLineIds: links });
  // Printed lines: comment A (r1-r3) ends mid r3, comment B runs r3-r4,
  // comment C opens at the end of r4 and finishes on r5.
  const rashi = [
    L("r1", "לרבנן. דפליגי עליה", "'The Rabbis' - who dispute", ["g1"]),
    L("r2", "ואמרי שש", "and say six", ["g1"]),
    L("r3", "חמש שקיל: לר' יהודה. בלא", "takes five. 'Rabbi Yehuda' - without", ["g1", "g2"]),
    L("r4", "מחלוקת: כולה רבי", "dispute. 'It is all Rabbi's", ["g2", "g3"]),
    L("r5", "היא. פלגא: ואימא", "view' - half. 'And say", ["g3"]),
    L("r6", "סוף", "end", []),
  ];

  it("returns the linked entries whole and finishes the comments they touch", () => {
    const ps = buildRashiPassages(rashi, "g2");
    assert.equal(ps.length, 1);
    const lines = ps[0].lines;
    assert.deepEqual(lines.map(l => [l.entry.id, l.linked]), [
      ["r1", false], ["r2", false], ["r3", true], ["r4", true], ["r5", false],
    ]);
    assert.equal(lines[2].he, rashi[2].he);
    assert.equal(lines[3].en, rashi[3].en);
    // Context before keeps the whole comment; context after stops at its close.
    assert.equal(lines[0].he, "לרבנן. דפליגי עליה");
    assert.equal(lines[4].he, "היא. פלגא:");
    assert.equal(lines[4].en, "view' - half.");
  });

  it("trims the first context line to the comment that runs on", () => {
    const ps = buildRashiPassages(rashi, "g3");
    const first = ps[0].lines[0];
    assert.equal(first.entry.id, "r3");
    assert.equal(first.linked, false);
    assert.equal(first.he, "לר' יהודה. בלא");
    assert.equal(first.en, "'Rabbi Yehuda' - without");
  });

  it("never uses a boundary (empty-link) entry as context", () => {
    const ps = buildRashiPassages(rashi, "g3");
    const ids = ps.flatMap(p => p.lines.map(l => l.entry.id));
    assert.ok(!ids.includes("r6"));
  });

  it("caps context and reports that the comment goes on", () => {
    const long = [L("a", "פתח. א", "", ["g1"])];
    for (let i = 0; i < 6; i++) long.push(L("c" + i, "ב", "", ["g2"]));
    const ps = buildRashiPassages(long, "g1", 2);
    assert.equal(ps[0].lines.length, 3);
    assert.equal(ps[0].continuesAfter, true);
  });

  it("returns nothing for a line with no linked Rashi", () => {
    assert.deepEqual(buildRashiPassages(rashi, "nope"), []);
  });
});
