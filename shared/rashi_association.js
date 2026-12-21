/* ============================================
   Rashi linked-association helper
   ============================================
   Pure function shared between app.jsx (browser, plain global-scope script)
   and tests/unit/rashi-association.test.mjs (Node, via the CommonJS export
   guard below). This is the single source of truth: neither consumer may
   re-implement or copy it, so the two can never drift.

   groupRashiByLinkedId groups rashiLines entries by the Gemara/Mishnah line
   ids they declare in linkedGemaraLineIds. This is the authoritative and
   ONLY association mechanism - it does NOT fall back to vilnaLine
   coincidence. An entry with an empty linkedGemaraLineIds array is an
   authorized daf-boundary truncation (see
   modules/yoma/scripts/allowlists/rashi_boundary_authorizations.json) and
   is intentionally never attached to any line, so it never renders beneath
   an unrelated line.

   The legacy vilnaLine-coincidence renderer and the ?rashiAssoc selector
   were removed at VERSION 15.346. There is no renderer selection and no
   rollback path: every URL, with or without a rashiAssoc parameter of any
   value, renders from linkedGemaraLineIds.
*/
function groupRashiByLinkedId(rashiLines) {
  const map = new Map();
  (rashiLines || []).forEach(r => {
    (r.linkedGemaraLineIds || []).forEach(lineId => {
      if (!map.has(lineId)) map.set(lineId, []);
      map.get(lineId).push(r);
    });
  });
  return map;
}

/* ============================================
   Full Rashi passages for one Gemara line
   ============================================
   Each rashiLines entry is one PRINTED Rashi line, so the entries linked to
   a Gemara line often start or stop in the middle of a comment. The reader
   asked to see the whole comment with the linked part marked (owner
   request, 2026-12-21). buildRashiPassages(rashiLines, lineId) returns the
   linked entries exactly as they are, plus the neighbouring printed lines
   needed to finish each comment they touch, so every passage starts at the
   opening of a comment and ends at its close.

   A Rashi comment ends with a word ending in ':' (the same cut
   scripts/validate_rashi_lemma.py uses). Context lines are trimmed in the
   Hebrew to the comment being completed. The helper English has no
   reliable comment marks, so it is trimmed only when its count of opening
   quotes matches the Hebrew cuts on that line; otherwise the whole line's
   English is shown as context.

   Nothing here changes which entries are linked: linked entries are
   returned whole and marked linked:true, context lines are linked:false.
   An authorized empty-link boundary entry is never used as context.
*/
function _rashiWords(he) {
  return String(he || "").split(/\s+/).filter(Boolean);
}
function _rashiEndsComment(he) {
  const w = _rashiWords(he);
  return w.length > 0 && w[w.length - 1].endsWith(":");
}
/* Indexes of words that end a comment before the line's last word. */
function _rashiInnerCuts(he) {
  const w = _rashiWords(he);
  const cuts = [];
  for (let i = 0; i < w.length - 1; i++) if (w[i].endsWith(":")) cuts.push(i);
  return cuts;
}
/* Where each English lemma quote opens, after the start of the line. */
function _rashiEnOpeners(en) {
  const out = [];
  const re = /(^|\s)['"\u2018\u201C](?=[^\s'"])/g;
  let m;
  while ((m = re.exec(en)) !== null) {
    const at = m.index + m[1].length;
    if (at > 0) out.push(at);
  }
  return out;
}
/* mode "tail": keep the comment that starts on this line and runs on.
   mode "head": keep the comment that ends on this line. */
function _rashiTrimContext(entry, mode) {
  const words = _rashiWords(entry.he);
  const cuts = _rashiInnerCuts(entry.he);
  const en = String(entry.en || "").trim();
  let he = words.join(" ");
  let enOut = en;
  if (mode === "tail" && cuts.length) {
    he = words.slice(cuts[cuts.length - 1] + 1).join(" ");
  } else if (mode === "head") {
    const end = words.findIndex(w => w.endsWith(":"));
    if (end >= 0) he = words.slice(0, end + 1).join(" ");
  }
  if (cuts.length && en) {
    const op = _rashiEnOpeners(en);
    if (op.length === cuts.length) {
      if (mode === "tail") enOut = en.slice(op[op.length - 1]).trim();
      else if (mode === "head") enOut = en.slice(0, op[0]).trim();
    }
  }
  return { he, en: enOut || null };
}
const RASHI_CONTEXT_MAX_LINES = 3;
function buildRashiPassages(rashiLines, lineId, maxContext) {
  const cap = Number.isInteger(maxContext) ? maxContext : RASHI_CONTEXT_MAX_LINES;
  const all = rashiLines || [];
  const linkedTo = i => (all[i].linkedGemaraLineIds || []).includes(lineId);
  const usable = i => i >= 0 && i < all.length && (all[i].linkedGemaraLineIds || []).length > 0;
  const role = new Map(); // index -> "linked" | "tail" | "head" | "whole"
  const cutBefore = new Set(); // a long comment goes on above this line
  const cutAfter = new Set();  // a long comment goes on below this line
  const mark = (i, r) => {
    const cur = role.get(i);
    if (cur === "linked") return;
    if (r === "linked" || !cur) role.set(i, r);
    else if (cur !== r) role.set(i, "whole");
  };
  for (let i = 0; i < all.length; i++) {
    if (!linkedTo(i) || !usable(i)) continue;
    mark(i, "linked");
    // Back to where the comment this line opens inside begins.
    let s = i;
    while (usable(s - 1) && !_rashiEndsComment(all[s - 1].he)) {
      if (i - s >= cap) { cutBefore.add(s); break; }
      s -= 1;
      if (_rashiInnerCuts(all[s].he).length) { mark(s, "tail"); break; }
      mark(s, "whole");
    }
    // On to where the comment this line stops inside ends.
    let e = i;
    while (!_rashiEndsComment(all[e].he) && usable(e + 1)) {
      if (e - i >= cap) { cutAfter.add(e); break; }
      e += 1;
      const w = _rashiWords(all[e].he);
      if (w.some(x => x.endsWith(":"))) { mark(e, "head"); break; }
      mark(e, "whole");
    }
  }
  const idx = [...role.keys()].sort((a, b) => a - b);
  const passages = [];
  let cur = null;
  for (const i of idx) {
    if (!cur || i !== cur.last + 1) { cur = { first: i, last: i, lines: [] }; passages.push(cur); }
    cur.last = i;
    const r = role.get(i);
    const entry = all[i];
    if (r === "linked") {
      cur.lines.push({ entry, linked: true, he: entry.he, en: entry.en || null });
    } else if (r === "whole") {
      cur.lines.push({ entry, linked: false, he: _rashiWords(entry.he).join(" "), en: String(entry.en || "").trim() || null });
    } else {
      const t = _rashiTrimContext(entry, r);
      cur.lines.push({ entry, linked: false, he: t.he, en: t.en });
    }
  }
  return passages.map(p => ({
    lines: p.lines.filter(l => l.linked || l.he),
    continuesBefore: cutBefore.has(p.first) && !role.has(p.first - 1),
    continuesAfter: cutAfter.has(p.last) && !role.has(p.last + 1),
  }));
}

/* CommonJS export for Node tooling; harmless as a plain browser script. */
if (typeof module !== "undefined" && module.exports) {
  module.exports = { groupRashiByLinkedId, buildRashiPassages, RASHI_CONTEXT_MAX_LINES };
}
