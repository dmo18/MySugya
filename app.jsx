/* ============================================
   My Sugya — React Components
   ============================================ */

const { useState, useEffect, useMemo, useRef, useCallback } = React;

/* global __MYSUGYA_PLATFORM_VERSION__ */
const PLATFORM_VERSION = typeof __MYSUGYA_PLATFORM_VERSION__ !== "undefined"
  ? __MYSUGYA_PLATFORM_VERSION__
  : (typeof DATA_VERSION !== "undefined" ? DATA_VERSION : "");

// groupRashiByLinkedId: shared/rashi_association.js
// (loaded before this script; see index.html and scripts/build-entry.jsx)

// ----- localStorage helpers -----------------------------------------------
const LS = {
  get(key, fallback) {
    try { const v = localStorage.getItem(key); return v == null ? fallback : JSON.parse(v); }
    catch { return fallback; }
  },
  set(key, val) {
    try { localStorage.setItem(key, JSON.stringify(val)); } catch {}
  },
};

// ----- utilities -----------------------------------------------------------
function tractatePerek(dafId) {
  const entry = DAF_INDEX.find(d => d.id === dafId);
  return entry ? PERAKIM.find(p => p.n === entry.perek) : PERAKIM[0];
}
// ---- One daf at a time ------------------------------------------------------
// The built site holds each tractate twice: as one complete learning_data.js,
// and as index.json plus daf/<daf>.json (scripts/split_module_data.mjs). The
// reader uses the parts when the manifest entry says they exist. ?data=full
// loads the complete file instead (whole-tractate tests, and a fallback).
// DAF_PARTS is the loaded index, or null when the complete file was loaded.
let DAF_PARTS = null;

function modulePartUrl(mod, daf, v, whole = "index") {
  if (!mod || !/^[a-z0-9_-]+$/.test(mod.id || "")) throw new Error("unsafe module id");
  if (daf != null && !/^\d+[ab]$/.test(daf)) throw new Error("unsafe daf id");
  return "modules/" + mod.id + (daf == null ? "/" + whole + ".json" : "/daf/" + daf + ".json") + "?v=" + encodeURIComponent(v);
}

async function fetchPart(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(url + ": " + res.status);
  return res.json();
}

const MODULE_INDEXES = new Map();
function loadModuleIndex(mod) {
  if (!MODULE_INDEXES.has(mod.id)) {
    const p = fetchPart(modulePartUrl(mod, null, mod.split)).then(idx => {
      if (!idx || idx.format !== 1 || !idx.meta || idx.meta.id !== mod.id || !Array.isArray(idx.dafIndex) || !Array.isArray(idx.perakim) || !idx.dapim) {
        throw new Error("malformed index for " + mod.id);
      }
      return idx;
    });
    p.catch(() => MODULE_INDEXES.delete(mod.id)); // a failed download may be tried again
    MODULE_INDEXES.set(mod.id, p);
  }
  return MODULE_INDEXES.get(mod.id);
}

// Fetches one daf and prepares it for display. Returns null for a daf that has
// no content. A page opened before a new version went live asks for a key the
// server no longer has and gets the new file: reload once rather than mix them.
const DAF_REQUESTS = new Map();
function loadDafPart(mod, idx, daf) {
  const want = idx.dapim[daf];
  if (!want) return Promise.resolve(null);
  const key = mod.id + ":" + daf;
  if (!DAF_REQUESTS.has(key)) {
    // Started inside the promise, so a refused address is a failed download, not a crash.
    const p = Promise.resolve().then(() => fetchPart(modulePartUrl(mod, daf, want.v))).then(part => {
      if (!part || part.daf !== daf || !part.content) throw new Error("malformed daf file " + daf);
      if (part.v !== want.v) {
        let tried = null;
        try { tried = sessionStorage.getItem("mysugya:reloaded"); sessionStorage.setItem("mysugya:reloaded", idx.dataVersion + part.v); } catch { tried = idx.dataVersion + part.v; } // nothing can be remembered: never reload by itself
        if (tried !== idx.dataVersion + part.v) { window.location.reload(); return new Promise(() => {}); }
        throw new Error("daf " + daf + " is from another version");
      }
      applyEnCorrections(part.content, part.enCorrections);
      applyPrintedLineKinds(part.content, part.startKind);
      return part.content;
    });
    p.catch(() => DAF_REQUESTS.delete(key));
    DAF_REQUESTS.set(key, p);
  }
  return DAF_REQUESTS.get(key);
}

// Makes a daf of the open tractate available in DAF_CONTENT.
function ensureDaf(daf) {
  if (!DAF_PARTS || DAF_CONTENT[daf] || !DAF_PARTS.dapim[daf]) return null;
  const mod = MYSUGYA_MANIFEST.find(m => m.id === TRACTATE_META.id);
  return loadDafPart(mod, DAF_PARTS, daf).then(content => { DAF_CONTENT[daf] = content; });
}

// Hebrew text without vowels, by sugya id: only a Hebrew search asks for it.
function loadModuleWords(mod) {
  if (!mod.split) return Promise.resolve({});
  return Promise.resolve().then(() => fetchPart(modulePartUrl(mod, null, mod.split, "words"))).catch(() => ({}));
}

// What the daf picker lists for a tractate. Without the index (the development
// shell, a failed download) it still offers every page, by number only.
async function loadPickerIndex(mod) {
  if (mod.split) {
    try {
      const idx = await loadModuleIndex(mod);
      return { dafIndex: idx.dafIndex, perakim: idx.perakim, sugyot: Object.fromEntries(Object.entries(idx.dapim).map(([daf, d]) => [daf, d.sugyot])) };
    } catch (err) { console.warn("[MySugya]", err && err.message); }
  }
  if (typeof TRACTATE_META !== "undefined" && TRACTATE_META.id === mod.id) {
    return {
      dafIndex: DAF_INDEX, perakim: PERAKIM,
      sugyot: Object.fromEntries(Object.entries(DAF_CONTENT).map(([daf, c]) => [daf, (c.sugyot || []).map(s => [s.id, (s.display && s.display.title) || ""])])),
    };
  }
  return { dafIndex: modulePages(mod).map(id => ({ id, perek: 1, topic: "" })), perakim: [], sugyot: {} };
}

function DafPicker(props) {
  const tools = useMemo(() => ({ loadIndex: loadPickerIndex, loadWords: loadModuleWords, store: LS, gemaraId, hebrewNum }), []);
  return <window.MySugyaPicker.DafPicker modules={MYSUGYA_MANIFEST} tools={tools} {...props}/>;
}

function dafEntry(dafId) { return DAF_INDEX.find(d => d.id === dafId); }
function dafIdx(dafId)   { return DAF_INDEX.findIndex(d => d.id === dafId); }

function hebrewNum(n) {
  const ones = ["", "א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט"];
  const tens = ["", "י", "כ", "ל", "מ", "נ", "ס", "ע", "פ", "צ"];
  const hundreds = ["", "ק", "ר", "ש", "ת"];
  const rest = n % 100;
  const low = rest === 15 ? "טו" : rest === 16 ? "טז" : tens[Math.floor(rest / 10)] + ones[rest % 10];
  return hundreds[Math.floor(n / 100)] + low;
}

function hebrewizeDaf(id) {
  const m = id.match(/^(\d+)([ab])$/);
  if (!m) return id;
  const amud = m[2] === "a" ? "עמוד א" : "עמוד ב";
  return `${hebrewNum(parseInt(m[1], 10))} ${amud}`;
}

// Gemara-style: טו. (amud a) or טו: (amud b)
function gemaraId(id) {
  const m = id.match(/^(\d+)([ab])$/);
  if (!m) return id;
  return hebrewNum(parseInt(m[1], 10)) + (m[2] === "a" ? "." : ":");
}

// =============================================================================
// ICONS — small inline set
// =============================================================================
const Icons = {
  Search: () => <span aria-hidden="true">⌕</span>,
  Bookmark: () => <span aria-hidden="true">☆</span>,
  BookmarkFilled: () => <span aria-hidden="true">★</span>,
  Check: () => <span aria-hidden="true">✓</span>,
  Arrow: ({ dir = "right" }) => <span aria-hidden="true">{dir === "left" ? "←" : "→"}</span>,
  Settings: () => <span aria-hidden="true">⚙</span>,
};

// =============================================================================
// LOGO — samekh (ס · Sugya) holding the two-partner S (My / chavruta).
// Single-color via currentColor, so it adapts to light and dark surfaces.
// =============================================================================
function Logo({ className }) {
  return (
    <svg
      className={className || "brand-logo"}
      viewBox="0 0 64 64"
      width="28"
      height="28"
      fill="none"
      stroke="currentColor"
      strokeLinecap="round"
      strokeLinejoin="round"
      role="img"
      aria-label="My Sugya"
    >
      <rect x="10" y="13" width="44" height="42" rx="16" strokeWidth="4.5" />
      <path d="M16 14 C11 11 10 7 14 5" strokeWidth="4.5" />
      <g strokeWidth="3.6">
        <path d="M39 27 C32 24 28 28 32 32 C36 36 32 41 25 38" />
        <circle cx="40.5" cy="26.5" r="3.4" fill="currentColor" stroke="none" />
        <circle cx="23.5" cy="38.5" r="3.4" fill="currentColor" stroke="none" />
      </g>
    </svg>
  );
}

// =============================================================================
// VILNA POSITION FEATURES
// =============================================================================

function AmudGauge({ pct }) {
  return (
    <div className="amud-gauge" aria-hidden="true">
      <div className="amud-gauge-fill" style={{ width: `${Math.min(100, pct * 100)}%` }}/>
    </div>
  );
}

// Sugya records keep their heading in display.title; there is no top-level
// title field. Navigation strips show the full heading as the tooltip and
// the part before the first colon as the short label.
function sugyaNavTitle(s) {
  return (s.display && s.display.title) || deriveFallbackTitle(s.display, s.learning);
}
function sugyaNavLabel(s) {
  return sugyaNavTitle(s).split(":")[0];
}

// Numbered sugya buttons that stay under the header, so the reader can see
// which sugya is on screen and jump to another. Titles show where they fit.
function SugyaBar({ sugyot, currentIdx }) {
  if (!sugyot || sugyot.length < 2) return null;
  return (
    <nav className="sugya-bar" aria-label="Sugyot on this daf">
      {sugyot.map((s, i) => (
        <button
          key={s.id}
          type="button"
          className={"sb-btn" + (i === currentIdx ? " is-active" : "")}
          onClick={() => document.getElementById(s.id)?.scrollIntoView({ behavior: "smooth" })}
          title={sugyaNavTitle(s)}
          aria-label={"Sugya " + (i + 1) + ": " + sugyaNavTitle(s)}
          aria-current={i === currentIdx ? "true" : undefined}
        >
          <span className="sb-num">{i + 1}</span>
          <span className="sb-label">{sugyaNavTitle(s).replace(/^(Mishnah|Gemara):\s*/, "")}</span>
        </button>
      ))}
    </nav>
  );
}

function SugyaTimeline({ sugyot, currentIdx }) {
  if (!sugyot?.length) return null;
  return (
    <nav className="sugya-timeline" aria-label="Sugya navigation">
      {sugyot.map((s, i) => {
        const vl = (s.lines || []).find(l => l?.vilna_line != null)?.vilna_line;
        return (
          <button
            key={s.id}
            className={"tl-btn" + (i === currentIdx ? " is-active" : "")}
            onClick={() => document.getElementById(s.id)?.scrollIntoView({ behavior: "smooth" })}
            title={sugyaNavTitle(s)}
            aria-label={sugyaNavTitle(s)}
            aria-current={i === currentIdx ? "true" : undefined}
          >
            {vl != null && <span className="tl-vl">L{vl}</span>}
            <span className="tl-label">{sugyaNavLabel(s)}</span>
          </button>
        );
      })}
    </nav>
  );
}

function SugyaPipDots({ sugyot, currentIdx }) {
  if (!sugyot?.length) return null;
  return (
    <nav className="pip-dots" aria-label="Sugya navigation">
      {sugyot.map((s, i) => (
        <button
          key={s.id}
          className={"pip-dot" + (i <= currentIdx ? " reached" : "") + (i === currentIdx ? " current" : "")}
          onClick={() => document.getElementById(s.id)?.scrollIntoView({ behavior: "smooth" })}
          title={sugyaNavTitle(s)}
          aria-label={sugyaNavTitle(s)}
          aria-current={i === currentIdx ? "true" : undefined}
        />
      ))}
    </nav>
  );
}

function BottomDock({ sugyot, currentIdx }) {
  if (!sugyot?.length) return null;
  return (
    <nav className="bottom-dock" aria-label="Sugya navigation">
      {sugyot.map((s, i) => (
        <button
          key={s.id}
          className={"dock-btn" + (i === currentIdx ? " is-active" : "")}
          onClick={() => document.getElementById(s.id)?.scrollIntoView({ behavior: "smooth" })}
          title={sugyaNavTitle(s)}
          aria-label={sugyaNavTitle(s)}
          aria-current={i === currentIdx ? "true" : undefined}
        >
          <span className="dock-num">{i + 1}</span>
          <span className="dock-label">{sugyaNavLabel(s)}</span>
        </button>
      ))}
    </nav>
  );
}

// =============================================================================
// LINE TAGS — labels for question / answer / etc
// =============================================================================
const LINE_TAGS = {
  question:   { en: "Question",   he: "שְׁאֵלָה" },
  answer:     { en: "Answer",     he: "תְּשׁוּבָה" },
  objection:  { en: "Objection",  he: "קוּשְׁיָא" },
  proof:      { en: "Proof",      he: "רְאָיָה" },
  conclusion: { en: "Conclusion", he: "מַסְקָנָא" },
  mishnah:    { en: "Mishnah",    he: "מִשְׁנָה" },
  mishna:     { en: "Mishnah",    he: "מִשְׁנָה" },
  gemara:     { en: "Gemara",     he: "גְּמָרָא" },
  aside:      { en: "Aside",      he: "אַגַּב" },
};

// =============================================================================
// CHROME — top bar with daf navigator & actions
// =============================================================================
function Chrome({ daf, perek, hasPrev, hasNext, onPrev, onNext, isBookmarked, onBookmark, onJump, onTweaks, scrollPct, showGaugeBar }) {
  return (
    <header className="chrome">
      <div className="chrome-inner">

        <div className="brand">
          <Logo className="brand-logo" />
          <span className="brand-name">My Sugya</span>
          <span className="brand-beta">BETA</span>
        </div>

        <div className="chrome-location">
          <button className="chrome-nav-arrow" disabled={!hasPrev} onClick={onPrev} aria-label="Previous daf">
            <Icons.Arrow dir="left"/>
          </button>
          <button className="chrome-daf" onClick={onJump} title="Pick a daf (⌘K)" aria-label="Open daf picker">
            <div className="chrome-daf-id">
              <span>{TRACTATE_META.title} {daf}</span>
              <span className="chrome-daf-he" lang="he" translate="no" dir="rtl">{gemaraId(daf)}</span>
            </div>
            <span className="chrome-perek-name">Perek {perek.n} · {perek.name_en}</span>
          </button>
          <button className="chrome-nav-arrow" disabled={!hasNext} onClick={onNext} aria-label="Next daf">
            <Icons.Arrow dir="right"/>
          </button>
        </div>

        <div className="chrome-actions">
          <button
            className={"icon-btn " + (isBookmarked ? "is-active" : "")}
            onClick={onBookmark}
            title={isBookmarked ? "Remove bookmark" : "Bookmark this daf"}
            aria-label={isBookmarked ? "Remove bookmark" : "Bookmark this daf"}
          >
            {isBookmarked ? <Icons.BookmarkFilled/> : <Icons.Bookmark/>}
          </button>
          <button className="icon-btn" onClick={onTweaks} title="Display settings" aria-label="Open display settings">
            <Icons.Settings/>
          </button>
        </div>

      </div>
      {showGaugeBar && <AmudGauge pct={scrollPct}/>}
    </header>
  );
}

// =============================================================================
// PROGRESS RAIL — all amudim, current/bookmarked/completed/rich
// =============================================================================
function ProgressRail({ currentDaf, bookmarks, completed, onSelect }) {
  const currentPerek = tractatePerek(currentDaf);
  return (
    <div className="progress-rail">
      <div className="progress-rail-inner">
        <div className="rail-cells">
          {DAF_INDEX.map(d => {
            const isActive = d.id === currentDaf;
            const isBm = bookmarks.includes(d.id);
            const isDone = completed.includes(d.id);
            const isRich = d.status === "rich";
            const cls = [
              "rail-cell",
              isActive && "is-active",
              isBm && "is-bookmarked",
              isDone && "is-completed",
              isRich && "is-rich",
            ].filter(Boolean).join(" ");
            const label = [d.id, isDone && "completed", isBm && "bookmarked", isRich && "rich content"].filter(Boolean).join(", ");
            return (
              <button key={d.id} className={cls} onClick={() => onSelect(d.id)} aria-label={label} aria-current={isActive ? "true" : undefined}>
                <span className="rail-tip" aria-hidden="true">{d.id}{isRich ? " · rich" : ""}</span>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}

// =============================================================================
// DAF HEAD
// =============================================================================
const DAF_SUMMARY_CLAMP_CHARS = 280;

function DafHead({ daf, perek, summary, isBookmarked, onBookmark, isCompleted, onComplete }) {
  const [summaryOpen, setSummaryOpen] = useState(false);
  useEffect(() => { setSummaryOpen(false); }, [daf]);
  const longSummary = !!summary && summary.length > DAF_SUMMARY_CLAMP_CHARS;
  return (
    <header className="daf-head">
      <div>
        <p className="daf-eyebrow">
          <span className="dot"/>
          Tractate {TRACTATE_META.title} · Perek {perek.n} · {perek.name_en}
        </p>
        <div className="daf-title-row">
          <h1 className="daf-title-he" lang="he" translate="no">{hebrewizeDaf(daf)}</h1>
          <h2 className="daf-title-en">{TRACTATE_META.title} {daf}</h2>
        </div>
        {summary && (
          <p id={"daf-summary-" + daf} className={"daf-summary" + (longSummary && !summaryOpen ? " is-clamped" : "")}>{summary}</p>
        )}
        {longSummary && (
          <button
            type="button"
            className="daf-summary-toggle"
            aria-expanded={summaryOpen}
            aria-controls={"daf-summary-" + daf}
            onClick={() => setSummaryOpen(v => !v)}
          >
            {summaryOpen ? "Show less" : "Read the full daf overview"}
          </button>
        )}
      </div>
      <div className="daf-meta">
        <button className={"daf-meta-pill" + (isBookmarked ? " is-bookmarked" : "")} onClick={onBookmark} aria-pressed={isBookmarked}>
          {isBookmarked ? <Icons.BookmarkFilled/> : <Icons.Bookmark/>}
          {isBookmarked ? "Bookmarked" : "Bookmark"}
        </button>
        <button className={"daf-meta-pill" + (isCompleted ? " is-bookmarked" : "")} onClick={onComplete} aria-pressed={isCompleted}>
          <Icons.Check/>
          {isCompleted ? "Completed" : "Mark complete"}
        </button>
      </div>
    </header>
  );
}

// =============================================================================
// LINE — Hebrew + elucidated English (literal portions bolded per WD convention)
// =============================================================================
// Some Vilna lines have no English in the William Davidson translation:
// the chapter-closing Hadran formula and the printed catchword at the foot
// of an amud that points to the next amud's opening. Say what they are
// instead of showing an empty English line. Returns null for every other
// line, so nothing is ever added to a line that has its own translation.
function untranslatedLineNote(line, isLastLineOfDaf) {
  if (stripHtml(line.en).trim()) return null;
  const words = stripNekudot(stripHtml(line.he)).replace(/[^\u05D0-\u05EA\s]/g, " ").trim().split(/\s+/).filter(Boolean);
  if (!words.length) return null;
  if (words[0] === "הדרן") {
    return "Hadran: the traditional formula said on finishing a chapter, \"we will return to you\". Not translated in the source edition.";
  }
  if (isLastLineOfDaf && words.length === 1) {
    return "Catchword: the printed page repeats the opening of the next amud here. Not translated in the source edition.";
  }
  return null;
}

// =============================================================================
// VILNA PAGE GEOMETRY
// =============================================================================
// The printed Vilna column is a justified block: every line runs the full
// width of the column, and the column itself changes width down the page.
// The data carries the printed line breaks (a "\n" inside `he`) and the
// printed line number of each segment's first row (`vilna_line`). The
// helpers below turn that into printed rows, measure each row in the real
// typeface, and group rows into runs of equal column width ("zones") so the
// app can set each row to its printed measure.

const VILNA_SECTION_MARKERS = new Set(["גמ׳", "גמ'", "מתני׳", "מתני'"]);

// One segment's Hebrew as printed rows of { text, strong } runs. <big> and
// <strong> mark the enlarged opening word of a chapter and may span a row
// break. The first row's section marker (גמ׳ / מתני׳) is bold in print.
function heRowRuns(he, showNekudot) {
  const rows = [[]];
  let strong = 0;
  String(he || "").split(/(<[^>]+>|\n)/).forEach(tok => {
    if (!tok) return;
    if (tok === "\n") { rows.push([]); return; }
    if (tok[0] === "<") {
      if (/^<(big|strong)\b/i.test(tok)) strong++;
      else if (/^<\/(big|strong)>/i.test(tok)) strong = Math.max(0, strong - 1);
      return;
    }
    rows[rows.length - 1].push({ text: showNekudot ? tok : stripNekudot(tok), strong: strong > 0 });
  });
  const first = rows[0];
  if (first.length && !first[0].strong) {
    const m = first[0].text.match(/^(\s*)(\S+)([\s\S]*)$/);
    if (m && VILNA_SECTION_MARKERS.has(stripNekudot(m[2]))) {
      rows[0] = [{ text: m[1] + m[2], strong: true }, { text: m[3], strong: false }, ...first.slice(1)];
    }
  }
  return rows;
}

function runsText(runs) { return runs.map(r => r.text).join("").replace(/\s+/g, " ").trim(); }

// Every printed Gemara row of a daf, in order. A printed row that two
// segments share (one ends mid-line, the next begins there) has two pieces.
function buildVilnaRows(sugyot, showNekudot) {
  const byNum = new Map();
  (sugyot || []).forEach((s, si) => (s.lines || []).filter(Boolean).forEach(l => {
    if (l.vilna_line == null) return;
    heRowRuns(l.he, showNekudot).forEach((runs, i) => {
      const n = l.vilna_line + i;
      if (!byNum.has(n)) byNum.set(n, { n, pieces: [] });
      byNum.get(n).pieces.push({ lineId: l.id, sugyaIdx: si, rowIdx: i, runs, text: runsText(runs) });
    });
  }));
  return [...byNum.values()].sort((a, b) => a.n - b.n).map(r => ({ ...r, text: r.pieces.map(p => p.text).join(" ") }));
}

let _vilnaMeasureCtx = null;
// Natural width of each string in em of the given typeface, or null when the
// browser cannot measure (no canvas). Callers fall back to ragged rows.
function measureRowsEm(texts, fontFamily, weight) {
  try {
    if (!_vilnaMeasureCtx) _vilnaMeasureCtx = document.createElement("canvas").getContext("2d");
    const ctx = _vilnaMeasureCtx;
    if (!ctx) return null;
    ctx.font = `${weight} 100px ${fontFamily}`;
    return texts.map(t => ctx.measureText(t).width / 100);
  } catch (e) { return null; }
}

function medianOf(xs) {
  const a = xs.slice().sort((x, y) => x - y);
  return a.length ? a[Math.floor(a.length / 2)] : 0;
}

// Group consecutive rows into zones of one column width. Returns, per row,
// { w, justify }: `w` is the measure to set the row to and `justify` says
// whether the row fills it (a short closing row or catchword does not). A
// single over-long row (the digital text spells out what print abbreviates)
// is set slightly smaller, by `scale`, so it still occupies one printed line.
function vilnaZones(ws) {
  const n = ws.length, out = new Array(n);
  const med = medianOf(ws.filter(w => w > 0));
  let i = 0;
  while (i < n) {
    if (ws[i] < 0.5 * med) { out[i] = { w: null, justify: false, zone: i }; i++; continue; }
    const members = [i];
    let ref = ws[i], j = i + 1;
    for (; j < n; j++) {
      const r = ws[j] / ref;
      if (r >= 0.72 && r <= 1.25) { members.push(j); ref = medianOf(members.map(k => ws[k])); continue; }
      const nx = j + 1 < n ? ws[j + 1] / ref : null;
      const wide = r > 1.4 && (nx == null || nx > 1.4);
      const narrow = r < 0.72 && r > 0.45 && nx != null && nx < 0.72 && nx > 0.45 && Math.abs(nx - r) < 0.15;
      if (wide || narrow) break;
    }
    const zoneW = Math.max(...members.map(k => ws[k]));
    const inZone = new Set(members);
    for (let k = i; k < j; k++) {
      out[k] = inZone.has(k) ? { w: zoneW, justify: true, zone: i }
        : ws[k] < ref ? { w: zoneW, justify: false, zone: i }
        : overlongRow(ws[k], zoneW, i);
    }
    i = j;
  }
  // A very short row (a boxed opening word, a catchword, the tail of a line)
  // sits inside the column it belongs to: the one before it, else after it.
  for (let k = 0; k < n; k++) if (out[k].w == null) out[k].w = k > 0 ? out[k - 1].w : null;
  for (let k = n - 1; k >= 0; k--) if (out[k].w == null) out[k].w = k < n - 1 ? out[k + 1].w : ws[k];
  return out;
}

function overlongRow(natural, zoneW, zone) {
  const scale = Math.max(0.8, zoneW / natural);
  return { w: natural * scale, justify: true, scale, zone };
}

// CSS for a measured row: its printed measure in em, and the reduced size of
// an over-long row (the em width is restated in the row's own smaller em).
function vilnaRowStyle(w, scale) {
  if (w == null) return undefined;
  if (!scale || scale >= 1) return { width: w.toFixed(3) + "em" };
  return { width: (w / scale).toFixed(3) + "em", fontSize: scale.toFixed(4) + "em" };
}

// True once the self-hosted Hebrew faces are loaded, so rows are measured in
// the typeface they are drawn in.
function useHebrewFontsReady() {
  const [ready, setReady] = useState(0);
  useEffect(() => {
    let live = true;
    const fonts = document.fonts;
    if (!fonts || !fonts.load) { setReady(1); return; }
    Promise.all([
      fonts.load('500 20px "Frank Ruhl Libre"', "אבג"),
      fonts.load('700 20px "Frank Ruhl Libre"', "אבג"),
      fonts.load('400 20px "Noto Rashi Hebrew"', "אבג"),
    ]).catch(() => null).then(() => { if (live) setReady(n => n + 1); });
    // A face that arrives later (the Latin subset used for punctuation and
    // digits loads only when a line needs it) changes widths: measure again.
    const again = () => { if (live) setReady(n => n + 1); };
    if (fonts.addEventListener) fonts.addEventListener("loadingdone", again);
    return () => { live = false; if (fonts.removeEventListener) fonts.removeEventListener("loadingdone", again); };
  }, []);
  return ready;
}

function cssFontVar(name, fallback) {
  try {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;
  } catch (e) { return fallback; }
}

// Printed-measure layout for a daf's Gemara rows: per row { n, pieces, w,
// justify }, plus a lookup of each segment row's placement for the study
// view ("lineId:rowIdx" -> { w, mode }). `mode` is "full" for a whole
// printed line, "head"/"tail" for the first/second part of a shared line.
function useVilnaLayout(sugyot, showNekudot, printLines) {
  const fontsReady = useHebrewFontsReady();
  return useMemo(() => {
    const rows = applyPrintWording(buildVilnaRows(sugyot, showNekudot), printLines);
    const ws = fontsReady ? measureRowsEm(rows.map(r => r.text), cssFontVar("--ff-hebrew", "serif"), 500) : null;
    const zones = ws ? vilnaZones(ws) : null;
    const place = new Map();
    rows.forEach((r, i) => {
      r.w = zones ? zones[i].w * 1.015 : null;
      r.natural = ws ? ws[i] : null;
      r.scale = zones ? zones[i].scale || 1 : 1;
      r.justify = zones ? zones[i].justify : false;
      r.zone = zones ? zones[i].zone : 0;
      r.pieces.forEach((p, pi) => {
        const mode = r.pieces.length === 1 ? (r.justify ? "full" : "short") : pi === 0 ? "head" : pi === r.pieces.length - 1 ? "tail" : "mid";
        place.set(p.lineId + ":" + p.rowIdx, { w: r.w, mode, scale: r.scale });
      });
    });
    return { rows, place, measured: !!zones };
  }, [sugyot, showNekudot, fontsReady, printLines]);
}

// ---- Vilna page geometry -------------------------------------------------
// The printed page is three streams of lines: the Gemara in the centre, Rashi
// on the inner margin and Tosafot on the outer margin. The measured width of
// every printed line says which shape the page takes: both commentaries open
// with a few wide lines above the Gemara, run down beside it as narrow
// columns, and the one that outlasts the Gemara carries on beneath it in wide
// lines; where a commentary ends first, the Gemara widens over its column.
// vilnaPageGeometry() places every line as a box (x from the inner edge, y
// from the top, all in em of the Gemara face). A column's line pitch is fitted
// so it ends exactly where the widths say it ends. Nothing here reads a scan:
// the shape follows from the line lengths the print itself fixed.
// The measure most full lines of a column share: the narrowest well-filled
// cluster of line widths (short closing lines do not cluster).
function vpRef(ws) {
  const a = ws.filter(w => w > 0).sort((x, y) => x - y), n = a.length;
  if (n < 4) return medianOf(a);
  const need = Math.max(4, 0.1 * n);
  for (let i = 0; i < n; i++) {
    const m = a.filter(y => y >= a[i] && y <= 1.18 * a[i]);
    if (m.length >= need) return medianOf(m);
  }
  return medianOf(a);
}
function vpClusterMax(ws, ref) { return Math.max(ref, ...ws.filter(w => w >= ref / 1.12 && w <= ref * 1.12)); }
// A line set smaller so it fits its place, with a little room for the
// difference between measured and drawn text.
function vpFit(w, slot) { return w > 0.98 * slot ? Math.max(0.7, 0.98 * slot / w) : 1; }
function vpNearest(w, slots) {
  let best = slots[0], bd = Infinity;
  slots.forEach(s => { const d = Math.abs(Math.log(w / s.w)); if (d < bd) { bd = d; best = s; } });
  return best;
}
function vpCommentary(ws, ref, col, wideSlots) {
  const n = ws.length, q = ws.map(w => w / ref);
  // The page opens with a few wide lines of each commentary above the
  // Gemara. A short closing line among them still belongs to that opening.
  let L = 0;
  if (n && (q[0] > 1.4 || (n > 1 && q[1] > 1.4))) {
    for (let i = 0; i < Math.min(n, 6); i++) if (q[i] > 1.4) L = i + 1;
    while (L < n && q[L] > 1.4) L++;
  }
  let end = L;
  while (end < n) {
    if (q[end] > 1.4 && !(q[end] < 1.6 && (end + 1 >= n || q[end + 1] <= 1.4) && end > L && q[end - 1] <= 1.4)) break;
    end++;
  }
  const rows = [];
  for (let k = 0; k < n; k++) {
    const kind = k < L ? "lead" : k < end ? "col" : "tail";
    let slot;
    if (kind === "col") slot = { w: col, id: "col" };
    else if (q[k] > 1.4) slot = vpNearest(ws[k], wideSlots);
    else if (kind === "lead") slot = k > 0 ? rows[k - 1].slot : vpNearest(ws[Math.min(1, n - 1)], wideSlots);
    else if (q[k] < 0.6 && k > 0) slot = rows[k - 1].slot;
    else slot = { w: col, id: "col" };
    rows.push({ kind, slot, w: ws[k], short: ws[k] < 0.8 * slot.w });
  }
  return { rows, L, K: end - L, tail: n - end };
}
// A page without Tosafot sets Rashi on both margins: the column runs down
// the inner side and carries on at the top of the outer side, where it opens
// with wide lines again. Returns the index where the outer part starts.
function vpRashiSplit(rw) {
  const ref = vpRef(rw), q = rw.map(w => w / ref), n = rw.length;
  let i = 0; while (i < n && q[i] > 1.4) i++;
  let narrow = 0;
  for (; i < n; i++) {
    if (q[i] <= 1.4) { narrow++; continue; }
    if (narrow < 6) return 0;
    let j = i; while (j < n && q[j] > 1.4) j++;
    let after = 0; for (let k = j; k < n && q[k] <= 1.4; k++) after++;
    return j - i >= 2 && j - i <= 6 && after >= 6 ? i : 0;
  }
  return 0;
}
function vilnaPageGeometry(gw, rwAll, twIn, opt) {
  const split = twIn.length ? 0 : vpRashiSplit(rwAll);
  const rw = split ? rwAll.slice(0, split) : rwAll, tw = split ? rwAll.slice(split) : twIn;
  const gap = opt.gap, pg = opt.pg, pc = opt.pc;
  const refG = vpRef(gw);
  // A commentary column is narrower than the Gemara column. Where most of a
  // commentary's lines are wide (it fills the page under a short Gemara), the
  // column measure comes from its narrow lines alone, or from the Gemara's.
  const colRef = ws => {
    const r = vpRef(ws);
    if (!ws.length || r <= 1.15 * refG) return r;
    const narrow = ws.filter(w => w > 0.4 * refG && w < 0.95 * refG);
    return narrow.length >= 3 ? medianOf(narrow) : 0.6 * refG;
  };
  const refR = colRef(rw), refT = tw.length ? colRef(tw) : 0;
  const W0 = vpClusterMax(gw, refG) * 1.015;
  let colR = rw.length ? refR * opt.colStretch : 0, colT = refT ? refT * opt.colStretch : 0;
  // Where the Gemara runs over one commentary column, that column is at
  // least as wide as those lines need (the print sets narrow columns loosely).
  const over = gw.filter(w => w > 1.4 * refG && w < 2.1 * refG);
  if (over.length >= 3) {
    const want = medianOf(over) * 0.97 - W0 - gap;
    if (colR) colR = Math.min(1.2 * colR, Math.max(colR, want));
    if (colT) colT = Math.min(1.2 * colT, Math.max(colT, want));
  }
  const P = colR + (colR ? gap : 0) + W0 + (colT ? gap + colT : 0);
  const gx0 = colR ? colR + gap : 0, gx1 = gx0 + W0;
  const wide = c => [{ w: (P - gap) / 2, id: "half" }, { w: (c === "r" ? gx1 : P - gx0), id: "two" }, { w: P, id: "full" }];
  const R = vpCommentary(rw, refR, colR, colT ? wide("r") : [{ w: gx1, id: "two" }]);
  const T = vpCommentary(tw, refT || 1, colT, wide("t"));
  // Gemara rows.
  const n = gw.length, leadGap = 0.12;
  const hits = (b, o) => b.x0 < o.x1 - 0.2 && o.x0 < b.x1 - 0.2 && b.y < o.y + o.h - 0.04 && o.y < b.y + b.h - 0.04;
  const boxes = [];
  let pushes = 0;
  const settle = b => { for (let guard = 0; guard < 400; guard++) { const o = boxes.find(x => hits(b, x)); if (!o) break; b.y = o.y + o.h; if (!guard) pushes++; } return b; };
  const mk = (s, row, y, h) => { const slot = row.slot.w; return { x0: s.k === "r" ? 0 : P - slot, x1: s.k === "r" ? slot : P, y, h, w: row.w, slot, kind: row.kind, slotId: row.slot.id, justify: !row.short, scale: vpFit(row.w, slot) }; };
  const streams = [{ c: R, k: "r", i: 0, y: 0, out: [] }, { c: T, k: "t", i: 0, y: 0, out: [] }];
  // The opening wide lines of both commentaries, above the Gemara.
  for (;;) {
    const live = streams.filter(s => s.i < s.c.L);
    if (!live.length) break;
    const s = live.sort((a, b) => a.y - b.y)[0];
    const b = settle(mk(s, s.c.rows[s.i], s.y, pc));
    boxes.push(b); s.out.push(b); s.y = b.y + pc; s.i++;
  }
  const y0 = boxes.length ? Math.max(...boxes.map(b => b.y + b.h)) + leadGap : 0;
  // Where each narrow column starts: under its own opening lines, and under
  // an opening line of the other commentary that spans the page.
  streams.forEach(s => {
    const probe = settle({ x0: s.k === "r" ? 0 : P - (s.k === "r" ? colR : colT), x1: s.k === "r" ? colR : P, y: s.c.L ? s.y + leadGap : 0, h: pc });
    s.ys = probe.y;
  });
  pushes = 0;
  const hg0 = gw.map((_, i) => (i === 0 && opt.initial ? opt.initialH : pg));
  const ygN = i => y0 + hg0.slice(0, i).reduce((a, b) => a + b, 0);
  const q = gw.map(w => w / refG);
  const cls = q.map(x => (x > 1.3 ? "w" : x < 0.6 ? "s" : "n"));
  for (let i = 0; i < n; i++) if (cls[i] === "s") cls[i] = i > 0 ? cls[i - 1] : "n";
  // A lone over-long row inside the narrow column stays narrow.
  for (let i = 0; i < n; i++) {
    if (cls[i] !== "w" || q[i] < 0.6) continue;
    const prevN = i === 0 || cls[i - 1] === "n", nextN = i + 1 < n && cls[i + 1] === "n" && q[i + 1] >= 0.6;
    if (prevN && nextN && i > 0) cls[i] = "n";
  }
  const SR = streams[0], ST = streams[1];
  const fitTo = (s, yEnd) => (s.c.K > 0 ? (yEnd - s.ys) / s.c.K : null);
  const ext = gw.map(() => ({ r: false, t: false }));
  let side = null;
  // Each wide line runs over one commentary column or over both; a run of
  // lines over one column all take the same side.
  const sideW = s => (s === "r" ? gx1 : P - gx0);
  const lvl = gw.map((w, i) => {
    if (cls[i] !== "w") return "n";
    if (!colT || !colR) return "s";
    if (q[i] < 0.6) return null;
    return w > 0.93 * Math.sqrt(P * Math.max(sideW("r"), sideW("t"))) ? "f" : "s";
  });
  for (let i = 0; i < n; i++) if (lvl[i] == null) lvl[i] = i > 0 && lvl[i - 1] !== "n" ? lvl[i - 1] : "s";
  for (let i = 1; i + 1 < n; i++) if (lvl[i] !== "n" && lvl[i - 1] !== "n" && lvl[i - 1] === lvl[i + 1] && lvl[i] !== lvl[i - 1]) lvl[i] = lvl[i - 1];
  // Once the Gemara spans the page it stays that wide to the end of the run.
  for (let i = 1; i < n; i++) if (lvl[i] === "s" && lvl[i - 1] === "f") lvl[i] = "f";
  for (let i = 0; i < n; i++) {
    if (lvl[i] === "n") continue;
    let pick = "f";
    if (lvl[i] === "s") {
      if (!colT) pick = "r";
      else if (!colR) pick = "t";
      else if (side) pick = side;
      else {
        // The column that ends where the Gemara widens is the one whose
        // lines fit that height at the more natural line pitch.
        const score = s => { const p = fitTo(s, ygN(i)); return p == null || p <= 0 ? 9 : Math.abs(Math.log(p / pc)) + (s.c.tail > 0 ? 0.5 : 0); };
        pick = score(SR) <= score(ST) ? "r" : "t";
      }
      side = pick;
    }
    ext[i] = { r: pick === "r" || pick === "f", t: pick === "t" || pick === "f" };
  }
  const firstExt = k => { const i = ext.findIndex(e => e[k]); return i < 0 ? null : i; };
  // A column the Gemara never widens over ends level with the Gemara. The
  // Gemara's own line pitch gives a little so the three columns end together.
  const gemNat = ygN(n) - y0;
  const level = streams.filter(s => s.c.K > 0 && firstExt(s.k) == null).map(s => s.ys + s.c.K * pc - y0)
    .filter((e, i, all) => e > 0.85 * gemNat && e < 1.25 * gemNat);
  const lvlStreams = streams.filter(s => s.c.K > 0 && firstExt(s.k) == null && (s.c.tail > 0 || (s.ys + s.c.K * pc - y0 > 0.85 * gemNat && s.ys + s.c.K * pc - y0 < 1.25 * gemNat)));
  const stretch = level.length && gemNat > 0 ? Math.min(1.2, Math.max(0.92, level.reduce((a, b) => a + b, 0) / level.length / gemNat)) : 1;
  const hg = hg0.map(h => h * stretch);
  const yg = []; { let y = y0; for (let i = 0; i < n; i++) { yg.push(y); y += hg[i]; } yg.push(y); }
  const gem = gw.map((w, i) => {
    const x0 = ext[i].r ? 0 : gx0, x1 = ext[i].t ? P : gx1, slot = x1 - x0;
    const b = { x0, x1, y: yg[i], h: hg[i], w, slot, justify: w >= 0.8 * slot, scale: vpFit(w, slot) };
    boxes.push(b); return b;
  });
  streams.forEach(s => {
    const j = firstExt(s.k);
    const yEnd = j != null ? yg[j] : lvlStreams.includes(s) ? yg[n] : null;
    const p = yEnd == null ? null : fitTo(s, yEnd);
    s.p = p == null ? pc : Math.min(1.4 * pc, Math.max(0.7 * pc, p));
  });
  for (;;) {
    const live = streams.filter(s => s.i < s.c.rows.length);
    if (!live.length) break;
    const s = live.sort((a, b) => a.y - b.y)[0], row = s.c.rows[s.i];
    const h = row.kind === "col" ? s.p : pc;
    if (s.i === s.c.L) s.y = Math.max(s.y, s.ys);
    const b = settle(mk(s, row, s.y, h));
    boxes.push(b); s.out.push(b); s.y = b.y + h; s.i++;
  }
  const H = Math.max(...boxes.map(b => b.y + b.h), 0);
  return { P, H, W0, colR, colT, gx0, gx1, gem, rashi: SR.out, tos: ST.out, split, pr: SR.p, pt: ST.p, pushes, y0, stretch, gemEnd: yg[n] };
}

// ---- Print wording -------------------------------------------------------
// The module ships the printed page's own text, one string per printed
// line, unvocalized and with the print's abbreviations (the raw Vilna line
// list the line breaks were taken from). The Vilna page view draws that
// text. The vocalized, spelled-out Sefaria text stays in the study view.

function heLetters(w) { return stripNekudot(w).replace(/[^\u05D0-\u05EA]/g, ""); }

// How many spelled-out words an abbreviation stands for: its letters must
// split into prefixes of consecutive words (א"ר = אמר רבי, ור"ל = וריש לקיש).
function abbreviationSpan(letters, words, from) {
  let best = 0;
  const walk = (li, wi) => {
    if (li === letters.length) { best = Math.max(best, wi - from); return; }
    if (wi >= words.length || wi - from >= 5) return;
    for (let j = 1; li + j <= letters.length; j++) {
      if (!words[wi].startsWith(letters.slice(li, li + j))) break;
      walk(li + j, wi + 1);
    }
  };
  walk(0, from);
  return best;
}

// Split one printed line among the segments that share it, so each part
// still answers to its own segment. Only the split point is estimated; the
// printed words are never changed.
function splitPrintRow(printText, pieces) {
  const td = printText.trim().split(/\s+/).filter(Boolean);
  if (pieces.length <= 1) return [td.join(" ")];
  const out = [];
  let ti = 0;
  pieces.forEach((p, k) => {
    if (k === pieces.length - 1) { out.push(td.slice(ti).join(" ")); return; }
    const pw = p.text.split(/\s+/).map(heLetters).filter(Boolean);
    const start = ti, cap = td.length - (pieces.length - 1 - k);
    let pi = 0;
    while (pi < pw.length && ti < cap) {
      const L = heLetters(td[ti]);
      const isAbbr = /["״'׳]/.test(td[ti]) && L.length >= 1;
      pi += isAbbr ? Math.max(1, abbreviationSpan(L, pw, pi)) : 1;
      ti++;
    }
    // Settle on the nearest word that opens like the next segment does.
    const next = heLetters((pieces[k + 1].text.split(/\s+/)[0]) || "");
    if (next) {
      const opens = i => i > start && i <= cap && heLetters(td[i] || "")[0] === next[0];
      const cand = [0, -1, 1, -2, 2].map(d => ti + d).find(opens);
      if (cand != null) ti = cand;
    }
    ti = Math.max(start + 1, Math.min(ti, cap));
    out.push(td.slice(start, ti).join(" "));
  });
  return out;
}

function printRuns(text, strongAll) {
  if (strongAll) return [{ text, strong: true }];
  const m = text.match(/^(\S+)([\s\S]*)$/);
  if (m && VILNA_SECTION_MARKERS.has(m[1])) return [{ text: m[1], strong: true }, { text: m[2], strong: false }];
  return [{ text, strong: false }];
}

// Replace each row's wording with the printed line of the same number. A
// printed line the segments do not cover (a catchword the data lacks) is
// still shown, answering to no segment.
function applyPrintWording(rows, printLines) {
  if (!Array.isArray(printLines) || !printLines.length) return rows;
  const byN = new Map(rows.map(r => [r.n, r]));
  const out = [];
  printLines.forEach((raw, i) => {
    const n = i + 1, text = String(raw || "").replace(/\s+/g, " ").trim();
    const row = byN.get(n);
    if (!row) { out.push({ n, text, pieces: [{ lineId: null, sugyaIdx: -1, rowIdx: 0, text, runs: printRuns(text, false) }] }); return; }
    const parts = splitPrintRow(text, row.pieces);
    out.push({
      n, text,
      pieces: row.pieces.map((p, k) => ({ ...p, text: parts[k], runs: printRuns(parts[k], p.runs.length > 0 && p.runs.every(x => x.strong)) })),
    });
  });
  rows.forEach(r => { if (r.n > printLines.length) out.push(r); });
  return out;
}

// Cache key for the page-view layer files, so a deploy is never served a
// stale print or Tosafot file from the browser cache (pipeline review 2026-12-11).
const PAGE_LAYER_KEY = PLATFORM_VERSION ? "?v=" + encodeURIComponent(PLATFORM_VERSION) : "";

// The printed line list for one daf, or null while loading, when the
// module does not ship one, or when print wording is switched off.
function useVilnaPrintLines(daf, enabled) {
  const [state, setState] = useState({ daf: null, lines: null });
  useEffect(() => {
    if (!enabled || !/^\d+[ab]$/.test(daf) || !/^[a-z0-9]+$/.test(String(TRACTATE_META.id || ""))) return;
    let live = true;
    fetch("modules/" + TRACTATE_META.id + "/assets/talmuddev/" + daf + ".json" + PAGE_LAYER_KEY)
      .then(r => (r.ok ? r.json() : null))
      .then(j => { if (live) setState({ daf, lines: j && j.daf === daf && Array.isArray(j.lines) && j.lines.every(x => typeof x === "string") ? j.lines : null }); })
      .catch(() => { if (live) setState({ daf, lines: null }); });
    return () => { live = false; };
  }, [daf, enabled]);
  return enabled && state.daf === daf ? state.lines : null;
}

// The Tosafot column of the printed page, line for line (text only). It is a
// page-view layer of its own: modules/<id>/assets/tosafot/<daf>.json. A
// module without the layer, or a page without Tosafot, shows no column.
function useVilnaTosafot(daf, enabled) {
  const [state, setState] = useState({ daf: null, lines: null });
  useEffect(() => {
    if (!enabled || !/^\d+[ab]$/.test(daf) || !/^[a-z0-9]+$/.test(String(TRACTATE_META.id || ""))) return;
    let live = true;
    const ok = l => l && Array.isArray(l.runs) && l.runs.length > 0 &&
      l.runs.every(r => Array.isArray(r) && r.length === 2 && ["", "big", "dh"].includes(r[0]) && typeof r[1] === "string");
    fetch("modules/" + TRACTATE_META.id + "/assets/tosafot/" + daf + ".json" + PAGE_LAYER_KEY)
      .then(r => (r.ok ? r.json() : null))
      .then(j => { if (live) setState({ daf, lines: j && j.daf === daf && Array.isArray(j.lines) && j.lines.every(ok) ? j.lines : null }); })
      .catch(() => { if (live) setState({ daf, lines: null }); });
    return () => { live = false; };
  }, [daf, enabled]);
  // undefined while the request is out, null when the page has no Tosafot.
  return enabled && state.daf === daf ? state.lines : undefined;
}

function HeRuns({ runs }) {
  return runs.map((r, i) => r.strong ? <strong key={i} className="vilna-strong">{r.text}</strong> : <React.Fragment key={i}>{r.text}</React.Fragment>);
}

// Marks English that MySugya corrected, in the study view and beside the Vilna page.
function CorrectedMark({ line }) {
  if (!line.enCorrection) return null;
  return (
    <span
      className="src-flag en-corrected"
      title={"Corrected by MySugya. " + line.enCorrection.reason + " Sefaria's English reads: " + stripHtml(line.enCorrection.sefariaEn)}
    >
      ✎ Corrected
    </span>
  );
}

// Marks English on which a review found a serious problem that no outside source
// has settled (TRACTATE_META.englishDoubts, computed by scripts/build.mjs).
function DoubtMark({ line }) {
  const list = typeof TRACTATE_META !== "undefined" && TRACTATE_META && TRACTATE_META.englishDoubts;
  if (!Array.isArray(list) || !list.includes(line.id)) return null;
  return (
    <span className="src-flag" data-english-doubt={line.id} title="Our automated checks question this translation and could not settle it. Rely on the Hebrew.">
      ⚠ Translation in doubt
    </span>
  );
}

function Line({ line, idx, showNekudot, showVilnaLines, showEnglish, boldLiteral, hasRashi, onRashiToggle, rashiActive, note, vilnaPlace }) {
  const tag = LINE_TAGS[line.kind] || LINE_TAGS.aside;
  const heRaw = stripHtml(line.he);
  const heText = showNekudot ? heRaw : stripNekudot(heRaw);
  const hasVilna = line.vilna_line != null;
  // Beside the English when it is shown, on its own row when it is hidden.
  const rashiBadge = hasRashi ? (
    <button
      type="button"
      className="rashi-badge"
      onClick={onRashiToggle}
      aria-pressed={rashiActive}
      title={rashiActive ? "Hide Rashi for this line" : "Show Rashi for this line"}
    >
      <span className="rashi-badge-he" lang="he" translate="no">רש״י</span> Rashi
    </button>
  ) : null;
  return (
    <div className="line" data-kind={line.kind} data-has-rashi={hasRashi ? "1" : "0"} data-gemara-line-id={line.id}>
      <span className="line-marker" aria-hidden="true"/>
      <div className="line-tag">
        <span>{tag.en}</span>
        <span className="tag-he" lang="he" translate="no">{tag.he}</span>
      </div>
      {hasVilna ? (
        <div className="line-he" lang="he" translate="no" dir="rtl">
          {heRowRuns(line.he, showNekudot).map((runs, i) => {
            const pl = vilnaPlace ? vilnaPlace.get(line.id + ":" + i) : null;
            const sized = pl && pl.w != null;
            return (
              <div key={i} className="vilna-row" data-vmode={sized ? pl.mode : undefined}>
                <span className="vilna-row-text" style={sized ? { "--vw": (pl.w / (pl.scale || 1)).toFixed(3), "--vs": (pl.scale || 1).toFixed(4) } : undefined}><HeRuns runs={runs}/></span>
                {showVilnaLines && (
                  <span className="vilna-row-num" title="Vilna column line">{line.vilna_line + i}</span>
                )}
              </div>
            );
          })}
        </div>
      ) : (
        <p className="line-he" lang="he" translate="no" dir="rtl">{heText}</p>
      )}
      {showEnglish !== false && (
        <p className="line-en">
          {note
            ? <span className="line-note">{note}</span>
            : <span dangerouslySetInnerHTML={{__html: boldLiteral !== false ? enHtml(line.en) : enHtml(line.en).replace(/<\/?b>/g, "")}}/>}
          <CorrectedMark line={line}/>
          <DoubtMark line={line}/>
          {line.flag && (
            <span className="src-flag" title={line.flag}>
              ⚠ Sources differ
            </span>
          )}
          {rashiBadge}
        </p>
      )}
      {showEnglish === false && rashiBadge && <p className="line-en">{rashiBadge}</p>}
    </div>
  );
}

// =============================================================================
// VILNA PAGE VIEW — the daf laid out as the printed page: the Gemara column
// in square letters with Rashi beside it in Rashi script, each row one
// printed line. English sits where the page prints Tosafot (out of scope).
// =============================================================================
function ViewSwitch({ pageView, onChange, allRashi, onAllRashi }) {
  return (
    <div className="view-controls">
    <div className="view-switch" role="group" aria-label="Page layout">
      <button type="button" className="view-switch-btn" aria-pressed={!pageView} onClick={() => onChange(false)}>Study view</button>
      <button type="button" className="view-switch-btn" aria-pressed={pageView} onClick={() => onChange(true)}>Vilna page</button>
    </div>
    {!pageView && (
      <button type="button" className="all-rashi-btn" aria-pressed={allRashi} onClick={() => onAllRashi(!allRashi)}>
        {allRashi ? "Hide all Rashi" : "Show all Rashi"}
      </button>
    )}
    </div>
  );
}

const PEREK_ORDINALS_HE = ["", "ראשון", "שני", "שלישי", "רביעי", "חמישי", "ששי", "שביעי", "שמיני", "תשיעי", "עשירי", "אחד עשר", "שנים עשר"];
const VP_COMM_SCALE = 0.8;   // commentary type size against the Gemara face
const VP_GEM_PITCH = 1.22;   // Gemara line pitch, em
const VP_COMM_PITCH = 1.055;  // commentary line pitch before fitting, em of the Gemara face
const VP_GAP = 0.9;          // gutter between columns, em
const VP_INITIAL_H = 3.4;    // the boxed opening word of a chapter

// Width of each Tosafot line in em of the commentary face. The large opening
// word and the heading are set in the square face at their own sizes.
function measureTosRowsEm(lines) {
  const plain = [], big = [], dh = [];
  lines.forEach(l => l.runs.forEach(r => (r[0] === "big" ? big : r[0] === "dh" ? dh : plain).push(r[1])));
  const wp = measureRowsEm(plain, cssFontVar("--ff-rashi", "serif"), 400);
  const wb = measureRowsEm(big, cssFontVar("--ff-hebrew", "serif"), 700);
  const wd = measureRowsEm(dh, cssFontVar("--ff-hebrew", "serif"), 700);
  if (!wp || !wb || !wd) return null;
  let ip = 0, ib = 0, id = 0;
  return lines.map(l => l.runs.reduce((sum, r) => sum + (r[0] === "big" ? wb[ib++] * 1.5 : r[0] === "dh" ? wd[id++] * 1.04 : wp[ip++]), 0));
}

// CSS for one placed line. Lengths are restated in the line's own em, which
// is the Gemara em times `fs` (the commentary size) times the line's `scale`.
function vpBoxStyle(b, innerProp, fs) {
  const f = fs * (b.scale || 1), e = v => (v / f).toFixed(3) + "em";
  const st = { top: e(b.y), [innerProp]: e(b.x0), width: e(b.x1 - b.x0), height: e(b.h), lineHeight: e(b.h) };
  if ((b.scale || 1) < 1) st.fontSize = b.scale.toFixed(4) + "em";
  return st;
}

function VilnaPage({ daf, perek, content, tweaks, setTweak, linkedRashiMap }) {
  const printWording = tweaks.printWording !== false;
  const printLines = useVilnaPrintLines(daf, printWording);
  const layout = useVilnaLayout(content.sugyot, tweaks.nekudot, printLines);
  const [sel, setSel] = useState(null);
  const enRef = useRef(null);
  useEffect(() => { setSel(null); }, [daf]);
  const fontsReady = useHebrewFontsReady();
  const amudB = /b$/.test(daf);
  const dafNum = parseInt(daf, 10);

  const segments = useMemo(() => {
    const out = [];
    (content.sugyot || []).forEach((s, si) => (s.lines || []).filter(Boolean).forEach(l => out.push({ line: l, sugya: s, sugyaIdx: si })));
    return out;
  }, [content.sugyot]);

  // Rashi rows: one per printed Rashi line, measured in Rashi script. An
  // authorized boundary entry declares no target and renders nowhere.
  const rashiEntries = useMemo(() => (content.rashiLines || []).filter(r => (r.linkedGemaraLineIds || []).length > 0), [content.rashiLines]);
  const rashiNat = useMemo(() => (fontsReady ? measureRowsEm(rashiEntries.map(r => r.he), cssFontVar("--ff-rashi", "serif"), 400) : null), [rashiEntries, fontsReady]);

  // Tosafot rows: one per printed Tosafot line, on the outer margin.
  const showTosafot = tweaks.tosafot !== false;
  const tosAll = useVilnaTosafot(daf, true);
  const hasTosLayer = !!(tosAll && tosAll.length > 0);
  // Hiding Tosafot leaves its place on the page empty: the page keeps its shape.
  const tosShown = useMemo(() => {
    const body = (tosAll || []).filter(l => !l.catchword), cw = (tosAll || []).find(l => l.catchword);
    return cw && body.length ? body.concat([cw]) : body;
  }, [tosAll]);
  const tosNat = useMemo(() => (fontsReady && tosShown.length ? measureTosRowsEm(tosShown) : null), [tosShown, fontsReady]);

  const rows = layout.rows;
  const lastRowN = rows.length ? rows[rows.length - 1].n : null;
  const isInitial = r => r.n === 1 && !r.justify && r.pieces.length === 1 && r.pieces[0].runs.every(x => x.strong);

  // The page: every printed line placed as a box (see vilnaPageGeometry).
  const geo = useMemo(() => {
    if (!layout.measured || !rashiNat || !rows.length || rows.some(r => r.natural == null)) return null;
    if (tosShown.length && !tosNat) return null;
    try {
      const g = vilnaPageGeometry(
        rows.map(r => r.natural),
        rashiNat.map(w => w * VP_COMM_SCALE),
        (tosNat || []).map(w => w * VP_COMM_SCALE),
        { gap: VP_GAP, pg: VP_GEM_PITCH, pc: VP_COMM_PITCH, colStretch: 1.1, initial: isInitial(rows[0]), initialH: VP_INITIAL_H });
      return Number.isFinite(g.P) && Number.isFinite(g.H) && g.P > 0 ? g : null;
    } catch (e) { return null; }
  }, [layout, rashiNat, tosNat, tosShown]);
  // Without Tosafot the print runs Rashi down both margins: the rows past
  // the split are placed on the outer side.
  const rashiBoxes = geo ? (geo.split ? geo.rashi.concat(geo.tos) : geo.rashi) : null;
  const tosBoxes = geo && !geo.split ? geo.tos : null;

  const select = (lineId) => {
    if (!lineId) return;
    setSel(cur => cur === lineId ? null : lineId);
    const box = enRef.current;
    const target = box && box.querySelector('[data-en-for="' + lineId + '"]');
    if (box && target && box.scrollHeight > box.clientHeight) box.scrollTop = target.offsetTop - box.offsetTop - 8;
  };
  const selRashi = sel ? (linkedRashiMap?.get(sel) || []) : [];
  const selRashiIds = new Set(selRashi.map(r => r.id));
  // Page width in em of the Gemara face, so the whole page scales to fit a
  // narrow screen the way a page image would.
  const pageEm = geo ? geo.P + 3.4 : null;
  const innerProp = amudB ? "left" : "right";

  const gemRow = (r, i) => {
    const b = geo ? geo.gem[i] : null;
    const wide = b ? (b.x0 === 0 ? (b.x1 >= geo.P - 0.01 ? "full" : "inner") : b.x1 >= geo.P - 0.01 ? "outer" : null) : null;
    return (
      <div key={r.n} className="vp-row" data-justify={(b ? b.justify : r.justify) ? "1" : "0"} data-vilna-row={r.n}
        data-initial={isInitial(r) ? "1" : undefined}
        data-catchword={r.n === lastRowN && !r.justify && r.n > 1 ? "1" : undefined}
        data-full={wide === "full" ? "1" : undefined}
        data-wide={wide || undefined}
        style={b ? vpBoxStyle(b, innerProp, 1) : undefined}>
        {r.pieces.map((p, pi) => (
          <React.Fragment key={p.lineId + ":" + p.rowIdx}>
            {pi > 0 ? " " : null}
            <span className={"vp-piece" + (sel === p.lineId ? " is-sel" : "")} data-gemara-line-id={p.lineId} onClick={() => select(p.lineId)}>
              <HeRuns runs={p.runs}/>
            </span>
          </React.Fragment>
        ))}
        {tweaks.vilnaLines && <span className="vp-num" aria-hidden="true">{r.n}</span>}
      </div>
    );
  };

  return (
    <section className="vpage-wrap" data-amud={amudB ? "b" : "a"} data-testid="vilna-page">
      <div className="vpage" lang="he" translate="no" dir="rtl" data-shaped={geo && tosAll !== undefined && (!printWording || printLines) ? "1" : "0"} style={pageEm ? { "--vp-em": pageEm.toFixed(2) } : undefined}>
        <div className="vp-head">
          <span className="vp-head-daf">{hebrewNum(dafNum)}</span>
          <span className="vp-head-title">
            {stripNekudot(perek.name_he || "")}<i/>פרק {PEREK_ORDINALS_HE[perek.n] || perek.n}<i/>{stripNekudot(TRACTATE_META.title_he || "")}
          </span>
          <span className="vp-head-amud">{amudB ? "ע״ב" : "ע״א"}</span>
        </div>
        <div className="vp-wording" dir="ltr" lang="en" role="group" aria-label="Gemara wording" data-print-ready={printLines ? "1" : "0"}>
          <button type="button" aria-pressed={printWording} onClick={() => setTweak("printWording", true)}>Print wording</button>
          <button type="button" aria-pressed={!printWording} onClick={() => setTweak("printWording", false)}>Vocalized</button>
          {hasTosLayer && (
            <button type="button" className="vp-tos-toggle" aria-pressed={showTosafot} onClick={() => setTweak("tosafot", !showTosafot)}>Tosafot</button>
          )}
        </div>
        <div className="vp-body" data-geo={geo ? "1" : "0"} style={geo ? { width: geo.P.toFixed(3) + "em", height: geo.H.toFixed(3) + "em" } : undefined}>
          <div className="vp-rashi">
            {rashiEntries.map((r, i) => {
              const b = rashiBoxes ? rashiBoxes[i] : null;
              const outer = !!(geo && geo.split && i >= geo.split);
              return (
                <div key={r.id}
                  className={"vp-rashi-row" + (selRashiIds.has(r.id) ? " is-linked" : "")}
                  data-justify={b && b.justify ? "1" : "0"}
                  data-lead={b && b.kind === "lead" ? "1" : undefined}
                  data-slot={b ? b.slotId : undefined}
                  data-side={outer ? "outer" : "inner"}
                  data-vp-rashi-id={r.id}
                  style={b ? vpBoxStyle(b, innerProp, VP_COMM_SCALE) : undefined}
                  onClick={() => select(r.linkedGemaraLineIds[0])}
                >{r.he}</div>
              );
            })}
          </div>
          {showTosafot && tosBoxes && tosShown.length > 0 && (
            <div className="vp-tos" data-testid="vilna-tosafot">
              {tosShown.map((l, i) => {
                const b = tosBoxes[i];
                if (l.catchword) return <div key={i} className="vp-tos-row vp-tos-catch" data-catchword="1" style={vpBoxStyle(b, innerProp, VP_COMM_SCALE)}>{l.runs.map(r => r[1]).join("")}</div>;
                return (
                  <div key={i} className="vp-tos-row" data-justify={b.justify ? "1" : "0"} data-lead={b.kind === "lead" ? "1" : undefined}
                    data-slot={b.slotId} data-start={l.start ? "1" : undefined} data-vp-tos-row={i + 1}
                    style={vpBoxStyle(b, innerProp, VP_COMM_SCALE)}>
                    {l.runs.map((r, ri) => r[0] ? <span key={ri} className={"vp-tos-" + r[0]}>{r[1]}</span> : <React.Fragment key={ri}>{r[1]}</React.Fragment>)}
                  </div>
                );
              })}
            </div>
          )}
          {rows.map(gemRow)}
        </div>
      </div>

      <aside className="vpage-en" ref={enRef} aria-label="English translation">
        <p className="vpage-en-hint">Tap any Hebrew line to find its English and its Rashi.</p>
        {segments.map(({ line, sugya, sugyaIdx }, i) => {
          const newSugya = i === 0 || segments[i - 1].sugyaIdx !== sugyaIdx;
          const isSel = sel === line.id;
          const note = untranslatedLineNote(line, i === segments.length - 1);
          return (
            <React.Fragment key={line.id}>
              {newSugya && <h4 className="vpage-en-sugya">{String(sugyaIdx + 1).padStart(2, "0")} · {sugya.display?.title || "Sugya " + (sugyaIdx + 1)}</h4>}
              <div className={"vpage-en-seg" + (isSel ? " is-sel" : "")} data-en-for={line.id} onClick={() => select(line.id)}>
                {tweaks.vilnaLines && line.vilna_line != null && <span className="vpage-en-num">{line.vilna_line}</span>}
                {note
                  ? <span className="line-note">{note}</span>
                  : <span dangerouslySetInnerHTML={{__html: tweaks.boldLiteral !== false ? enHtml(line.en) : enHtml(line.en).replace(/<\/?b>/g, "")}}/>}
                <CorrectedMark line={line}/>
                <DoubtMark line={line}/>
                {isSel && selRashi.length > 0 && (
                  <div className="vpage-en-rashi" onClick={e => e.stopPropagation()}>
                    <p className="vpage-en-rashi-label">Rashi on this passage</p>
                    {selRashi.map(r => (
                      <div key={r.id} className="vpage-en-rashi-item">
                        <p className="vpage-en-rashi-he" lang="he" translate="no" dir="rtl">{r.he}</p>
                        {r.en && <p className="vpage-en-rashi-en"><span dangerouslySetInnerHTML={{__html: enHtml(r.en)}}/></p>}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </React.Fragment>
          );
        })}
      </aside>
    </section>
  );
}

function stripNekudot(s) {
  if (!s) return s;
  return s.replace(/[\u0591-\u05C7]/g, "");
}

function stripHtml(s) { return String(s || "").replace(/<[^>]+>/g, ""); }

// =============================================================================
// SEFARIA REFERENCE LINKER
// =============================================================================
const BOOK_MAP = {
  // Torah
  "Genesis": "Genesis", "Gen.": "Genesis",
  "Exodus": "Exodus", "Ex.": "Exodus", "Exod.": "Exodus",
  "Leviticus": "Leviticus", "Lev.": "Leviticus",
  "Numbers": "Numbers", "Num.": "Numbers",
  "Deuteronomy": "Deuteronomy", "Deut.": "Deuteronomy",
  // Nevi'im
  "Joshua": "Joshua", "Judges": "Judges",
  "I Samuel": "I_Samuel", "II Samuel": "II_Samuel",
  "I Kings": "I_Kings", "II Kings": "II_Kings",
  "Isaiah": "Isaiah", "Jeremiah": "Jeremiah", "Ezekiel": "Ezekiel",
  "Hosea": "Hosea", "Joel": "Joel", "Amos": "Amos",
  "Obadiah": "Obadiah", "Jonah": "Jonah", "Micah": "Micah",
  "Nahum": "Nahum", "Habakkuk": "Habakkuk", "Zephaniah": "Zephaniah",
  "Haggai": "Haggai", "Zechariah": "Zechariah", "Malachi": "Malachi",
  // Ketuvim
  "Psalms": "Psalms", "Ps.": "Psalms",
  "Proverbs": "Proverbs", "Prov.": "Proverbs",
  "Job": "Job",
  "Song of Songs": "Song_of_Songs",
  "Ruth": "Ruth",
  "Lamentations": "Lamentations", "Lam.": "Lamentations",
  "Ecclesiastes": "Ecclesiastes", "Eccl.": "Ecclesiastes",
  "Esther": "Esther", "Daniel": "Daniel",
  "Ezra": "Ezra", "Nehemiah": "Nehemiah",
  "I Chronicles": "I_Chronicles", "II Chronicles": "II_Chronicles",
};

// Sort longest-first so multi-word names match before their prefixes
const _bookKeys = Object.keys(BOOK_MAP).sort((a, b) => b.length - a.length);
const _reStr = `(${_bookKeys.map(k => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})\\s+(\\d+):(\\d+)`;
const BOOK_RE = new RegExp(_reStr, "g");

function linkifyEn(raw) {
  if (!raw) return "";
  // Split on HTML tags; keep <b>, <i>, <em>, <strong> (normalize strong->b);
  // linkify Bible refs in text nodes; strip all other tags.
  const parts = raw.split(/(<[^>]+>)/);
  let result = "";
  for (const part of parts) {
    if (part.startsWith("<")) {
      // Keep only the bare tag: attributes (onclick, style, ...) are never
      // passed through to innerHTML (pipeline review 2026-12-11).
      const keep = /^<(\/?)(b|i|em)\b/i.exec(part);
      if (keep)                           { result += `<${keep[1]}${keep[2].toLowerCase()}>`; continue; }
      if (/^<strong\b/i.test(part))       { result += "<b>"; continue; }
      if (/^<\/strong>/i.test(part))      { result += "</b>"; continue; }
      // A line break in Sefaria's English separates two sentences; keep a space
      // so they do not run together ("inauguration.Rav Mesharsheya").
      if (/^<br\b/i.test(part))           { result += " "; continue; }
      // strip other tags
    } else {
      BOOK_RE.lastIndex = 0;
      let last = 0, m;
      while ((m = BOOK_RE.exec(part)) !== null) {
        result += escHtml(part.slice(last, m.index));
        const url = `https://www.sefaria.org/${BOOK_MAP[m[1]]}.${m[2]}.${m[3]}`;
        result += `<a href="${url}" target="_blank" rel="noreferrer">${escHtml(m[0])}</a>`;
        last = m.index + m[0].length;
      }
      result += escHtml(part.slice(last));
    }
  }
  return result;
}

function escHtml(s) {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

// Owner-approved corrections to Sefaria's English for single Gemara lines
// (TRACTATE_META.enCorrections, built from modules/<id>/assets/en_corrections.json).
// Applied when a daf loads, before it is shown, so every view shows the corrected
// English. The line keeps Sefaria's wording in enCorrection for the marker.
// A correction applies only while the line still carries the exact Sefaria
// text it was written against.
function applyEnCorrections(content, corr) {
  if (!corr || typeof corr !== "object") return;
  for (const sugya of (content.sugyot || [])) {
    for (const line of (sugya.lines || [])) {
      const c = line && Object.prototype.hasOwnProperty.call(corr, line.id) ? corr[line.id] : null;
      if (c && typeof c.en === "string" && line.en === c.sefariaEn) {
        line.enCorrection = { sefariaEn: c.sefariaEn, reason: c.reason || "" };
        line.en = c.en;
      }
    }
  }
}

// Rulings a source-first audit found unsupported by the sugya's own lines
// (TRACTATE_META.rulingHolds, built from modules/<id>/assets/ruling_holds.json).
// A held sugya shows no "Bottom line" until its daf's certification rewrites
// the field. The build lists a sugya only while its finalRuling is still the
// exact audited text, so this can only hide a ruling, never add or change one.
function shownFinalRuling(sugya) {
  const holds = TRACTATE_META && TRACTATE_META.rulingHolds;
  if (Array.isArray(holds) && sugya && holds.indexOf(sugya.id) !== -1) return "";
  return sugya ? sugya.finalRuling : "";
}

// Linked English, by its stored text.
const EN_CACHE = new Map();
function enHtml(s) {
  if (!EN_CACHE.has(s)) EN_CACHE.set(s, linkifyEn(s));
  return EN_CACHE.get(s);
}

// =============================================================================
// SHARE BUTTON
// =============================================================================
function ShareButton({ sugya, title }) {
  const [copied, setCopied] = useState(false);
  const share = () => {
    const daf = sugya.daf || sugya.id.replace(/-\d+$/, "");
    const params = new URLSearchParams({ module: TRACTATE_META.id, daf });
    const baseUrl = window.location.origin + window.location.pathname;
    const url = `${baseUrl}?${params.toString()}#${sugya.id}`;
    if (navigator.share) {
      navigator.share({ title, url }).catch(() => {});
    } else if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(() => {
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
      }).catch(() => {});
    }
  };
  return (
    <button className={"share-btn" + (copied ? " copied" : "")} onClick={share}
      title="Copy link to this sugya" aria-label="Share">
      {copied ? "✓ Copied" : "⇧ Share"}
    </button>
  );
}

// =============================================================================
// LEARNING LAYER COMPONENTS (v1.0 schema fields)
// =============================================================================
// Schema values that are slugs or snake_case ids ("legal_principle",
// "kohen-gadol") read as plain words on screen. Display only: the stored
// value is never changed, and a value that is already a label passes through.
function humanizeSlug(v) {
  return String(v == null ? "" : v).replace(/[_-]+/g, " ").replace(/\s+/g, " ").trim();
}

const DIFFICULTY_LABELS = { intro: "Intro", intermediate: "Intermediate", advanced: "Advanced" };

// Line lookup for source references. Built once per module from the loaded
// data: line id -> { daf, vilnaStart }, and Sefaria segment ref -> line id.
let LINE_INDEX = null;
function lineIndex() {
  if (LINE_INDEX) return LINE_INDEX;
  const byId = new Map();
  const bySefariaRef = new Map();
  const add = (id, daf, vilnaStart, sefariaRef) => {
    byId.set(id, { daf, vilnaStart });
    if (sefariaRef && !bySefariaRef.has(sefariaRef)) bySefariaRef.set(sefariaRef, id);
  };
  if (DAF_PARTS) {
    for (const [dafId, d] of Object.entries(DAF_PARTS.dapim)) for (const [id, vl, ref] of d.lines) add(id, dafId, vl, ref);
  } else {
    for (const [dafId, c] of Object.entries(DAF_CONTENT)) {
      for (const s of (c.sugyot || [])) for (const l of (s.lines || [])) if (l && l.id) add(l.id, s.daf || dafId, l.vilna_line, l.sefaria_ref);
    }
  }
  LINE_INDEX = { byId, bySefariaRef };
  return LINE_INDEX;
}

// Normalizes one sourceRefs entry (all three legal shapes in
// shared/schema_map.js) to { key, label, note, lineId, daf } or null.
// Nothing is invented: a ref that names no resolvable line still shows its
// own text, it just is not clickable.
function resolveSourceRef(ref, currentDaf) {
  const idx = lineIndex();
  if (typeof ref === "string") {
    const text = ref.trim();
    if (!text) return null;
    const lineId = idx.bySefariaRef.get(text) || null;
    const hit = lineId ? idx.byId.get(lineId) : null;
    return { key: "s:" + text, label: text.replace(/\./g, " ").replace(/ (\d+)$/, ":$1"), note: "", lineId, daf: hit ? hit.daf : null, vilnaLine: null };
  }
  if (!ref || typeof ref !== "object") return null;
  if (ref.refType === "crossDaf") {
    if (!ref.targetDaf) return null;
    const n = ref.targetVilnaLine;
    return {
      key: "x:" + ref.targetDaf + ":" + (ref.targetLineId || "") + ":" + (n == null ? "" : n),
      label: TRACTATE_META.title + " " + ref.targetDaf + (n == null ? "" : ", line " + n),
      note: typeof ref.note === "string" ? ref.note.trim() : "",
      lineId: ref.targetLineId || null, daf: ref.targetDaf, vilnaLine: n == null ? null : n,
    };
  }
  if (!ref.lineId && ref.vilnaLine == null) return null;
  const hit = ref.lineId ? idx.byId.get(ref.lineId) : null;
  return {
    key: "l:" + (ref.lineId || "") + ":" + (ref.vilnaLine == null ? "" : ref.vilnaLine),
    label: ref.vilnaLine == null ? "Source line" : "Line " + ref.vilnaLine,
    note: typeof ref.note === "string" ? ref.note.trim() : "",
    // A lineId that names no line in the loaded data is shown as plain text,
    // never as a link that goes nowhere.
    lineId: hit ? ref.lineId : null, daf: hit ? hit.daf : currentDaf, vilnaLine: ref.vilnaLine == null ? null : ref.vilnaLine,
  };
}

// Scroll the reader to a Gemara line on this page and flash it briefly.
// Touches no layout: it only toggles a transient class on the line.
function jumpToLine(lineId, vilnaLine) {
  if (!lineId) return;
  let target = null;
  for (const el of document.querySelectorAll("[data-gemara-line-id]")) {
    if (el.getAttribute("data-gemara-line-id") === lineId) { target = el; break; }
  }
  if (!target) return;
  const hit = lineIndex().byId.get(lineId);
  const rows = target.querySelectorAll(".vilna-row");
  const rowIdx = hit && vilnaLine != null && hit.vilnaStart != null ? vilnaLine - hit.vilnaStart : -1;
  const row = rowIdx >= 0 && rowIdx < rows.length ? rows[rowIdx] : null;
  (row || target).scrollIntoView({ behavior: "smooth", block: "center" });
  target.classList.add("line-ref-flash");
  setTimeout(() => target.classList.remove("line-ref-flash"), 2200);
}

// "Source" links under an argument step or quiz question: which Gemara line
// the statement rests on (sourceRefs). Same-page refs jump to the line;
// refs to another daf open that daf.
function SourceRefs({ refs, currentDaf, field }) {
  if (!Array.isArray(refs) || !refs.length) return null;
  const seen = new Set();
  const items = [];
  for (const r of refs) {
    const item = resolveSourceRef(r, currentDaf);
    if (!item || seen.has(item.key + "|" + item.note)) continue;
    seen.add(item.key + "|" + item.note);
    items.push(item);
  }
  if (!items.length) return null;
  return (
    <span className="src-refs" data-field={field}>
      <span className="src-refs-label">Source</span>
      {items.map(item => {
        const samePage = item.lineId && item.daf === currentDaf;
        const otherPage = item.daf && item.daf !== currentDaf;
        return (
          <span key={item.key + "|" + item.note} className="src-ref">
            {samePage ? (
              <button type="button" className="src-ref-link" data-ref-line-id={item.lineId} onClick={() => jumpToLine(item.lineId, item.vilnaLine)}
                title="Go to this line on the page">{item.label}</button>
            ) : otherPage ? (
              <a className="src-ref-link" href={"?module=" + encodeURIComponent(TRACTATE_META.id) + "&daf=" + encodeURIComponent(item.daf)}>{item.label}</a>
            ) : (
              <span className="src-ref-text">{item.label}</span>
            )}
            {item.note && <span className="src-ref-note">{item.note}</span>}
          </span>
        );
      })}
    </span>
  );
}

function ArgumentFlowPanel({ steps, hideLabel = false, currentDaf }) {
  if (!steps || !steps.length) return null;
  return (
    <div className="learn-panel learn-args">
      {!hideLabel && <span className="learn-label">Argument flow</span>}
      <ol className="arg-steps">
        {steps.map((step, i) => (
          <li key={step.id + ":" + i} className={"arg-step arg-step--" + step.type} data-step-id={step.id}>
            <span className="arg-num" aria-hidden="true">{i + 1}</span>
            <span className="arg-type">{step.type}</span>
            {step.label && <strong className="arg-label">{step.label}</strong>}
            {step.speaker && <em className="arg-speaker">{step.speaker}</em>}
            <span className="arg-text">{step.text}</span>
            <SourceRefs refs={step.sourceRefs} currentDaf={currentDaf} field="argumentFlow.sourceRefs" />
          </li>
        ))}
      </ol>
    </div>
  );
}

// Sugyot missing display.title (see hasCanonicalLearning below) still have
// display.whats or learning.summary. Derive a short heading from whichever
// is present instead of rendering an empty <h3>. Truncates at a word
// boundary near 80 characters; this is a label derived from existing data,
// never invented text.
function deriveFallbackTitle(display, learning) {
  const source = (display && display.whats) || (learning && learning.summary) || (display && display.hint) || "";
  const trimmed = source.trim();
  if (!trimmed) return "Untitled sugya";
  const LIMIT = 80;
  if (trimmed.length <= LIMIT) return trimmed;
  const cut = trimmed.slice(0, LIMIT);
  const lastSpace = cut.lastIndexOf(" ");
  const snippet = lastSpace > 40 ? cut.slice(0, lastSpace) : cut;
  return snippet.trim() + "...";
}

// alternateAngles entries are either a plain string or { angle, text } (the
// legacy keys desc/description hold the same text). Returns { angle, text }.
function normalizeAngles(list) {
  const out = [];
  for (const a of (Array.isArray(list) ? list : [])) {
    if (typeof a === "string") { if (a.trim()) out.push({ angle: "", text: a.trim() }); continue; }
    if (!a || typeof a !== "object") continue;
    const text = [a.text, a.desc, a.description].find(v => typeof v === "string" && v.trim());
    const angle = typeof a.angle === "string" ? a.angle.trim() : "";
    if (text || angle) out.push({ angle, text: text ? text.trim() : "" });
  }
  return out;
}

// Sugyot enriched before the canonical display/learning schema landed (see
// shared/schema_map.js) carry only learning.ahaMoment, learning.memoryAnchor,
// learning.summary, and learning.openQuestion, never learnerQuestion/coreTension/
// takeaway. hasCanonicalCore distinguishes the two shapes so the study panel
// can show real legacy content under honest labels instead of going blank.
function hasCanonicalLearning(learning) {
  return !!learning && (!!learning.learnerQuestion || !!(learning.takeaway && learning.takeaway.text));
}

function sugyaHref(r) {
  return "?module=" + encodeURIComponent(TRACTATE_META.id) + "&daf=" + encodeURIComponent(r.daf) + "#" + encodeURIComponent(r.id);
}

// AT A GLANCE: the few fields a learner needs before reading the source.
// Prerequisites, the short summary, the question, the takeaway and the
// bottom line (only when it passed the ruling audit, see shownFinalRuling).
// The image of a sugya, when the build lists one (TRACTATE_META.sugyaImages,
// from modules/<id>/assets/images/images.json: approved images only).
function sugyaImage(sugyaId) {
  const all = typeof TRACTATE_META !== "undefined" && TRACTATE_META && TRACTATE_META.sugyaImages;
  const img = all && Object.prototype.hasOwnProperty.call(all, sugyaId) ? all[sugyaId] : null;
  if (!img || !/^[a-z0-9-]+\.(webp|png|jpg)$/.test(img.file || "")) return null;
  return { ...img, src: "modules/" + TRACTATE_META.id + "/assets/images/" + img.file + (img.v ? "?v=" + encodeURIComponent(img.v) : "") };
}

function SugyaImage({ image }) {
  const [open, setOpen] = useState(false);
  const [failed, setFailed] = useState(false);
  const dialogRef = useRef(null);
  useEffect(() => {
    const d = dialogRef.current;
    if (open && d && !d.open) d.showModal();
  }, [open]);
  if (failed) return null;
  return (
    <figure className="sugya-figure">
      <button type="button" className="sugya-figure-open" onClick={() => setOpen(true)} aria-label={"Enlarge image: " + image.alt}>
        <img src={image.src} alt={image.alt} width={image.width} height={image.height}
          loading="lazy" decoding="async" onError={() => setFailed(true)}/>
        <span className="sugya-figure-hint" aria-hidden="true">Tap to enlarge</span>
      </button>
      {open && (
        <dialog ref={dialogRef} className="sugya-lightbox" onClose={() => setOpen(false)} onClick={() => dialogRef.current?.close()}>
          <img src={image.src} alt={image.alt}/>
          <button type="button" className="sugya-lightbox-close" autoFocus aria-label="Close image">×</button>
        </dialog>
      )}
    </figure>
  );
}

// What the reader meets before the text: the question alone. Everything else
// about the sugya folds into one line, so the Gemara starts soon after the title.
function SugyaOverview({ sugya, oneLine, topicTags }) {
  const learning = sugya.learning || {};
  const display = sugya.display || {};
  const shortSummary = typeof display.shortSummary === "string" ? display.shortSummary.trim() : "";
  const prereqs = (Array.isArray(sugya.prerequisiteKnowledge) ? sugya.prerequisiteKnowledge : []).filter(p => typeof p === "string" && p.trim());
  const learnFirst = resolveRelatedSugyot(sugya.requiresUnderstanding, sugya.id);
  const { learnerQuestion, takeaway } = learning;
  const hasTakeaway = !!(takeaway && takeaway.text);
  const ruling = (shownFinalRuling(sugya) || "").trim();
  const parts = [
    (prereqs.length > 0 || learnFirst.length > 0) && "background",
    (oneLine || shortSummary) && "summary",
    hasTakeaway && "takeaway",
    ruling && "bottom line",
    topicTags.length > 0 && "topics",
  ].filter(Boolean);
  if (!learnerQuestion && !parts.length) return null;
  const foldLabel = parts.join(", ");
  return (
    <section className="sg-overview" aria-label="At a glance">
      {learnerQuestion && (
        <div className="sg-question">
          <span className="learn-label">The question</span>
          <p className="learn-q">{learnerQuestion}</p>
        </div>
      )}
      {parts.length > 0 && (
        <details className="sg-more">
          <summary>{foldLabel.charAt(0).toUpperCase() + foldLabel.slice(1)}</summary>
          <div className="sg-more-body">
            {(prereqs.length > 0 || learnFirst.length > 0) && (
              <div className="sg-prereq learn-prereq">
                <span className="learn-label">Before you start</span>
                {prereqs.length > 0 && (
                  <ul className="learn-list" data-field="prerequisiteKnowledge">
                    {prereqs.map((p, i) => <li key={i}>{p}</li>)}
                  </ul>
                )}
                {learnFirst.length > 0 && (
                  <ul className="learn-list learn-first" data-field="requiresUnderstanding">
                    {learnFirst.map(r => (
                      <li key={r.id}>
                        <span className="learn-first-lead">Learn first: </span>
                        <a data-sugya-id={r.id} href={sugyaHref(r)}>
                          <span className="related-daf">{TRACTATE_META.title} {r.daf}</span> {r.title}
                        </a>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}
            {oneLine && <p className="sugya-one-line">{oneLine}</p>}
            {shortSummary && (
              <div className="sg-lead">
                <span className="learn-label">In short</span>
                <p data-field="display.shortSummary">{shortSummary}</p>
              </div>
            )}
            {hasTakeaway && (
              <div className="sg-card learn-takeaway">
                <span className="learn-label">
                  Takeaway
                  {takeaway.type && <span className="learn-kind" data-field="learning.takeaway.type" data-value={takeaway.type}>{humanizeSlug(takeaway.type)}</span>}
                </span>
                <p>{takeaway.text}</p>
              </div>
            )}
            {ruling && (
              <div className="learn-ruling sg-ruling">
                <span className="learn-label">Bottom line</span>
                <p>{ruling}</p>
              </div>
            )}
            {topicTags.length > 0 && (
              <ul className="sugya-tags" data-field="topicTags" aria-label="Topics">
                {topicTags.map(t => <li key={t} className="sugya-tag" data-value={t}>{humanizeSlug(t)}</li>)}
              </ul>
            )}
          </div>
        </details>
      )}
    </section>
  );
}

function StudyBlock({ label, className, children, field }) {
  return (
    <div className={"sg-block" + (className ? " " + className : "")} data-field={field}>
      <span className="learn-label">{label}</span>
      {children}
    </div>
  );
}

// STUDY PANEL: everything else, grouped by what the learner is doing, one
// tab at a time ("Show all" stacks them). Every panel stays in the DOM and
// only the active ones are displayed, so links and tests can reach them.
function StudyPanel({ sugya, title }) {
  const learning = sugya.learning || {};
  const display = sugya.display || {};
  const [tab, setTab] = useState("explain");
  const rootRef = useRef(null);

  const whats = display.whats || sugya.whats;
  const hint = display.hint || sugya.hint;
  const { coreTension, coreMove, resolution, ahaMoment, learningBlocker, memoryAnchor, reasoningPattern, summary, openQuestion } = learning;
  const canonical = hasCanonicalLearning(sugya.learning);
  const pattern = reasoningPattern && typeof reasoningPattern === "object" && (reasoningPattern.id || reasoningPattern.notes) ? reasoningPattern : null;
  const angles = normalizeAngles(sugya.alternateAngles).concat(normalizeAngles(learning.alternateAngles));
  const steps = Array.isArray(sugya.argumentFlow) ? sugya.argumentFlow : [];
  const stepById = new Map(steps.map((st, i) => [st.id, { n: i + 1, label: st.label }]));
  const mistakes = (sugya.misconceptions || []).filter(m => m && m.misconception && m.correction);
  const quizItems = (sugya.quizSeeds || []).filter(q => q.question && q.answer);
  const scenes = (sugya.visualizableElements || []).filter(v => v.item || v.description);
  const related = resolveRelatedSugyot(sugya.relatedSugyot, sugya.id);
  const nusach = sugya.nusach && typeof sugya.nusach === "object" ? Object.entries(sugya.nusach).filter(([, v]) => typeof v === "string" && v.trim()) : [];
  const legacySummary = !canonical && summary;
  const legacyOpen = !canonical && openQuestion;
  const flow = [["Core tension", coreTension, null], ["Key move", coreMove, "learning.coreMove"], ["Resolution", resolution, "learning.resolution"]].filter(f => f[1]);

  const tabs = [
    { id: "explain", label: "Explain", has: !!whats || flow.length > 0 || !!ahaMoment || !!memoryAnchor || !!pattern || angles.length > 0 || !!legacySummary || !!legacyOpen },
    { id: "steps", label: "Argument", count: steps.length },
    { id: "mistakes", label: "Mistakes", count: mistakes.length + (learningBlocker ? 1 : 0) },
    { id: "quiz", label: "Quiz", count: quizItems.length, has: !!hint },
    { id: "visuals", label: "Visuals", count: scenes.length },
    { id: "related", label: "See also", count: related.length, has: nusach.length > 0 },
  ].filter(t => t.has || t.count > 0);
  if (!tabs.length) return null;
  const active = tab === "all" || tabs.some(t => t.id === tab) ? tab : tabs[0].id;
  const shown = id => active === "all" || active === id;

  const goToStep = id => {
    setTab(cur => (cur === "all" ? cur : "steps"));
    requestAnimationFrame(() => {
      const el = rootRef.current && rootRef.current.querySelector('.arg-step[data-step-id="' + (window.CSS && CSS.escape ? CSS.escape(id) : id) + '"]');
      if (!el) return;
      el.scrollIntoView({ behavior: "smooth", block: "center" });
      el.classList.remove("line-ref-flash");
      void el.offsetWidth;
      el.classList.add("line-ref-flash");
    });
  };

  return (
    <section ref={rootRef} className={"sg-study learn-panel" + (canonical ? "" : " learn-panel-fallback")} data-active-tab={active} aria-label={"Study notes: " + title}>
      <div className="sg-tabs" role="group" aria-label="Study this sugya">
        {tabs.map(t => (
          <button key={t.id} type="button" className={"sg-tab" + (active === t.id ? " is-active" : "")}
            data-tab={t.id} aria-pressed={active === t.id} onClick={() => setTab(t.id)}>
            <span className="sg-tab-label">{t.label}</span>
            {t.count > 0 && <span className="sg-tab-count" aria-label={"(" + t.count + ")"}>{t.count}</span>}
          </button>
        ))}
        {tabs.length > 1 && (
          <button type="button" className={"sg-tab sg-tab-all" + (active === "all" ? " is-active" : "")}
            data-tab="all" aria-pressed={active === "all"} onClick={() => setTab(active === "all" ? tabs[0].id : "all")}>
            {active === "all" ? "Show one" : "Show all"}
          </button>
        )}
      </div>

      {tabs.some(t => t.id === "explain") && (
        <div className="sg-panel sg-panel-explain" data-panel="explain" hidden={!shown("explain")}>
          {active === "all" && <h4 className="sg-panel-title">Explain</h4>}
          {whats && (
            <StudyBlock label="What's happening" className="sg-whats">
              <p>{whats}</p>
            </StudyBlock>
          )}
          {flow.length > 0 && (
            <ol className="sg-flow" aria-label="How the sugya moves">
              {flow.map(([label, text, field]) => (
                <li key={label} className="sg-flow-step">
                  <span className="learn-label">{label}</span>
                  <p data-field={field || undefined}>{text}</p>
                </li>
              ))}
            </ol>
          )}
          {(ahaMoment || memoryAnchor) && (
            <div className="sg-callouts">
              {ahaMoment && (
                <StudyBlock label="Aha moment" className="sg-callout sg-callout-aha">
                  <p className="learn-aha">{ahaMoment}</p>
                </StudyBlock>
              )}
              {memoryAnchor && (
                <StudyBlock label="Memory anchor" className="sg-callout sg-callout-anchor">
                  <p>{memoryAnchor}</p>
                </StudyBlock>
              )}
            </div>
          )}
          {pattern && (
            <div className="sg-block learn-pattern" data-field="learning.reasoningPattern">
              <span className="learn-label">
                Reasoning pattern
                {pattern.category && <span className="learn-kind" data-part="category" data-value={pattern.category}>{humanizeSlug(pattern.category)}</span>}
              </span>
              <p>
                {pattern.id && <strong className="learn-pattern-name" data-part="id" data-value={pattern.id}>{humanizeSlug(pattern.id)}</strong>}
                {pattern.id && pattern.notes ? ". " : ""}
                {pattern.notes && <span data-part="notes">{pattern.notes}</span>}
              </p>
            </div>
          )}
          {angles.length > 0 && (
            <div className="sg-block learn-angles" data-field="alternateAngles">
              <span className="learn-label">{angles.length === 1 ? "Another angle" : "Other angles"}</span>
              <ul className="learn-list">
                {angles.map((a, i) => (
                  <li key={i}>
                    {a.angle && <strong className="learn-angle-name">{a.angle}</strong>}
                    {a.angle && a.text ? ": " : ""}
                    {a.text && <span className="learn-angle-text">{a.text}</span>}
                  </li>
                ))}
              </ul>
            </div>
          )}
          {legacySummary && <StudyBlock label="Summary"><p>{summary}</p></StudyBlock>}
          {legacyOpen && <StudyBlock label="Open question"><p>{openQuestion}</p></StudyBlock>}
        </div>
      )}

      {steps.length > 0 && (
        <div className="sg-panel sg-panel-steps" data-panel="steps" hidden={!shown("steps")}>
          {active === "all" && <h4 className="sg-panel-title">Argument, step by step</h4>}
          <ArgumentFlowPanel steps={steps} hideLabel currentDaf={sugya.daf} />
        </div>
      )}

      {(mistakes.length > 0 || learningBlocker) && (
        <div className="sg-panel sg-panel-mistakes" data-panel="mistakes" hidden={!shown("mistakes")}>
          {active === "all" && <h4 className="sg-panel-title">Mistakes to avoid</h4>}
          {learningBlocker && (
            <StudyBlock label="Watch out" className="learn-blocker sg-callout sg-callout-warn">
              <p data-field="learning.learningBlocker">{learningBlocker}</p>
            </StudyBlock>
          )}
          {mistakes.length > 0 && (
            <ul className="learn-mistake-list">
              {mistakes.map((m, i) => (
                <li key={i} className="learn-mistake">
                  <p className="learn-mistake-wrong"><strong>Not quite:</strong> {m.misconception}</p>
                  <p className="learn-mistake-right"><strong>Actually:</strong> {m.correction}</p>
                  {m.correctedByStepId && stepById.has(m.correctedByStepId) && (
                    <p className="learn-mistake-step" data-field="misconceptions.correctedByStepId" data-value={m.correctedByStepId}>
                      <button type="button" className="sg-linkish" onClick={() => goToStep(m.correctedByStepId)}>
                        See argument step {stepById.get(m.correctedByStepId).n}{stepById.get(m.correctedByStepId).label ? ": " + stepById.get(m.correctedByStepId).label : ""}
                      </button>
                    </p>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {(quizItems.length > 0 || hint) && (
        <div className="sg-panel sg-panel-quiz" data-panel="quiz" hidden={!shown("quiz")}>
          {active === "all" && <h4 className="sg-panel-title">Check yourself</h4>}
          {hint && (
            <StudyBlock label="Think it through" className="sg-callout sg-hint">
              <p>{hint}</p>
            </StudyBlock>
          )}
          {quizItems.length > 0 && (
            <ol className="stories-list quiz-list">
              {quizItems.map((q, i) => <QuizItem key={sugya.id + "-q" + i} q={q} n={i + 1} currentDaf={sugya.daf} />)}
            </ol>
          )}
        </div>
      )}

      {scenes.length > 0 && (
        <div className="sg-panel sg-panel-visuals" data-panel="visuals" hidden={!shown("visuals")}>
          {active === "all" && <h4 className="sg-panel-title">Visual elements</h4>}
          {scenes.length > 0 && (
            <div className="scenes-list">
              {scenes.map((s, i) => (
                <div key={i} className="scene-item">
                  <div className="scene-tags">
                    {s.type && <span className="scene-type" data-field="visualizableElements.type" data-value={s.type}>{humanizeSlug(s.type)}</span>}
                    {s.role && <span className="scene-role">{s.role}</span>}
                    {s.priority && <span className="scene-priority">Priority: {s.priority}</span>}
                  </div>
                  {s.label && s.label !== (s.item || s.description) && <p className="scene-label" data-field="visualizableElements.label">{s.label}</p>}
                  <p className="scene-desc">{s.item || s.description}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {(related.length > 0 || nusach.length > 0) && (
        <div className="sg-panel sg-panel-related" data-panel="related" hidden={!shown("related")}>
          {active === "all" && <h4 className="sg-panel-title">See also</h4>}
          {related.length > 0 && (
            <ul className="related-list">
              {related.map(r => (
                <li key={r.id}>
                  <a href={sugyaHref(r)}>
                    <span className="related-daf">{TRACTATE_META.title} {r.daf}</span> {r.title}
                  </a>
                  {r.reason && <p className="related-reason">{r.reason}</p>}
                </li>
              ))}
            </ul>
          )}
          {nusach.map(([k, v]) => (
            <StudyBlock key={k} label={"Nusach: " + humanizeSlug(k)} className="sg-nusach"><p>{v}</p></StudyBlock>
          ))}
        </div>
      )}
    </section>
  );
}

// =============================================================================
// SUGYA
// =============================================================================
// ----- Argument labels on the Gemara itself -------------------------------
// Every argument step names the lines it rests on (sourceRefs). Its label
// stands above the first of them, in the order of the argument. A step whose
// lines are not in this sugya gets no label here; the Argument tab still has it.
function stepsByLine(sugya) {
  const own = new Set((sugya.lines || []).filter(Boolean).map(l => l.id));
  const map = new Map();
  (Array.isArray(sugya.argumentFlow) ? sugya.argumentFlow : []).forEach((step, i) => {
    const ref = (step.sourceRefs || []).find(r => r && r.sourceType !== "rashi" && own.has(r.lineId));
    if (!ref) return;
    if (!map.has(ref.lineId)) map.set(ref.lineId, []);
    map.get(ref.lineId).push({ step, n: i + 1 });
  });
  return map;
}

// Color groups, so the back and forth of the Gemara can be seen at a glance.
// By the step's own type, not its category: a category also holds types it
// does not name (a "list" counts as a ruling there). A type missing here is
// shown in plain gray, in English only.
const STEP_TONES = {
  question: "ask",
  challenge: "object", objection: "object", counter_objection: "object", contradiction: "object", refutation: "object", rejection: "object",
  answer: "answer", resolution: "answer", solution: "answer", response: "answer", ruling: "answer", conclusion: "answer",
  proof: "prove", support: "prove", derivation: "prove", citation: "prove",
};
// The types whose Hebrew is the term a learner would use for that very move.
const STEP_HEBREW = new Set(["question", "challenge", "objection", "answer", "proof", "dispute", "distinction", "rejection", "resolution", "ruling"]);

function StepLabels({ steps }) {
  const [openN, setOpenN] = useState(null);
  const open = steps.find(s => s.n === openN);
  return (
    <div className="step-labels">
      {steps.map(({ step, n }) => {
        const meta = stepMetaFor(step.type);
        return (
          <button key={n} type="button" className="step-label" data-step-n={n} data-tone={STEP_TONES[step.type] || "tell"}
            aria-expanded={openN === n} onClick={() => setOpenN(v => (v === n ? null : n))}>
            {meta.en}
            {meta.he && STEP_HEBREW.has(step.type) && <span lang="he" translate="no" dir="rtl">{meta.he}</span>}
          </button>
        );
      })}
      {open && (
        <div className="step-note" role="note">
          {open.step.label && <p className="step-note-title">{open.step.label}</p>}
          {open.step.speaker && <p className="step-note-who">{open.step.speaker}</p>}
          {open.step.text && <p>{open.step.text}</p>}
        </div>
      )}
    </div>
  );
}

// ----- End of the daf: recap, a few questions, and on to the next ----------
function DafRecap({ daf, sugyot, next, isCompleted, onComplete, onSelect }) {
  const points = sugyot.map((s, i) => ({
    id: s.id, n: i + 1, checked: sugyaChecked(s.id),
    title: (s.display && s.display.title) || "Sugya " + (i + 1),
    text: s.learning && s.learning.takeaway && s.learning.takeaway.text,
  })).filter(p => p.text);
  // One question from each sugya, the first it holds.
  const questions = sugyot.map(s => (s.quizSeeds || []).find(q => q.question && q.answer)).filter(Boolean);
  const [at, setAt] = useState(0);
  if (!points.length) return null;
  const unchecked = points.filter(p => !p.checked).length;
  return (
    <section className="recap" aria-labelledby="recap-title">
      <h2 id="recap-title">Recap of {TRACTATE_META.title} {daf}</h2>
      <ol className="recap-points">
        {points.map(p => (
          <li key={p.id} value={p.n}>
            <button type="button" className="recap-link" onClick={() => document.getElementById(p.id)?.scrollIntoView({ behavior: "smooth" })}>{p.title}</button>
            {!p.checked && unchecked < points.length && <span className="recap-unchecked">Not yet checked</span>}
            <p>{p.text}</p>
          </li>
        ))}
      </ol>
      {unchecked === points.length && <p className="recap-unchecked">Not yet checked</p>}
      {questions.length > 0 && (
        <div className="recap-quiz">
          <h3>Do you remember? <span>{at + 1} of {questions.length}</span></h3>
          <ul className="stories-list"><QuizItem key={at} q={questions[at]} currentDaf={daf}/></ul>
          {questions.length > 1 && (
            <button type="button" className="all-rashi-btn" onClick={() => setAt((at + 1) % questions.length)}>
              {at + 1 < questions.length ? "Next question" : "Start again"}
            </button>
          )}
        </div>
      )}
      <button type="button" className="recap-go" onClick={() => { if (!isCompleted) onComplete(); if (next) onSelect(next); }} disabled={isCompleted && !next}>
        {isCompleted ? (next ? "Go on to " + next : "Finished") : "Mark " + daf + " finished" + (next ? " and go on to " + next : "")}
        {next && <Icons.Arrow dir="right"/>}
      </button>
    </section>
  );
}

function sugyaChecked(id) {
  const list = typeof TRACTATE_META !== "undefined" && TRACTATE_META && TRACTATE_META.checkedSugyot;
  return Array.isArray(list) && list.includes(id);
}

function Sugya({ sugya, idx, total, tweaks, linkedRashiMap, rashiLines, lastLineId, vilnaPlace }) {
  // One Rashi is open at a time, unless the reader asked for all of them:
  // then every Rashi starts open and each button closes its own.
  const allRashi = !!tweaks.allRashi;
  const [activeRashiLine, setActiveRashiLine] = useState(null);
  const [closedRashi, setClosedRashi] = useState([]);
  useEffect(() => { setClosedRashi([]); setActiveRashiLine(null); }, [allRashi]);
  const rashiOpen = id => (allRashi ? !closedRashi.includes(id) : activeRashiLine === id);
  const toggleRashi = id => {
    if (allRashi) setClosedRashi(ids => (ids.includes(id) ? ids.filter(x => x !== id) : [...ids, id]));
    else setActiveRashiLine(cur => (cur === id ? null : id));
  };

  const display  = sugya.display  || {};
  const learning = sugya.learning || null;
  const oneLine  = display.oneLine;
  const titleIsFallback = !display.title;
  const title    = display.title  || deriveFallbackTitle(display, learning);

  const image = sugyaImage(sugya.id);

  const difficulty = typeof sugya.difficulty === "string" ? sugya.difficulty.trim() : "";
  const topicTags = useMemo(() => {
    const seen = new Set();
    return (Array.isArray(sugya.topicTags) ? sugya.topicTags : []).filter(t => {
      if (typeof t !== "string" || !t.trim() || seen.has(t)) return false;
      seen.add(t);
      return true;
    });
  }, [sugya.topicTags]);

  // Checked status. The production build lists the sugyot whose source-first
  // certification is valid right now (TRACTATE_META.checkedSugyot). Anything
  // not on that list, or any build without the list, is labelled unchecked.
  const isChecked = sugyaChecked(sugya.id);
  const stepMap = useMemo(() => (tweaks.stepLabels === false ? null : stepsByLine(sugya)), [sugya, tweaks.stepLabels]);

  return (
    <article className="sugya" id={sugya.id} data-checked={isChecked ? "true" : "false"}>
      <div className="sugya-body">
        <header className="sg-head">
          <div className="sugya-num">
            <span className="num">{String(idx + 1).padStart(2, "0")}</span>
            <span>SUGYA · {idx + 1} of {total}</span>
            <ShareButton sugya={sugya} title={title} />
          </div>
          <h3 className={"sugya-title" + (titleIsFallback ? " sugya-title-fallback" : "")}>{title}</h3>
          {sugya.title_he && <p className="sugya-title-he" lang="he" dir="rtl" translate="no">{sugya.title_he}</p>}

          {!isChecked && (
            <p className="sugya-unchecked" data-field="checkStatus" role="note">
              <span className="sugya-unchecked-badge">Not yet checked</span>
              <span className="sugya-unchecked-text">The study notes, quiz and summaries for this section were drafted by AI and have not yet been reviewed against the source. They may be wrong. The Gemara Hebrew and English are from Sefaria; the English under each Rashi comment is ours and is not yet checked either.</span>
            </p>
          )}

          {difficulty && (
            <div className="sugya-meta">
              <span className={"sugya-level sugya-level--" + difficulty} data-field="difficulty" data-value={difficulty}
                title="Intended learner level for this sugya">
                {DIFFICULTY_LABELS[difficulty] || humanizeSlug(difficulty)}
              </span>
            </div>
          )}
        </header>

        {image && <SugyaImage key={image.src} image={image} />}
        <SugyaOverview sugya={sugya} oneLine={oneLine} topicTags={topicTags} />

        <div className="lines">
          {sugya.lines.filter(Boolean).map((line, i) => {
            // linkedGemaraLineIds is the only association mechanism. It is
            // authoritative: no vilnaLine fallback, a multi-linked comment
            // renders beneath every target it declares, several comments may
            // render beneath one target, and an authorized empty-link
            // boundary entry declares no target so it renders nowhere.
            const linkedRashiEntries = line.id ? linkedRashiMap?.get(line.id) : null;
            const hasRashi = (linkedRashiEntries?.length ?? 0) > 0;

            return (
              <div key={i}>
                {stepMap && stepMap.has(line.id) && <StepLabels steps={stepMap.get(line.id)}/>}
                <Line
                  line={line} idx={i}
                  showNekudot={tweaks.nekudot}
                  showVilnaLines={tweaks.vilnaLines}
                  showEnglish={tweaks.showEnglish}
                  boldLiteral={tweaks.boldLiteral}
                  hasRashi={hasRashi}
                  onRashiToggle={() => toggleRashi(line.id)}
                  rashiActive={rashiOpen(line.id)}
                  note={untranslatedLineNote(line, !!lastLineId && line.id === lastLineId)}
                  vilnaPlace={vilnaPlace}
                />
                {linkedRashiEntries && rashiOpen(line.id) && (
                  <RashiPassages rashiLines={rashiLines} lineId={line.id}
                    nekudot={tweaks.nekudot} showEnglish={tweaks.showEnglish} />
                )}
              </div>
            );
          })}
        </div>

        <StudyPanel sugya={sugya} title={title} />
      </div>

    </article>
  );
}


// The Rashi under one Gemara line. Each rashiLines entry is one printed
// Rashi line, so the linked entries often start or stop mid-comment. Each
// passage shows the whole comments they belong to: the linked entries are
// marked (one [data-rashi-id] span each, exact text), and the printed lines
// that finish the comments are shown muted as context.
function RashiPassages({ rashiLines, lineId, nekudot, showEnglish }) {
  const passages = useMemo(() => buildRashiPassages(rashiLines, lineId), [rashiLines, lineId]);
  const he = t => (nekudot ? t : stripNekudot(t));
  // The space between two marked lines is marked too, so a marked run reads
  // as one band rather than a chip per printed line.
  const isLinked = el => el?.props?.className === "rashi-linked";
  const join = (parts) => parts.flatMap((p, k) => {
    if (!k) return [p];
    const sep = isLinked(parts[k - 1]) && isLinked(p)
      ? <span key={"s" + k} className="rashi-linked rashi-sep"> </span>
      : " ";
    return [sep, p];
  });
  return (
    <div className="rashi-inline">
      {passages.map((p, pi) => {
        const enLines = p.lines.filter(l => l.en);
        return (
          <div className="rashi-passage" key={pi}>
            <p className="rashi-passage-he" lang="he" translate="no" dir="rtl">
              {join([
                ...(p.continuesBefore ? [<span key="b" className="rashi-context">…</span>] : []),
                ...p.lines.map(l => l.linked ? (
                  <span key={l.entry.id} className="rashi-linked"
                    data-rashi-id={l.entry.id}
                    data-rashi-daf={l.entry.daf}
                    data-rashi-vilna-line={l.entry.vilnaLine}
                    data-rashi-linked-line-id={lineId}
                    data-rashi-targets={JSON.stringify(l.entry.linkedGemaraLineIds)}
                  ><span className="rashi-inline-he">{he(l.he)}</span></span>
                ) : (
                  <span key={l.entry.id} className="rashi-context" data-rashi-context-id={l.entry.id}>{he(l.he)}</span>
                )),
                ...(p.continuesAfter ? [<span key="a" className="rashi-context">…</span>] : []),
              ])}
            </p>
            {showEnglish && enLines.length > 0 && (
              <p className="rashi-passage-en">
                {join([
                  ...(p.continuesBefore ? [<span key="b" className="rashi-context">…</span>] : []),
                  ...enLines.map(l => l.linked ? (
                    <span key={l.entry.id} className="rashi-linked" data-rashi-en-id={l.entry.id}>
                      <span className="rashi-inline-en" dangerouslySetInnerHTML={{__html: enHtml(l.en)}}/>
                    </span>
                  ) : (
                    <span key={l.entry.id} className="rashi-context" data-rashi-context-id={l.entry.id}
                      dangerouslySetInnerHTML={{__html: enHtml(l.en)}}/>
                  )),
                  ...(p.continuesAfter ? [<span key="a" className="rashi-context">…</span>] : []),
                ])}
              </p>
            )}
          </div>
        );
      })}
    </div>
  );
}

let SUGYA_BY_ID = null;
function resolveRelatedSugyot(ids, selfId) {
  if (!Array.isArray(ids) || !ids.length) return [];
  if (!SUGYA_BY_ID) {
    SUGYA_BY_ID = new Map();
    if (DAF_PARTS) {
      for (const [dafId, d] of Object.entries(DAF_PARTS.dapim)) for (const [id, title] of d.sugyot) SUGYA_BY_ID.set(id, { id, daf: dafId, title });
    } else for (const [dafId, c] of Object.entries(DAF_CONTENT)) {
      for (const s of (c.sugyot || [])) SUGYA_BY_ID.set(s.id, { id: s.id, daf: s.daf || dafId, title: sugyaNavTitle(s) });
    }
  }
  // Entries are either a sugya id string or { sugyaId, daf?, reason? }.
  const seen = new Set();
  const out = [];
  for (const entry of ids) {
    const id = typeof entry === "string" ? entry : (entry && typeof entry.sugyaId === "string" ? entry.sugyaId : null);
    if (!id || id === selfId || seen.has(id)) continue;
    const hit = SUGYA_BY_ID.get(id);
    if (!hit) continue;
    seen.add(id);
    const reason = entry && typeof entry === "object" && typeof entry.reason === "string" ? entry.reason.trim() : "";
    out.push({ ...hit, reason });
  }
  return out;
}

const QUIZ_TYPE_LABELS = { multiple_choice: "Multiple choice", short_answer: "Short answer", factual: "Recall", conceptual: "Concept" };

function QuizItem({ q, n, currentDaf }) {
  const [shown, setShown] = useState(false);
  // Multiple choice: the authored answer and distractors in a stable,
  // alphabetical order so the answer's position gives nothing away.
  const choices = useMemo(() => {
    const d = (Array.isArray(q.distractors) ? q.distractors : []).filter(x => typeof x === "string" && x.trim());
    if (!d.length) return [];
    return [q.answer, ...d].sort((a, b) => a.localeCompare(b));
  }, [q]);
  return (
    <li className="story-item quiz-item">
      <p className="story-q">
        <strong>{n ? "Q" + n + ":" : "Q:"}</strong> {q.question}
        {q.type && <span className="quiz-kind" data-field="quizSeeds.type" data-value={q.type}>{QUIZ_TYPE_LABELS[q.type] || humanizeSlug(q.type)}</span>}
      </p>
      {choices.length > 0 && (
        <ul className="quiz-choices" data-field="quizSeeds.distractors">
          {choices.map((c, i) => (
            <li key={i} className={"quiz-choice" + (shown && c === q.answer ? " is-answer" : "")}>{c}</li>
          ))}
        </ul>
      )}
      {shown ? (
        <>
          <p className="story-a"><strong>A:</strong> {q.answer}</p>
          <SourceRefs refs={q.sourceRefs} currentDaf={currentDaf} field="quizSeeds.sourceRefs" />
        </>
      ) : (
        <button type="button" className="quiz-reveal" onClick={() => setShown(true)}>
          Show answer
        </button>
      )}
    </li>
  );
}

// =============================================================================
// GLOSSARY
// =============================================================================
function Glossary({ items }) {
  if (!items || !items.length) return null;
  return (
    <section className="glossary">
      <div className="glossary-head">
        <h2><span className="he" lang="he" translate="no">מִלָּשׁוֹן</span> Glossary for this daf</h2>
      </div>
      <div className="glossary-grid">
        {items.map((g, i) => (
          <div key={i} className="glossary-item">
            <p className="gi-he" lang="he" dir="rtl" translate="no">{g.he}</p>
            <p className="gi-translit">{g.translit}</p>
            <p className="gi-en">{stripHtml(g.en)}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

// =============================================================================
// PLACEHOLDER DAF VIEW
// =============================================================================
// =============================================================================
// VILNA TITLE PAGES — 1a (front) and 1b (chapter list)
// =============================================================================
function VilnaTitlePage() {
  return (
    <div className="vilna-page" lang="he" translate="no" dir="rtl">
      <div className="vilna-frame">
        <div className="vilna-frame-inner">
          <p className="vilna-top-band">תַּלְמוּד בַּבְלִי</p>
          <p className="vilna-sub">עִם כׇּל הַמְּפָרְשִׁים</p>
          <div className="vilna-rule"/>
          <p className="vilna-label">מַסֶּכֶת</p>
          <p className="vilna-name">יוֹמָא</p>
          <p className="vilna-seder">מִסֵּדֶר מוֹעֵד</p>
          <div className="vilna-rule"/>
          <div className="vilna-body">
            <p>יֵשׁ בָּהּ שְׁמוֹנָה פְּרָקִים וּפ״ח דַּפִּים</p>
            <p>מְדַבֶּרֶת מֵעִנְיְנֵי יוֹם הַכִּפּוּרִים</p>
            <p>וְסֵדֶר הָעֲבוֹדָה שֶׁהָיָה הַכֹּהֵן הַגָּדוֹל עוֹשֶׂה בּוֹ</p>
          </div>
          <div className="vilna-ornament">✦</div>
          <div className="vilna-imprint">
            <p>נִדְפַּס פֹּה וִוילְנָא</p>
            <p>בְּדַפּוּס הָאַלְמָנָה וְהָאַחִים רֹאם</p>
            <p className="vilna-year">תר״מ</p>
          </div>
        </div>
      </div>
    </div>
  );
}

function VilnaChapterList() {
  // Read the chapter list from the module data (PERAKIM) instead of a second,
  // hand-typed copy here. The old copy listed chapter names that are not the
  // names of Yoma's chapters and could never agree with the page headers.
  const HE_NUM = ["א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט", "י", "יא", "יב", "יג", "יד", "טו", "טז"];
  const chapters = (typeof PERAKIM !== "undefined" && Array.isArray(PERAKIM) ? PERAKIM : []).map((p, i) => ({
    n: HE_NUM[i] || String(p.n), he: p.name_he, en: p.name_en,
  }));
  return (
    <div className="vilna-page" lang="he" translate="no" dir="rtl">
      <div className="vilna-frame">
        <div className="vilna-frame-inner">
          <p className="vilna-top-band">פִּרְקֵי הַמַּסֶּכֶת</p>
          <div className="vilna-rule"/>
          <div className="vilna-chapters">
            {chapters.map(c => (
              <div key={c.n} className="vilna-ch-row">
                <span className="vilna-ch-n">{c.n}</span>
                <span className="vilna-ch-he" lang="he" translate="no">{c.he}</span>
                <span className="vilna-ch-en" dir="ltr">{c.en}</span>
              </div>
            ))}
          </div>
          <div className="vilna-rule"/>
          <div className="vilna-body" style={{fontSize:"0.85em"}}>
            <p>מַסֶּכֶת יוֹמָא · מִסֵּדֶר מוֹעֵד · ח׳ פְּרָקִים</p>
            <p>פֶּרֶק רִאשׁוֹן מַתְחִיל בְּדַף ב׳ עַמּוּד א׳</p>
          </div>
          <div className="vilna-ornament">✦</div>
        </div>
      </div>
    </div>
  );
}

function PlaceholderDaf({ daf, perek }) {
  const entry = dafEntry(daf);
  return (
    <>
      <DafHead daf={daf} perek={perek} summary={entry?.topic || ""} isBookmarked={false} onBookmark={()=>{}} isCompleted={false} onComplete={()=>{}}/>

      <div className="placeholder-banner">
        <span className="icon" aria-hidden="true">🕒</span>
        <div>
          <strong>This amud is in the queue.</strong> Full sugyot and glossary are being prepared. The structure below previews what's coming.
        </div>
      </div>

      <div className="placeholder">
        <div className="placeholder-card">
          <h3>What this amud covers</h3>
          <p>{entry?.topic || "Continuing the sugya from the previous amud."}</p>
        </div>
        <div className="placeholder-card">
          <h3>Cross-references being prepared</h3>
          <p>Artscroll · Koren · Soncino · Steinsaltz, with verified mefarshim and inline ⚠ flags where editions disagree.</p>
        </div>
      </div>

      <div className="ph-topics">
        {["Mishnah",
          "Opening question",
          "First proof",
          "Counter-objection",
          "Rabbinic resolution",
          "Practical halakhah",
        ].map((t, i) => (
          <div className="ph-topic" key={t}>
            <span className="n">SUGYA · {String(i+1).padStart(2,"0")}</span>
            <span className="t">{t}</span>
            <span className="he" lang="he" translate="no">{["מַתְנִיתִין","קוּשְׁיָא","רְאָיָה","תְּיוּבְתָּא","מַסְקָנָא","הֲלָכָה לְמַעֲשֶׂה"][i]}</span>
          </div>
        ))}
      </div>
    </>
  );
}

// =============================================================================
// FOOT NAV
// =============================================================================
function FootNav({ daf, onSelect }) {
  const i = dafIdx(daf);
  const prev = i > 0 ? DAF_INDEX[i - 1] : null;
  const next = i < DAF_INDEX.length - 1 ? DAF_INDEX[i + 1] : null;
  const name = d => d.status === "title" ? (d.id === "1b" ? "List of chapters" : "Title page") : TRACTATE_META.title + " " + d.id;
  return (
    <nav className="footnav">
      <button className="footnav-btn" disabled={!prev} onClick={() => prev && onSelect(prev.id)}>
        <span className="dir"><Icons.Arrow dir="left"/> Previous</span>
        {prev && <span className="name">{name(prev)}</span>}
        {prev && <span className="name-he" lang="he" translate="no">{hebrewizeDaf(prev.id)}</span>}
      </button>
      <button className="footnav-btn next" disabled={!next} onClick={() => next && onSelect(next.id)}>
        <span className="dir">Next <Icons.Arrow dir="right"/></span>
        {next && <span className="name">{name(next)}</span>}
        {next && <span className="name-he" lang="he" translate="no">{hebrewizeDaf(next.id)}</span>}
      </button>
    </nav>
  );
}

// =============================================================================
// JUMP MODAL — command-palette
// =============================================================================
// Initialized in s.onload after learning_data.js is available.
// =============================================================================
// APP
// =============================================================================
function initialDafFromUrl() {
  const qp = new URLSearchParams(window.location.search);
  const daf = qp.get("daf");
  return DAF_INDEX.some(d => d.id === daf) ? daf : null;
}


// The sugya id in the URL hash, only when it names a sugya on this daf.
function sugyaIdFromHash(daf) {
  let id = "";
  try { id = decodeURIComponent(window.location.hash.slice(1)); } catch { return null; }
  if (!id) return null;
  if (DAF_PARTS) return DAF_PARTS.dapim[daf]?.sugyot.some(s => s[0] === id) ? id : null;
  const sugyot = (DAF_CONTENT[daf] && DAF_CONTENT[daf].sugyot) || [];
  return sugyot.some(s => s.id === id) ? id : null;
}

// `push` adds a step to the browser history, so Back returns to the daf the
// reader came from; without it the current entry is only corrected.
function syncUrlDaf(daf, push = false) {
  const url = new URL(window.location.href);
  url.searchParams.set("module", TRACTATE_META.id);
  url.searchParams.set("daf", daf);
  // Drop a sugya hash left over from another daf, so the URL never points
  // at a sugya that is not on the page.
  if (url.hash && !sugyaIdFromHash(daf)) url.hash = "";
  if (push) history.pushState({}, "", url);
  else history.replaceState({}, "", url);
}

function App() {
  const normalizeDaf = useCallback((daf) => (
    DAF_INDEX.some(d => d.id === daf) ? daf : (DAF_INDEX.find(d => d.status !== "title") || DAF_INDEX[0]).id
  ), []);

  // Persistent state
  const [currentDaf, setCurrentDaf] = useState(() =>
    normalizeDaf(initialDafFromUrl() || LS.get(TRACTATE_META.id + ":lastDaf", null))
  );
  const [bookmarks, setBookmarks]   = useState(() => LS.get(TRACTATE_META.id + ":bookmarks", []));
  const [completed, setCompleted]   = useState(() => LS.get(TRACTATE_META.id + ":completed", []));

  // Tweaks (persisted by TweaksPanel via __edit_mode_set_keys)
  // mysugya:tweaks is universal; fall back to yoma:tweaks once for existing users
  const [tweaks, setTweak] = useTweaks({ ...TWEAK_DEFAULTS, ...LS.get("mysugya:tweaks", LS.get("yoma:tweaks", {})) });

  // Jump modal
  const [jumpOpen, setJumpOpen] = useState(false);

  // Vilna position tracking
  const [scrollPct, setScrollPct] = useState(0);
  const [currentSugyaIdx, setCurrentSugyaIdx] = useState(0);

  useEffect(() => {
    const onScroll = () => {
      const doc = document.documentElement;
      const max = doc.scrollHeight - doc.clientHeight;
      setScrollPct(max > 0 ? window.scrollY / max : 0);
      const els = document.querySelectorAll(".sugya[id]");
      let best = 0;
      // Just past .sugya's scroll-margin-top (120px), so a jump lands on its own sugya.
      els.forEach((el, i) => { if (el.getBoundingClientRect().top <= 124) best = i; });
      setCurrentSugyaIdx(best);
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => { setScrollPct(0); setCurrentSugyaIdx(0); }, [currentDaf]);

  const content = DAF_CONTENT[currentDaf];

  // Download the daf on screen, then its neighbours, so turning the page is
  // instant. `dafLoad` only redraws; the content itself lives in DAF_CONTENT.
  const [dafLoad, setDafLoad] = useState({ daf: null, failed: false, n: 0 });
  const waiting = !content && !!(DAF_PARTS && DAF_PARTS.dapim[currentDaf]);
  useEffect(() => {
    let alive = true;
    const neighbours = () => {
      const i = dafIdx(currentDaf);
      for (const d of [DAF_INDEX[i + 1], DAF_INDEX[i - 1]]) { const p = d && ensureDaf(d.id); if (p) p.catch(() => {}); }
    };
    const p = ensureDaf(currentDaf);
    if (!p) { neighbours(); return; }
    p.then(() => { if (alive) { setDafLoad(s => ({ ...s, daf: currentDaf, failed: false, n: s.n + 1 })); neighbours(); } },
      err => { console.warn("[MySugya]", err && err.message); if (alive) setDafLoad(s => ({ ...s, daf: currentDaf, failed: true, n: s.n + 1 })); });
    return () => { alive = false; };
  }, [currentDaf, dafLoad.retry]);
  const loadFailed = waiting && dafLoad.daf === currentDaf && dafLoad.failed;

  // localStorage syncs
  useEffect(() => { LS.set(TRACTATE_META.id + ":lastDaf", currentDaf); syncUrlDaf(currentDaf); }, [currentDaf]);
  // For "Continue" on the home page: the page opened last, in any tractate.
  // Saved in the same step that shows the page, so a reader who leaves at once
  // still finds it there.
  const sugyaCount = content?.sugyot?.length || 0;
  React.useLayoutEffect(() => {
    if (sugyaCount) LS.set("mysugya:last", { module: TRACTATE_META.id, daf: currentDaf, sugya: currentSugyaIdx + 1, of: sugyaCount, at: Date.now() });
  }, [currentDaf, currentSugyaIdx, sugyaCount]);
  useEffect(() => { LS.set("mysugya:tweaks", tweaks); }, [tweaks]);
  useEffect(() => { LS.set(TRACTATE_META.id + ":bookmarks", bookmarks); }, [bookmarks]);
  useEffect(() => { LS.set(TRACTATE_META.id + ":completed", completed); }, [completed]);

  // Save scroll per daf. A shared sugya link (#<sugya-id>) wins over the
  // saved position: the sugya is rendered by React after the browser's own
  // hash scroll has already run, so scroll to it explicitly.
  useEffect(() => {
    if (waiting) return;
    const saved = LS.get(TRACTATE_META.id + ":scroll:" + currentDaf, 0);
    const target = sugyaIdFromHash(currentDaf);
    requestAnimationFrame(() => {
      const el = target && document.getElementById(target);
      if (el) el.scrollIntoView({ block: "start", behavior: "auto" });
      else window.scrollTo({top: saved, behavior: "auto"});
    });
    let timer = null;
    const onScroll = () => {
      clearTimeout(timer);
      timer = setTimeout(() => {
        LS.set(TRACTATE_META.id + ":scroll:" + currentDaf, window.scrollY);
      }, 150);
    };
    window.addEventListener("scroll", onScroll);
    return () => { window.removeEventListener("scroll", onScroll); clearTimeout(timer); };
  }, [currentDaf, waiting]);

  // Theme: follows the device unless the reader chose one in Display settings.
  useEffect(() => {
    applyTheme(tweaks.theme);
    if (!DARK_QUERY || tweaks.theme === "dark" || tweaks.theme === "light") return;
    const onChange = () => applyTheme(tweaks.theme);
    DARK_QUERY.addEventListener("change", onChange);
    return () => DARK_QUERY.removeEventListener("change", onChange);
  }, [tweaks.theme]);

  // Font sizes applied to <html>.
  useEffect(() => {
    const root = document.documentElement;
    root.style.setProperty("--fs-hebrew",  tweaks.fontSizeHe + "rem");
    root.style.setProperty("--fs-english", tweaks.fontSizeEn + "rem");
    // Notes and labels grow with whichever text the reader enlarged, and never
    // drop below their normal size, which is already small.
    const grow = Math.max(1, tweaks.fontSizeHe / TWEAK_DEFAULTS.fontSizeHe, tweaks.fontSizeEn / TWEAK_DEFAULTS.fontSizeEn);
    root.style.setProperty("--note-scale", grow.toFixed(4));
  }, [tweaks.fontSizeHe, tweaks.fontSizeEn]);

  // Keyboard shortcuts
  useEffect(() => {
    const onKey = (e) => {
      const meta = e.metaKey || e.ctrlKey;
      const target = e.target;
      const isEditable = target && (
        target.tagName === "INPUT" ||
        target.tagName === "TEXTAREA" ||
        target.tagName === "SELECT" ||
        target.isContentEditable
      );
      if (meta && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setJumpOpen(v => !v);
      } else if (!meta && !isEditable && !jumpOpen) {
        if (e.key === "ArrowLeft")  goPrev();
        if (e.key === "ArrowRight") goNext();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [currentDaf, jumpOpen]);

  const entry = dafEntry(currentDaf);
  const perek = PERAKIM.find(p => p.n === entry.perek) || PERAKIM[0];

  const isBookmarked = bookmarks.includes(currentDaf);
  const isCompleted  = completed.includes(currentDaf);

  const toggleBookmark = () => setBookmarks(bs => bs.includes(currentDaf) ? bs.filter(x => x !== currentDaf) : [...bs, currentDaf]);
  const toggleCompleted = () => setCompleted(cs => cs.includes(currentDaf) ? cs.filter(x => x !== currentDaf) : [...cs, currentDaf]);

  // Every move to another daf is one history step.
  const onSelect = (id) => {
    const next = normalizeDaf(id);
    if (next !== currentDaf) { syncUrlDaf(next, true); setCurrentDaf(next); }
    window.scrollTo({top: 0, behavior: "auto"});
  };
  const closeJump = useCallback(() => setJumpOpen(false), []);
  // A choice in the daf picker takes over the history step the picker made,
  // so Back returns to the daf the reader came from.
  const onPick = (mod, daf, sugyaId) => {
    const url = "?module=" + mod.id + "&daf=" + daf + (sugyaId ? "#" + encodeURIComponent(sugyaId) : "");
    if (mod.id !== TRACTATE_META.id) { window.location.replace(url); return; }
    setJumpOpen(false);
    history.replaceState({}, "", url);
    if (daf !== currentDaf) { setCurrentDaf(daf); if (!sugyaId) window.scrollTo({ top: 0, behavior: "auto" }); }
    else if (sugyaId) document.getElementById(sugyaId)?.scrollIntoView();
  };
  const goPrev = () => {
    const i = dafIdx(currentDaf);
    if (i > 0) onSelect(DAF_INDEX[i - 1].id);
  };
  const goNext = () => {
    const i = dafIdx(currentDaf);
    if (i < DAF_INDEX.length - 1) onSelect(DAF_INDEX[i + 1].id);
  };
  // Back and Forward: the URL already names the daf to show.
  useEffect(() => {
    const onPop = () => {
      const daf = initialDafFromUrl();
      if (daf) { setJumpOpen(false); setCurrentDaf(daf); }
    };
    window.addEventListener("popstate", onPop);
    return () => window.removeEventListener("popstate", onPop);
  }, []);

  const linkedRashiMap = useMemo(() => {
    return groupRashiByLinkedId(content?.rashiLines);
  }, [content?.rashiLines]);

  const lastLineId = useMemo(() => {
    const sugyot = content?.sugyot || [];
    const last = sugyot.length ? (sugyot[sugyot.length - 1].lines || []).filter(Boolean) : [];
    return last.length ? last[last.length - 1].id : null;
  }, [content?.sugyot]);

  const vilnaLayout = useVilnaLayout(content?.sugyot, tweaks.nekudot);

  const renderedSugyot = useMemo(() => {
    if (!content?.sugyot) return null;
    return content.sugyot.map((s, i) => (
      <Sugya key={s.id} sugya={s} idx={i} total={content.sugyot.length} tweaks={tweaks} linkedRashiMap={linkedRashiMap} rashiLines={content.rashiLines} lastLineId={lastLineId} vilnaPlace={vilnaLayout.place}/>
    ));
  }, [content?.sugyot, content?.rashiLines, linkedRashiMap, tweaks, lastLineId, vilnaLayout]);

  return (
    <div className="app">
      <Chrome
        daf={currentDaf}
        perek={perek}
        hasPrev={dafIdx(currentDaf) > 0}
        hasNext={dafIdx(currentDaf) < DAF_INDEX.length - 1}
        onPrev={goPrev}
        onNext={goNext}
        isBookmarked={isBookmarked}
        onBookmark={toggleBookmark}
        onJump={() => setJumpOpen(true)}
        onTweaks={() => window.postMessage({ type: '__activate_edit_mode' }, window.location.origin)}
        scrollPct={scrollPct}
        showGaugeBar={tweaks.gaugeBar}
      />

      {tweaks.sugyaBar && !tweaks.timeline && !tweaks.pageView && <SugyaBar sugyot={content?.sugyot} currentIdx={currentSugyaIdx}/>}
      {tweaks.timeline && <SugyaTimeline sugyot={content?.sugyot} currentIdx={currentSugyaIdx}/>}

      <main className="daf" key={currentDaf}>
        {entry?.status === "title" ? (
          currentDaf === "1a" ? <VilnaTitlePage/> : <VilnaChapterList/>
        ) : content ? (
          <>
            <DafHead
              daf={currentDaf}
              perek={perek}
              summary={content.summary || entry?.topic || ""}
              isBookmarked={isBookmarked}
              onBookmark={toggleBookmark}
              isCompleted={isCompleted}
              onComplete={toggleCompleted}
            />
            <ViewSwitch pageView={!!tweaks.pageView} onChange={v => setTweak("pageView", v)}
              allRashi={!!tweaks.allRashi} onAllRashi={v => setTweak("allRashi", v)}/>
            {tweaks.pageView ? (
              <VilnaPage
                daf={currentDaf}
                perek={perek}
                content={content}
                tweaks={tweaks}
                setTweak={setTweak}
                linkedRashiMap={linkedRashiMap}
              />
            ) : <>
              {renderedSugyot}
              <Glossary items={content.glossary}/>
              <DafRecap key={currentDaf} daf={currentDaf} sugyot={content.sugyot || []} next={DAF_INDEX[dafIdx(currentDaf) + 1]?.id}
                isCompleted={isCompleted} onComplete={toggleCompleted} onSelect={onSelect}/>
            </>}
            {tweaks.pageView && <Glossary items={content.glossary}/>}
          </>
        ) : waiting ? (
          <div className="daf-loading" role="status">
            <h1 className="daf-title-en">{TRACTATE_META.title} {currentDaf}</h1>
            {loadFailed ? (
              <>
                <p>This daf did not load. Check your connection.</p>
                <button type="button" className="all-rashi-btn" onClick={() => setDafLoad(s => ({ daf: null, failed: false, n: s.n + 1, retry: s.n + 1 }))}>Try again</button>
              </>
            ) : <p>Loading the daf…</p>}
          </div>
        ) : (
          <PlaceholderDaf daf={currentDaf} perek={perek}/>
        )}

        <FootNav daf={currentDaf} onSelect={onSelect}/>
      </main>

      <DafPicker open={jumpOpen} moduleId={TRACTATE_META.id} currentDaf={currentDaf} onClose={closeJump} onPick={onPick}/>

      {tweaks.pipDots && <SugyaPipDots sugyot={content?.sugyot} currentIdx={currentSugyaIdx}/>}
      {tweaks.bottomDock && <BottomDock sugyot={content?.sugyot} currentIdx={currentSugyaIdx}/>}

      <footer className="app-footer">
        <span>Version {PLATFORM_VERSION}</span>
        {/* Required by the text's license (CC BY-NC 4.0): keep it on every page that shows the text. */}
        <span className="footer-credit">
          Gemara and English: William Davidson Talmud, Koren Publishers, with commentary by Rabbi Adin Even-Israel Steinsaltz,
          via Sefaria, <a href="https://creativecommons.org/licenses/by-nc/4.0/" target="_blank" rel="license noreferrer">CC BY-NC 4.0</a>, with changes. Vowels by Dicta.
        </span>
        <a className="footer-about" href="about.html">Credits</a>
        <span className="footer-dedication" lang="he" translate="no" dir="rtl">לרפואת יעקב בן דינה · לעילוי נשמת אהרן בן יהודה ואהרן בן יוסף</span>
      </footer>
      <MySugyaTweaksPanel tweaks={tweaks} setTweak={setTweak}/>
    </div>
  );
}

// =============================================================================
// TWEAKS — defaults + panel
// =============================================================================

const TWEAK_DEFAULTS = /*EDITMODE-BEGIN*/{
  "theme": "auto",
  "fontSizeHe": 1.4,
  "fontSizeEn": 1.0,
  "nekudot": true,
  "showEnglish": true,
  "boldLiteral": true,
  "vilnaLines": true,
  "pageView": false,
  "printWording": true,
  "tosafot": true,
  "allRashi": false,
  "sugyaBar": true,
  "stepLabels": true,
  "gaugeBar": false,
  "timeline": false,
  "pipDots": false,
  "bottomDock": false,
}/*EDITMODE-END*/;

function MySugyaTweaksPanel({ tweaks, setTweak }) {
  const reset = () => setTweak(TWEAK_DEFAULTS);
  return (
    <TweaksPanel title="Display settings">
      <TweakSection label="Theme">
        <TweakRadio label="Colors" value={tweaks.theme} options={[{ value: "auto", label: "Device" }, { value: "light", label: "Light" }, { value: "dark", label: "Dark" }]} onChange={v => setTweak("theme", v)}/>
      </TweakSection>

      <TweakSection label="Text size">
        <TweakSlider
          label="Hebrew size"
          value={tweaks.fontSizeHe}
          min={1.0} max={2.0} step={0.05} unit="rem"
          onChange={v => setTweak("fontSizeHe", v)}
        />
        <TweakSlider
          label="English size"
          value={tweaks.fontSizeEn}
          min={0.85} max={1.3} step={0.025} unit="rem"
          onChange={v => setTweak("fontSizeEn", v)}
        />
      </TweakSection>

      <TweakSection label="Reading aids">
        <TweakToggle label="English" value={tweaks.showEnglish} onChange={v => setTweak("showEnglish", v)}/>
        {tweaks.showEnglish && (
          <TweakToggle label="Bold the literal words" value={tweaks.boldLiteral} onChange={v => setTweak("boldLiteral", v)}/>
        )}
        <TweakToggle label="Nekudot (vowel marks)" value={tweaks.nekudot} onChange={v => setTweak("nekudot", v)}/>
        <TweakToggle label="Show all Rashi" value={!!tweaks.allRashi} onChange={v => setTweak("allRashi", v)}/>
        <TweakToggle label="Vilna line numbers" value={tweaks.vilnaLines} onChange={v => setTweak("vilnaLines", v)}/>
        <TweakToggle label="Vilna page view" value={!!tweaks.pageView} onChange={v => setTweak("pageView", v)}/>
      </TweakSection>

      <TweakSection label="Show my place">
        <TweakToggle label="Argument labels on the Gemara" value={tweaks.stepLabels} onChange={v => setTweak("stepLabels", v)}/>
        <TweakToggle label="Sugya buttons under the header" value={tweaks.sugyaBar} onChange={v => setTweak("sugyaBar", v)}/>
        <TweakToggle label="Progress bar" value={tweaks.gaugeBar} onChange={v => setTweak("gaugeBar", v)}/>
        <TweakToggle label="Sugya titles strip" value={tweaks.timeline} onChange={v => setTweak("timeline", v)}/>
        <TweakToggle label="Dots at the side" value={tweaks.pipDots} onChange={v => setTweak("pipDots", v)}/>
        <TweakToggle label="Sugya buttons at the bottom" value={tweaks.bottomDock} onChange={v => setTweak("bottomDock", v)}/>
      </TweakSection>

      <TweakSection label="Reset">
        <button className="twk-btn secondary" style={{width:"100%"}} onClick={reset}>
          Reset all to defaults
        </button>
      </TweakSection>

    </TweaksPanel>
  );
}

// =============================================================================
// LANDING PAGE — shown when no ?module= param is present
// =============================================================================

// ----- scroll reveal (fade + rise when scrolled into view) ----------------
function Reveal({ children, className, delay, tag }) {
  const ref = useRef(null);
  const [shown, setShown] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) { setShown(true); return; }
    const io = new IntersectionObserver(([e]) => {
      if (e.isIntersecting) { setShown(true); io.disconnect(); }
    }, { threshold: 0.12 });
    io.observe(el);
    return () => io.disconnect();
  }, []);
  const Tag = tag || "div";
  return (
    <Tag
      ref={ref}
      className={"fade-up" + (className ? " " + className : "")}
      data-shown={shown ? "1" : "0"}
      style={delay ? { transitionDelay: delay + "ms" } : undefined}
    >
      {children}
    </Tag>
  );
}

// ----- argument step metadata: maps schema step types to symbol + Hebrew ----
// BEGIN GENERATED ARGUMENT TAXONOMY (source: shared/argument_step_taxonomy.json;
// regenerate with: python3 scripts/generate_argument_taxonomy.py)
// Do NOT hand-edit between these markers - see the source JSON.
const ARGUMENT_CATEGORIES = {
  case: { he: "מַעֲשֶׂה", sym: "▦", en: "Case" },
  description: { he: null, sym: "○", en: "Description" },
  narrative: { he: "אַגָּדָה", sym: "❧", en: "Narrative" },
  dispute: { he: "מַחֲלוֹקֶת", sym: "⇌", en: "Dispute" },
  position: { he: "הַצָּעָה", sym: "✎", en: "Position" },
  inquiry: { he: "שְׁאֵלָה", sym: "?", en: "Inquiry" },
  support: { he: "רְאָיָה", sym: "§", en: "Support" },
  reasoning: { he: null, sym: "○", en: "Reasoning" },
  elaboration: { he: null, sym: "○", en: "Elaboration" },
  challenge: { he: "קֻשְׁיָא", sym: "↯", en: "Challenge" },
  objection: { he: "קֻשְׁיָא", sym: "↯", en: "Objection" },
  counter_objection: { he: "פִּרְכָא", sym: "⇄", en: "Counter" },
  distinction: { he: "חִילּוּק", sym: "⌥", en: "Distinction" },
  qualification: { he: "סְיָג", sym: "≈", en: "Qualification" },
  rejection: { he: "דְחִיָּה", sym: "✗", en: "Rejection" },
  resolution: { he: "מַסְקָנָא", sym: "✓", en: "Resolution" },
  takeaway: { he: "כְּלָל", sym: "★", en: "Takeaway" },
  ruling: { he: "פְּסָק", sym: "⚖", en: "Ruling" },
  procedure: { he: null, sym: "○", en: "Procedure" },
  meta: { he: null, sym: "○", en: "Meta" },
  answer: { he: "תֵּירוּץ", sym: "✓", en: "Answer" },
};
const ARGUMENT_TYPE_TO_CATEGORY = {
  action: "procedure",
  addition: "qualification",
  additional: "reasoning",
  agency: "procedure",
  aggadah: "narrative",
  alternative: "position",
  analogy: "reasoning",
  analysis: "reasoning",
  answer: "answer",
  application: "reasoning",
  argument: "reasoning",
  assertion: "ruling",
  attempt: "position",
  carriers: "procedure",
  case: "case",
  cases: "case",
  challenge: "challenge",
  citation: "support",
  claim: "position",
  clarification: "reasoning",
  closing: "resolution",
  comparison: "reasoning",
  completion: "procedure",
  complication: "inquiry",
  concept: "takeaway",
  concern: "inquiry",
  conclusion: "resolution",
  confession: "procedure",
  content: "description",
  context: "description",
  continuation: "procedure",
  contradiction: "inquiry",
  contrast: "distinction",
  counter: "objection",
  counter_objection: "counter_objection",
  counterpoint: "counter_objection",
  crux: "distinction",
  deduction: "resolution",
  derivation: "support",
  description: "description",
  detail: "description",
  digression: "meta",
  discussion: "reasoning",
  dispatch: "procedure",
  dispute: "dispute",
  dissent: "objection",
  distinction: "distinction",
  effect: "procedure",
  elaboration: "elaboration",
  evaluation: "reasoning",
  example: "reasoning",
  explanation: "reasoning",
  exposition: "narrative",
  "follow-up": "inquiry",
  hypothesis: "position",
  identification: "position",
  implication: "reasoning",
  incident: "narrative",
  inference: "reasoning",
  institution: "procedure",
  interpretation: "reasoning",
  introduction: "case",
  justification: "reasoning",
  list: "ruling",
  measurement: "description",
  mention: "description",
  mishna: "case",
  mnemonic: "takeaway",
  narrative: "narrative",
  "new case": "case",
  new_topic: "case",
  note: "narrative",
  nuance: "distinction",
  objection: "objection",
  opinion: "position",
  order: "procedure",
  parallel: "reasoning",
  penalty: "ruling",
  position: "position",
  premise: "support",
  principle: "takeaway",
  problem: "inquiry",
  proof: "support",
  proposal: "position",
  qualification: "qualification",
  question: "inquiry",
  quotation: "narrative",
  rationale: "reasoning",
  reaction: "procedure",
  reason: "reasoning",
  reasoning: "reasoning",
  refutation: "counter_objection",
  rejection: "rejection",
  relay: "procedure",
  report: "description",
  resolution: "resolution",
  response: "narrative",
  resumption: "procedure",
  ruling: "ruling",
  scope: "qualification",
  sequence: "procedure",
  significance: "takeaway",
  solution: "resolution",
  statement: "description",
  structure: "procedure",
  stub: "inquiry",
  summary: "meta",
  support: "support",
  symmetry: "reasoning",
  takeaway: "takeaway",
  teaching: "takeaway",
  technique: "procedure",
  theology: "narrative",
  total: "procedure",
  tradition: "support",
  transfer: "procedure",
  transition: "meta",
  unresolved: "resolution",
  verdict: "resolution",
};
// END GENERATED ARGUMENT TAXONOMY

// Display metadata for one argument step.
//
// Category is looked up through ARGUMENT_TYPE_TO_CATEGORY (generated from
// shared/argument_step_taxonomy.json), which maps every type value observed
// in the corpus to one of a small set of categories - see
// docs/reports/argumentflow-category-decision.md for why category is
// derived from a registry rather than stored on each step, and for the
// discourse-function evidence behind every mapping.
//
// The displayed `en` label is always the step's OWN type name, humanized -
// never the category's name. Category only supplies sym/he, so many
// differently-named steps can share one visual treatment while each still
// reads as itself. This used to fall back to the question entry for any
// unrecognised type, which told the learner something false: `ruling`, the
// single most common type in the corpus, was labelled "Question" with the
// Hebrew for question and a question-mark symbol. A type absent from the
// registry entirely (not yet seen in any corpus, e.g. a future tractate's
// new vocabulary) falls back the same safe way: its own name, no invented
// Hebrew, a neutral symbol.
function stepMetaFor(type) {
  const label = String(type || "").replace(/[_-]+/g, " ").trim();
  const en = label ? label.charAt(0).toUpperCase() + label.slice(1) : "Step";
  const category = ARGUMENT_TYPE_TO_CATEGORY[type];
  const meta = category && ARGUMENT_CATEGORIES[category];
  if (meta) return { he: meta.he || "", sym: meta.sym, en };
  return { he: "", sym: "○", en };
}
const FLOW_FALLBACK = [
  { type: "question",   label: "A question is raised" },
  { type: "proof",      label: "A proof is brought" },
  { type: "objection",  label: "An objection is pressed" },
  { type: "resolution", label: "The matter is resolved" },
];

// ----- argument-flow demo (the signature feature, animated live) ----------
// Accepts real argumentFlow steps from a loaded sugya; falls back to a
// generic four-move shape until module data arrives.
function ArgumentFlowDemo({ steps, sugyaTitle }) {
  const flow = (steps && steps.length >= 2 ? steps : FLOW_FALLBACK).slice(0, 6);
  const [active, setActive] = useState(0);
  const [paused, setPaused] = useState(false);
  useEffect(() => { setActive(0); }, [steps]);
  useEffect(() => {
    if (paused) return;
    const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) return;
    const id = setInterval(() => setActive(a => (a + 1) % flow.length), 1700);
    return () => clearInterval(id);
  }, [paused, flow.length]);
  const cur = flow[active] || flow[0];
  return (
    <div className="flow-wrap">
      <div className="flow-demo" onMouseEnter={() => setPaused(true)} onMouseLeave={() => setPaused(false)}>
        {flow.map((s, i) => {
          const m = stepMetaFor(s.type);
          return (
            <React.Fragment key={s.id || (s.type + "-" + i)}>
              <button
                type="button"
                className="flow-node"
                data-active={i === active ? "1" : "0"}
                onFocus={() => { setPaused(true); setActive(i); }}
                onBlur={() => setPaused(false)}
                onClick={() => setActive(i)}
                aria-label={m.en}
              >
                <span className="flow-sym" aria-hidden="true">{m.sym}</span>
                {m.he ? <span className="flow-he" lang="he" translate="no" dir="rtl">{m.he}</span> : null}
                <span className="flow-en">{m.en}</span>
              </button>
              {i < flow.length - 1 && (
                <span className="flow-link" data-active={i < active ? "1" : "0"} aria-hidden="true" />
              )}
            </React.Fragment>
          );
        })}
      </div>
      <div className="flow-caption" key={active}>
        {sugyaTitle ? <span className="flow-caption-src">{sugyaTitle}</span> : null}
        <span className="flow-caption-label">{cur && cur.label}</span>
        {cur && cur.text ? <span className="flow-caption-text">{cur.text}</span> : null}
      </div>
    </div>
  );
}

// ----- the Living Daf: 3D folio that tilts to pointer / device motion -----
// Renders a real daf (core Gemara + Rashi column) once module data loads,
// with an instant manifest-based skeleton until then.
function LivingDaf({ featured, mod }) {
  const stageRef = useRef(null);
  const [tilt, setTilt] = useState({ x: 0, y: 0 });
  const [motionOn, setMotionOn] = useState(false);
  const [needsTap, setNeedsTap] = useState(false);

  // iOS gates DeviceOrientation behind a permission prompt requiring a gesture.
  useEffect(() => {
    const DOE = window.DeviceOrientationEvent;
    if (DOE && typeof DOE.requestPermission === "function") {
      setNeedsTap(true);
    } else if (DOE) {
      setMotionOn(true);
    }
  }, []);

  useEffect(() => {
    if (!motionOn) return;
    const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) return;
    function onOrient(e) {
      const y = Math.max(-20, Math.min(20, (e.gamma || 0) * 0.45));
      const x = Math.max(-20, Math.min(20, ((e.beta || 0) - 45) * 0.32));
      setTilt({ x: -x, y });
    }
    window.addEventListener("deviceorientation", onOrient, true);
    return () => window.removeEventListener("deviceorientation", onOrient, true);
  }, [motionOn]);

  const onPointerMove = useCallback((e) => {
    const el = stageRef.current;
    if (!el || e.pointerType === "touch") return;
    const r = el.getBoundingClientRect();
    const px = (e.clientX - r.left) / r.width - 0.5;
    const py = (e.clientY - r.top) / r.height - 0.5;
    setTilt({ x: py * -14, y: px * 16 });
  }, []);
  const onLeave = useCallback(() => setTilt({ x: 0, y: 0 }), []);

  const enableMotion = useCallback(() => {
    const DOE = window.DeviceOrientationEvent;
    if (DOE && typeof DOE.requestPermission === "function") {
      DOE.requestPermission().then(state => {
        if (state === "granted") { setMotionOn(true); setNeedsTap(false); }
      }).catch(() => {});
    }
  }, []);

  const folioStyle = {
    transform: `perspective(1000px) rotateX(${tilt.x}deg) rotateY(${tilt.y}deg)`,
  };
  const sheenStyle = {
    transform: `translate3d(${tilt.y * 2.2}px, ${-tilt.x * 2.2}px, 60px)`,
    opacity: 0.55 + Math.min(0.35, (Math.abs(tilt.x) + Math.abs(tilt.y)) / 60),
  };

  // ---- derive real content from loaded data, fall back to manifest ----
  const titleHe = (featured && featured.meta && featured.meta.title_he) || (mod && mod.title_he) || "";
  const refHe = hebrewizeDaf((featured && featured.dafId) || (mod && mod.dafRange && mod.dafRange.first) || "2a")
    .replace(/ עמוד.*/, "");
  const coreLines = (featured && featured.heroSugya && (featured.heroSugya.lines || [])
    .filter(l => l.he).slice(0, 4)) || [];
  const rashiLines = (featured && featured.daf && (featured.daf.rashiLines || [])
    .filter(r => r.he).slice(0, 8)) || [];
  const firstStep = featured && featured.heroSugya && featured.heroSugya.argumentFlow &&
    featured.heroSugya.argumentFlow[0];
  const stepMeta = firstStep ? stepMetaFor(firstStep.type) : null;
  const hot = coreLines.length > 2 ? 2 : 0;

  return (
    <div
      className="living-daf-stage"
      ref={stageRef}
      onPointerMove={onPointerMove}
      onPointerLeave={onLeave}
      onClick={needsTap ? enableMotion : undefined}
      role="img"
      aria-label="Interactive Talmud folio"
    >
      <div className="living-daf" style={folioStyle} data-live={coreLines.length ? "1" : "0"}>
        <div className="ld-aura" aria-hidden="true" />
        <div className="ld-folio">
          <div className="ld-head">
            <span className="ld-head-he" lang="he" translate="no" dir="rtl">{titleHe}</span>
            <span className="ld-head-ref" lang="he" translate="no" dir="rtl">{refHe}</span>
          </div>
          <div className="ld-body">
            <div className="ld-col ld-col-side ld-col-rashi">
              <span className="ld-col-tag" lang="he" translate="no" dir="rtl">רש״י</span>
              {rashiLines.length ? (
                rashiLines.map((r, i) => (
                  <span className="ld-microline" lang="he" translate="no" dir="rtl" key={r.id || i}>{r.he}</span>
                ))
              ) : (
                ["92%","78%","85%","64%","80%","70%"].map((w, i) => (
                  <span className="ld-bar" style={{ width: w }} key={i} aria-hidden="true" />
                ))
              )}
            </div>
            <div className="ld-col ld-col-core">
              {coreLines.length ? (
                coreLines.map((l, i) => (
                  <p className={"ld-line" + (i === hot ? " ld-line-hot" : "")} lang="he" translate="no" dir="rtl" key={l.id || i}>{l.he}</p>
                ))
              ) : (
                ["96%","88%","92%","72%"].map((w, i) => (
                  <span className="ld-bar ld-bar-core" style={{ width: w }} key={i} aria-hidden="true" />
                ))
              )}
              {stepMeta ? (
                <span className="ld-core-tag" lang="he" translate="no" dir="rtl">{stepMeta.he ? stepMeta.he + " · " : ""}{stepMeta.en}</span>
              ) : null}
            </div>
            <div className="ld-col ld-col-side" aria-hidden="true">
              <span className="ld-col-tag" lang="he" translate="no" dir="rtl">תוס׳</span>
              {["80%","88%","66%","82%","74%","90%"].map((w, i) => (
                <span className="ld-bar" style={{ width: w }} key={i} />
              ))}
            </div>
          </div>
        </div>
        <div className="ld-sheen" style={sheenStyle} aria-hidden="true" />
      </div>
      <span className="ld-hint">
        {needsTap ? "Tap to bring it to life" : "Move to explore the daf"}
      </span>
    </div>
  );
}

// ============================================================================
// LANDING DATA — generic module-data loading + derivation (no Yoma specifics)
// ============================================================================

// Generate the amud sequence (2a, 2b, 3a ...) from a module's daf range.
function genAmudim(first, last) {
  const parse = s => { const m = String(s || "").match(/^(\d+)([ab])$/); return m ? [parseInt(m[1], 10), m[2]] : null; };
  const a = parse(first), b = parse(last);
  if (!a || !b) return [];
  const out = [];
  let n = a[0], l = a[1], guard = 0;
  while (guard++ < 2000) {
    out.push(n + l);
    if (n === b[0] && l === b[1]) break;
    if (l === "a") l = "b"; else { l = "a"; n++; }
    if (n > b[0] + 1) break;
  }
  return out;
}

function isAllowedModuleDataScript(mod) {
  if (!mod || typeof mod.id !== "string" || typeof mod.dataScript !== "string") return false;
  return /^[a-z0-9_-]+$/.test(mod.id) && mod.dataScript === "modules/" + mod.id + "/learning_data.js";
}

// Lazy-load a module's data script once; resolves when its globals are live.
function loadModuleData(mod) {
  return new Promise((resolve, reject) => {
    if (!mod || !mod.id || typeof mod.dataScript !== "string" || !mod.dataScript) {
      reject(new Error("loadModuleData: invalid module descriptor"));
      return;
    }
    if (!isAllowedModuleDataScript(mod)) {
      reject(new Error("loadModuleData: unsafe dataScript path for " + mod.id));
      return;
    }
    const sel = 'script[data-mod-data="' + mod.id + '"]';
    const existing = document.querySelector(sel);
    if (existing) {
      if (existing.getAttribute("data-loaded")) resolve();
      else {
        existing.addEventListener("load", () => resolve());
        existing.addEventListener("error", () => reject(new Error("Module script failed to load: " + mod.dataScript)));
      }
      return;
    }
    const s = document.createElement("script");
    s.src = mod.dataScript + "?v=" + (mod.dataVersion || "1");
    s.setAttribute("data-mod-data", mod.id);
    s.onload = () => { s.setAttribute("data-loaded", "1"); resolve(); };
    s.onerror = () => reject(new Error("Module script failed to load: " + mod.dataScript));
    document.head.appendChild(s);
  });
}

// Read the module globals defined by a loaded data script.
function readModuleGlobals() {
  return {
    meta:       typeof TRACTATE_META !== "undefined" ? TRACTATE_META : null,
    perakim:    typeof PERAKIM       !== "undefined" ? PERAKIM       : null,
    dafIndex:   typeof DAF_INDEX     !== "undefined" ? DAF_INDEX     : null,
    dafContent: typeof DAF_CONTENT   !== "undefined" ? DAF_CONTENT   : null,
  };
}

function dafOfTheDay(ids) { return ids[Math.floor(Date.now() / 86400000) % ids.length]; }

// What the home page needs of one tractate: its index and today's daf. Without
// the parts (the development shell) the complete file serves.
async function loadHomeData(mod) {
  if (!mod.split) { await loadModuleData(mod); return readModuleGlobals(); }
  const idx = await loadModuleIndex(mod);
  const full = idx.meta.fullyStructured && idx.meta.fullyStructured.length ? idx.meta.fullyStructured : Object.keys(idx.dapim);
  const ids = full.filter(id => idx.dapim[id] && idx.dapim[id].sugyot.length);
  if (!ids.length) return null;
  const daf = dafOfTheDay(ids);
  return {
    meta: { ...idx.meta, fullyStructured: [daf] }, perakim: idx.perakim, dafIndex: idx.dafIndex,
    dafContent: { [daf]: await loadDafPart(mod, idx, daf) }, counts: idx.counts, enrichedCount: ids.length,
  };
}

// Pick the daf of the day deterministically, plus useful sample sugyot.
function deriveFeatured(g) {
  if (!g || !g.dafContent || !g.meta) return null;
  const dc = g.dafContent;
  const enriched = (g.meta.fullyStructured && g.meta.fullyStructured.length
    ? g.meta.fullyStructured
    : Object.keys(dc)).filter(id => dc[id] && dc[id].sugyot && dc[id].sugyot.length);
  if (!enriched.length) return null;
  const dafId = dafOfTheDay(enriched);
  const daf = dc[dafId];
  const sugyot = daf.sugyot || [];
  const heroSugya = sugyot.find(s => (s.lines || []).some(l => l.he)) || sugyot[0] || null;
  const flowSugya = sugyot.find(s => s.argumentFlow && s.argumentFlow.length >= 3) || heroSugya;
  // generic corpus counts
  let { sugyot: sugyaCount, rashiLines: rashiCount } = g.counts || { sugyot: 0, rashiLines: 0 };
  if (!g.counts) for (const d of Object.values(dc)) {
    sugyaCount += (d.sugyot || []).length;
    rashiCount += (d.rashiLines || []).length;
  }
  return { dafId, daf, heroSugya, flowSugya, meta: g.meta, sugyaCount, rashiCount, enrichedCount: g.enrichedCount || enriched.length };
}

// The unbroken stretches of pages a module has, [[first, last], ...]. A partial
// module lists them as `runs` in manifest.js (written by its build), because the
// pages between its first and last may not be there yet.
function moduleRuns(mod) {
  return Array.isArray(mod.runs) && mod.runs.length ? mod.runs : [[mod.dafRange.first, mod.dafRange.last]];
}
function joinWords(items) {
  return items.length < 2 ? items.join("") : items.slice(0, -1).join(", ") + " and " + items[items.length - 1];
}
function modulePages(mod) {
  return moduleRuns(mod).reduce((all, [first, last]) => all.concat(genAmudim(first, last)), []);
}
// "Kiddushin 2a to 11b and 42a to 44b"
function partialModulesText() {
  return joinWords(MYSUGYA_MANIFEST.filter(mod => mod.partial).map(mod =>
    mod.title + " " + joinWords(moduleRuns(mod).map(([first, last]) => first === last ? first : first + " to " + last))));
}
function wholeModulesText() {
  return joinWords(MYSUGYA_MANIFEST.filter(mod => !mod.partial).map(mod => mod.title));
}
function wholeModulesVerb() {
  return MYSUGYA_MANIFEST.filter(mod => !mod.partial).length > 1 ? "are" : "is";
}

// ----- Daf of the Day -----------------------------------------------------
function DafOfDay({ featured }) {
  if (!featured) {
    return (
      <div className="dotd-card dotd-skeleton" aria-hidden="true">
        <div className="dotd-skel-line" style={{ width: "40%" }} />
        <div className="dotd-skel-line" style={{ width: "75%" }} />
        <div className="dotd-skel-line" style={{ width: "60%" }} />
      </div>
    );
  }
  const { meta, dafId, daf, heroSugya } = featured;
  const sugya = heroSugya || (daf.sugyot && daf.sugyot[0]);
  const title = (sugya && sugya.display && sugya.display.title) || (daf.summary || "").slice(0, 60);
  const oneLine = (sugya && sugya.display && (sugya.display.oneLine || sugya.display.whats)) || daf.summary || "";
  const teaserHe = sugya && (sugya.lines || []).find(l => l.he);
  const stepCount = (sugya && sugya.argumentFlow && sugya.argumentFlow.length) || 0;
  const url = "?module=" + meta.id + "&daf=" + dafId;
  return (
    <a className="dotd-card" href={url}>
      <div className="dotd-ribbon">
        <span className="dotd-kicker">Daf of the day</span>
        <span className="dotd-ref">{meta.title} {dafId}<span className="dotd-ref-he" lang="he" translate="no" dir="rtl">{hebrewizeDaf(dafId)}</span></span>
      </div>
      <div className="dotd-body">
        <h3 className="dotd-title">{title}</h3>
        {teaserHe ? <p className="dotd-teaser" lang="he" translate="no" dir="rtl">{teaserHe.he}</p> : null}
        <p className="dotd-oneline">{oneLine}</p>
      </div>
      <div className="dotd-foot">
        {stepCount ? <span className="dotd-meta">{stepCount} argument steps</span> : <span className="dotd-meta">{(daf.sugyot || []).length} sugyot</span>}
        <span className="dotd-cta">Study this daf <span aria-hidden="true">→</span></span>
      </div>
    </a>
  );
}

// ----- Map of Shas: every Bavli masechta, lit up as it goes live ----------
const SHAS = [
  { seder: "Zeraim",   he: "זְרָעִים",  masechtot: [["Berakhot","berakhot"]] },
  { seder: "Moed",     he: "מוֹעֵד",   masechtot: [["Shabbat","shabbat"],["Eruvin","eruvin"],["Pesachim","pesachim"],["Rosh Hashanah","rosh-hashanah"],["Yoma","yoma"],["Sukkah","sukkah"],["Beitzah","beitzah"],["Taanit","taanit"],["Megillah","megillah"],["Moed Katan","moed-katan"],["Chagigah","chagigah"]] },
  { seder: "Nashim",   he: "נָשִׁים",  masechtot: [["Yevamot","yevamot"],["Ketubot","ketubot"],["Nedarim","nedarim"],["Nazir","nazir"],["Sotah","sotah"],["Gittin","gittin"],["Kiddushin","kiddushin"]] },
  { seder: "Nezikin",  he: "נְזִיקִין", masechtot: [["Bava Kamma","bavakamma"],["Bava Metzia","bava-metzia"],["Bava Batra","bava-batra"],["Sanhedrin","sanhedrin"],["Makkot","makkot"],["Shevuot","shevuot"],["Avodah Zarah","avodah-zarah"],["Horayot","horayot"]] },
  { seder: "Kodashim", he: "קֳדָשִׁים", masechtot: [["Zevachim","zevachim"],["Menachot","menachot"],["Chullin","chullin"],["Bekhorot","bekhorot"],["Arakhin","arakhin"],["Temurah","temurah"],["Keritot","keritot"],["Meilah","meilah"],["Tamid","tamid"]] },
  { seder: "Taharot",  he: "טָהֳרוֹת",  masechtot: [["Niddah","niddah"]] },
];
function dafSpan(mod) {
  return moduleRuns(mod).map(([first, last]) => first === last ? first : first + "-" + last).join(", ");
}
function ShasMap() {
  const liveById = useMemo(() => {
    const m = {};
    MYSUGYA_MANIFEST.forEach(mod => { m[mod.id] = mod; });
    return m;
  }, []);
  // A module marked `partial` in manifest.js holds only its listed pages, so it is
  // counted apart from the masechtot that are here in full.
  const partialCount = MYSUGYA_MANIFEST.filter(mod => mod.partial).length;
  const liveCount = MYSUGYA_MANIFEST.length - partialCount;
  const total = SHAS.reduce((a, s) => a + s.masechtot.length, 0);
  return (
    <div className="shas">
      <div className="shas-legend">
        <span className="shas-legend-item"><span className="shas-swatch shas-swatch-live" />{liveCount} live</span>
        {partialCount > 0 && (
          <span className="shas-legend-item"><span className="shas-swatch shas-swatch-live" />{partialCount} in part</span>
        )}
        <span className="shas-legend-item"><span className="shas-swatch" />{total - liveCount - partialCount} coming</span>
      </div>
      <div className="shas-sedarim">
        {SHAS.map(s => (
          <div className="shas-seder" key={s.seder}>
            <div className="shas-seder-head">
              <span className="shas-seder-en">{s.seder}</span>
              <span className="shas-seder-he" lang="he" translate="no" dir="rtl">{s.he}</span>
            </div>
            <div className="shas-cells">
              {s.masechtot.map(([name, slug]) => {
                const live = liveById[slug];
                return live ? (
                  <a className="shas-cell shas-cell-live" key={slug} href={"?module=" + slug} title={live.partial ? name + " " + dafSpan(live) : name}>
                    <span className="shas-cell-he" lang="he" translate="no" dir="rtl">{live.title_he}</span>
                    <span className="shas-cell-en">{live.partial ? name + " " + dafSpan(live) : name}</span>
                  </a>
                ) : (
                  <span className="shas-cell" key={slug} title={name + " - coming soon"}>
                    <span className="shas-cell-en">{name}</span>
                  </span>
                );
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

// ----- Help overlay: how to use the app + beta status ---------------------
function HelpOverlay({ open, onClose }) {
  const panelRef = useRef(null);
  const prevFocusRef = useRef(null);

  useEffect(() => {
    if (!open) return;
    prevFocusRef.current = document.activeElement;
    return () => {
      const el = prevFocusRef.current;
      if (el && document.contains(el) && typeof el.focus === "function") el.focus();
    };
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e) => {
      if (e.key === "Escape") { onClose(); return; }
      if (e.key === "Tab") {
        const focusable = panelRef.current?.querySelectorAll(
          'button:not([disabled]),input:not([disabled]),[tabindex]:not([tabindex="-1"])'
        );
        if (!focusable?.length) { e.preventDefault(); return; }
        const first = focusable[0], last = focusable[focusable.length - 1];
        if (e.shiftKey) {
          if (document.activeElement === first) { e.preventDefault(); last.focus(); }
        } else {
          if (document.activeElement === last) { e.preventDefault(); first.focus(); }
        }
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="help-overlay" onClick={onClose}>
      <div ref={panelRef} className="help-panel" onClick={e => e.stopPropagation()} role="dialog" aria-modal="true" aria-label="How to use My Sugya">
        <div className="help-head">
          <h2 className="help-title">How to use My Sugya</h2>
          <button type="button" className="help-close" onClick={onClose} aria-label="Close help">×</button>
        </div>
        <span className="help-beta-pill">Open beta · work in progress</span>
        <p className="help-lead">
          A free Talmud study companion, in active development. All of {wholeModulesText()} {wholeModulesVerb()}{" "}
          live, with learning notes for every page
          {partialModulesText() ? ", and " + partialModulesText() + " is here too. " : ". "}
          More is being added over time.
        </p>
        <ul className="help-list">
          <li><strong>Pick a masechta</strong> from the home page, or press <kbd>/</kbd> to find any daf, topic or word.</li>
          <li><strong>Read side by side.</strong> Hebrew with nekudot and elucidated English. Tap a line's Rashi button to open Rashi inline beneath it.</li>
          <li><strong>Follow the argument.</strong> Each sugya is mapped into its moves - question, proof, objection, resolution.</li>
          <li><strong>Track your place.</strong> Bookmark, mark complete, and resume where you left off - saved on your device.</li>
          <li><strong>Tune the page.</strong> Open Display settings (⚙) inside a daf for text sizes, reading aids, and ways to see your place.</li>
        </ul>
        <p className="help-ai-notice" data-field="aiNotice">
          The study notes and the English of Rashi were written by AI and checked against the Hebrew by other AI reviewers. No rabbi or scholar has reviewed them. They can still be wrong, so rely on the Hebrew and ask your teacher.
        </p>
        <p className="help-foot">
          Because this is an early release, some daf are still being enriched and details may change.
          Feedback is always welcome.
        </p>
      </div>
    </div>
  );
}

// ----- Home for a returning learner ---------------------------------------
// The page opened last. Before "mysugya:last" existed only a daf per tractate
// was kept: then the tractate with the most finished pages stands in for it.
function lastOpened() {
  const last = LS.get("mysugya:last", null);
  const known = last && MYSUGYA_MANIFEST.find(m => m.id === last.module);
  if (known && /^\d+[ab]$/.test(last.daf || "")) return { ...last, mod: known };
  let best = null;
  for (const mod of MYSUGYA_MANIFEST) {
    const daf = LS.get(mod.id + ":lastDaf", null);
    const done = LS.get(mod.id + ":completed", []).length;
    if (/^\d+[ab]$/.test(daf || "") && daf !== "1a" && daf !== "1b" && (!best || done > best.done)) best = { mod, daf, done };
  }
  return best;
}

function whenOpened(at) {
  if (!at) return null;
  const day = (t) => { const d = new Date(t); d.setHours(0, 0, 0, 0); return d.getTime(); };
  const days = Math.round((day(Date.now()) - day(at)) / 86400000);
  return days <= 0 ? "opened today" : days === 1 ? "opened yesterday" : "opened " + days + " days ago";
}

function ContinueCard({ last }) {
  const { mod, daf, sugya, of, at } = last;
  const facts = [of > 1 ? "Sugya " + sugya + " of " + of : null, whenOpened(at)].filter(Boolean);
  return (
    <a className="continue-card" href={"?module=" + mod.id + "&daf=" + daf}>
      <span className="cc-kicker">Continue</span>
      <span className="cc-title">{mod.title} {daf} <span lang="he" translate="no" dir="rtl">{mod.title_he} {gemaraId(daf)}</span></span>
      {facts.length > 0 && <span className="cc-facts">{facts.join(" · ")}</span>}
      <span className="cc-go">Keep learning <span aria-hidden="true">→</span></span>
    </a>
  );
}

// One tractate: what is here and how much of it the learner has finished.
function TractateCard({ mod }) {
  const done = LS.get(mod.id + ":completed", []).length;
  const total = mod.totalDaf || 0;
  return (
    <a className="tractate-card" href={"?module=" + mod.id}>
      <span className="tc-names">
        <span className="tc-title-en">{mod.title}</span>
        <span className="tc-title-he" lang="he" translate="no" dir="rtl">{mod.title_he}</span>
      </span>
      <span className="tc-range">{dafSpan(mod).replaceAll("-", " to ")}{mod.partial ? " · In part" : ""}</span>
      <span className="tc-bar" aria-hidden="true"><span style={{ width: (total ? Math.min(100, done / total * 100) : 0) + "%" }}/></span>
      <span className="tc-done">{done ? done + " of " + total + " amudim done" : total + " amudim"}</span>
    </a>
  );
}

function SearchButton({ onClick }) {
  return (
    <button type="button" className="cmd-trigger" onClick={onClick}>
      <span className="cmd-trigger-icon" aria-hidden="true">⌕</span>
      <span className="cmd-trigger-text">Find a daf, topic or word</span>
      <kbd className="cmd-trigger-kbd">/</kbd>
    </button>
  );
}

function LandingPage() {
  const firstMod = MYSUGYA_MANIFEST[0];
  const startUrl = firstMod ? "?module=" + firstMod.id : "#tractates";
  const startName = firstMod ? firstMod.title : "Yoma";
  const last = useMemo(lastOpened, []);
  const shasTotal = SHAS.reduce((a, s) => a + s.masechtot.length, 0);

  const [data, setData] = useState(null);
  const [cmdOpen, setCmdOpen] = useState(false);
  const [helpOpen, setHelpOpen] = useState(false);
  const closePicker = useCallback(() => setCmdOpen(false), []);
  // Takes over the history step the picker made, so Back returns here.
  const openPage = (mod, daf, sugyaId) => window.location.replace("?module=" + mod.id + "&daf=" + daf + (sugyaId ? "#" + encodeURIComponent(sugyaId) : ""));
  const featured = useMemo(() => deriveFeatured(data), [data]);

  // Lazy-load the featured module's data after the hero paints, then enrich.
  useEffect(() => {
    if (!firstMod) return;
    let alive = true;
    const run = () => loadHomeData(firstMod).then(d => { if (alive) setData(d); }).catch((err) => { console.warn("[MySugya] preview load failed:", err && err.message || err); });
    const ric = window.requestIdleCallback;
    let h;
    if (ric) h = ric(run, { timeout: 2500 }); else h = setTimeout(run, 1200);
    return () => { alive = false; if (ric && window.cancelIdleCallback) window.cancelIdleCallback(h); else clearTimeout(h); };
  }, [firstMod]);

  // "/" opens the daf picker.
  useEffect(() => {
    const onKey = (e) => {
      const tag = (e.target && e.target.tagName) || "";
      if (e.key === "/" && !/input|textarea/i.test(tag)) { e.preventDefault(); setCmdOpen(true); }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const betaNote = (
      <p className="landing-beta-note">
        <span className="lbn-pill">Beta</span>
        All of {wholeModulesText()} {wholeModulesVerb()} live. The learning notes are written and checked by AI against
        the Hebrew source. {partialModulesText() ? partialModulesText() + " is here too, and more" : "More"} is
        on the way. A section that is not yet checked says so. This is an early,
        evolving release.
        <button type="button" className="lbn-link" onClick={() => setHelpOpen(true)}>
          How it works
        </button>
      </p>
  );

  return (
    <div className="landing">
      <div className="landing-aurora" aria-hidden="true" />

      <header className="landing-chrome">
        <div className="brand">
          <Logo className="brand-logo" />
          <span className="brand-name">My Sugya</span>
          <span className="brand-beta">BETA</span>
        </div>
        <nav className="landing-nav">
          {!last && (
            <a className="landing-nav-link" href="#how">
              <span className="landing-nav-ic" aria-hidden="true">✦</span>
              <span className="landing-nav-label">Features</span>
            </a>
          )}
          <button type="button" className="landing-nav-link" onClick={() => setHelpOpen(true)}>
            <span className="landing-nav-ic" aria-hidden="true">?</span>
            <span className="landing-nav-label">Help</span>
          </button>
          <button type="button" className="chrome-jump" onClick={() => setCmdOpen(true)}>
            <span aria-hidden="true">⌕</span> <span className="chrome-jump-label">Find a daf</span> <kbd>/</kbd>
          </button>
        </nav>
      </header>

      {/* A returning learner starts from their place; a new visitor from the introduction. */}
      {last ? (
        <section className="home">
          <h1 className="visually-hidden">My Sugya</h1>
          <ContinueCard last={last}/>
          <SearchButton onClick={() => setCmdOpen(true)}/>
          <h2 className="home-title">Tractates</h2>
          <div className="tractate-grid">
            {MYSUGYA_MANIFEST.map(mod => <TractateCard key={mod.id} mod={mod}/>)}
          </div>
          <div className="home-daily"><DafOfDay featured={featured}/></div>
          {betaNote}
        </section>
      ) : (
        <section className="landing-hero">
          <Reveal className="landing-hero-inner">
            <p className="landing-hero-eyebrow">Talmud, reimagined for how you actually learn</p>
            <h1 className="landing-hero-title">
              Understand the Gemara.
              <span className="lht-he" lang="he" translate="no" dir="rtl">הַגְּמָרָא</span>
            </h1>
            <p className="landing-hero-sub">
              Every daf, mapped sugya by sugya. Hebrew and English side by side,
              Rashi inline, the argument laid bare. Free, in your browser.
            </p>
            <div className="landing-cta-row">
              <a className="lcta lcta-primary" href={startUrl}>
                Begin with {startName} <span aria-hidden="true">→</span>
              </a>
              {MYSUGYA_MANIFEST.slice(1).map(mod => (
                <a className="lcta lcta-outline" key={mod.id} href={"?module=" + mod.id}>
                  <span>{mod.title}{mod.partial && <> <small className="lcta-span">{dafSpan(mod)}</small></>}</span> <span aria-hidden="true">→</span>
                </a>
              ))}
              <a className="lcta lcta-ghost" href="#how">See how it works <span aria-hidden="true">→</span></a>
            </div>
            <SearchButton onClick={() => setCmdOpen(true)}/>
            {betaNote}
          </Reveal>

          <Reveal className="landing-hero-deco" delay={160}>
            <LivingDaf featured={featured} mod={firstMod} />
          </Reveal>
        </section>
      )}

      {!last && <>
      {/* DAF OF THE DAY */}
      <section className="landing-daily">
        <Reveal className="landing-section-inner landing-daily-inner">
          <DafOfDay featured={featured} />
        </Reveal>
      </section>

      {/* SIGNATURE FEATURE — argument flow from a real sugya */}
      <section className="landing-flow">
        <Reveal className="landing-section-inner landing-flow-inner">
          <p className="landing-hero-eyebrow landing-flow-eyebrow">The signature view</p>
          <h2 className="landing-flow-title">Every sugya, mapped as an argument</h2>
          <p className="landing-section-sub landing-flow-sub">
            We label the moves of the Gemara so the logic is visible at a glance -
            question, proof, objection, resolution.
          </p>
          <ArgumentFlowDemo
            steps={featured && featured.flowSugya ? featured.flowSugya.argumentFlow : null}
            sugyaTitle={featured && featured.flowSugya
              ? featured.meta.title + " " + featured.dafId +
                (featured.flowSugya.display && featured.flowSugya.display.title
                  ? " · " + featured.flowSugya.display.title : "")
              : null}
          />
        </Reveal>
      </section>

      {/* TRACTATE PICKER */}
      <section className="landing-tractates" id="tractates">
        <Reveal className="landing-section-inner">
          <h2 className="landing-section-title">
            Choose a Masechta
            <span className="lst-he" lang="he" translate="no" dir="rtl">בְּחַר מַסֶּכֶת</span>
          </h2>
          <p className="landing-section-sub">Pick a tractate and dive in. More are on the way.</p>
          <div className="tractate-grid">
            {MYSUGYA_MANIFEST.map(mod => <TractateCard key={mod.id} mod={mod}/>)}
          </div>
        </Reveal>
      </section>
      </>}

      {/* MAP OF SHAS */}
      <section className="landing-shas" id="shas">
        <Reveal className="landing-section-inner">
          <h2 className="landing-section-title landing-section-title--center">The whole Shas, lighting up</h2>
          <p className="landing-section-sub landing-section-sub--center">
            Every masechta of the Talmud Bavli. The lit ones are ready now; the rest arrive over time.
          </p>
          <ShasMap />
        </Reveal>
      </section>

      {!last && <>
      {/* FEATURES */}
      <section className="landing-how" id="how">
        <Reveal className="landing-section-inner">
          <h2 className="landing-section-title landing-section-title--center">Everything you need on the page</h2>
          <div className="landing-features">
            {[
              { ic: "§",   he: false, t: "Sugya structure",            d: "Each daf split into labeled discussion units. Navigate by topic, not just by line." },
              { ic: "א",   he: false, t: "Interlinear Hebrew-English", d: "Full nekudot with Sefaria-sourced English. Toggle vowel marks anytime." },
              { ic: "↯",   he: false, t: "Argument flow",              d: "Question, proof, objection, resolution - mapped for every sugya, with a quiz and common mistakes to check yourself." },
              { ic: "רש\"י", he: true, t: "Rashi commentary",          d: "All Rashi lines, shown inline with the gemara, with Vilna references and English helpers." },
              { ic: "מ",   he: false, t: "Daf glossaries",             d: "Aramaic and Hebrew key terms defined in context, in plain language, on the pages that have them." },
              { ic: "★",   he: false, t: "Progress tracking",          d: "Bookmark, mark complete, and resume exactly where you left off - stored on your device." },
            ].map(f => (
              <div className="lf-item" key={f.t}>
                <span className={"lf-icon" + (f.he ? " lf-icon--he" : "")} aria-hidden="true">{f.ic}</span>
                <div className="lf-text">
                  <strong>{f.t}</strong>
                  <p>{f.d}</p>
                </div>
              </div>
            ))}
          </div>
        </Reveal>
      </section>
      </>}

      <footer className="landing-footer">
        <div className="landing-footer-inner">
          <span className="footer-dedication" lang="he" translate="no" dir="rtl">לרפואת יעקב בן דינה · לעילוי נשמת אהרן בן יהודה ואהרן בן יוסף</span>
          <a className="footer-about" href="about.html">Credits</a>
          {/* The unmarked way into the raw data view (shared/raw_data_view.jsx).
              It looks like plain text and is skipped by the keyboard on purpose. */}
          <button type="button" className="lf-version" tabIndex={-1}
            onClick={() => window.location.assign("?view=data")}>v{PLATFORM_VERSION}</button>
        </div>
      </footer>

      <DafPicker open={cmdOpen} moduleId={last ? last.mod.id : null} currentDaf={null} onClose={closePicker} onPick={openPage}/>
      <HelpOverlay open={helpOpen} onClose={() => setHelpOpen(false)} />
    </div>
  );
}

// The reading theme: the reader's own choice, or the device setting.
const DARK_QUERY = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
function applyTheme(theme) {
  const dark = theme === "dark" || (theme !== "light" && !!(DARK_QUERY && DARK_QUERY.matches));
  document.documentElement.setAttribute("data-mode", dark ? "dark" : "light");
  const meta = document.querySelector('meta[name="color-scheme"]');
  if (meta) meta.content = dark ? "dark" : "light";
}

// =============================================================================
// MOUNT — dynamic module loading
// =============================================================================
(function() {
  const qp = new URLSearchParams(window.location.search);
  const moduleId = qp.get("module");

  // Same colors and same theme choice as the reader.
  function renderLanding() {
    const theme = LS.get("mysugya:tweaks", {}).theme;
    const paint = () => applyTheme(theme);
    paint();
    if (DARK_QUERY && theme !== "dark" && theme !== "light") DARK_QUERY.addEventListener("change", paint);
    document.documentElement.classList.add("on-landing");
    const rootEl = ReactDOM.createRoot(document.getElementById("root"));
    rootEl.render(<LandingPage/>);
  }

  function showRootError(msg) {
    const root = document.getElementById("root");
    const p = document.createElement("p");
    p.style.cssText = "padding:2rem;font-family:sans-serif;color:#c00";
    p.textContent = msg;
    root.replaceChildren(p);
  }

  if (qp.get("view") === "data") {
    window.MySugyaRawData.mount({
      modules: MYSUGYA_MANIFEST, moduleId, load: loadModuleData, read: readModuleGlobals, onError: showRootError,
    });
    return;
  }

  if (!moduleId) {
    renderLanding();
    return;
  }

  const mod = MYSUGYA_MANIFEST.find(function(m) { return m.id === moduleId; });

  if (!mod) {
    renderLanding();
    return;
  }

  if (typeof mod.dataScript !== "string" || !mod.dataScript) {
    showRootError("Module \"" + mod.id + "\" is missing a dataScript path.");
    return;
  }
  // Same allowlist as the landing-page loader, checked before any script
  // element exists (pipeline review 2026-12-11: this path skipped it).
  if (!isAllowedModuleDataScript(mod)) {
    showRootError("Module \"" + mod.id + "\" has a dataScript path outside modules/<id>/learning_data.js.");
    return;
  }

  // Before the data loads, so a dark screen does not flash white first.
  applyTheme(LS.get("mysugya:tweaks", {}).theme);

  function renderReader() {
    const rootEl = ReactDOM.createRoot(document.getElementById("root"));
    rootEl.render(<App/>);
  }

  function loadComplete() {
    const s = document.createElement("script");
    s.src = mod.dataScript + "?v=" + (mod.dataVersion || "1");
    s.onload = function() {
      if (typeof TRACTATE_META === "undefined" || typeof DAF_CONTENT === "undefined" ||
          typeof PERAKIM === "undefined" || typeof DAF_INDEX === "undefined") {
        showRootError("Module \"" + mod.id + "\" loaded but required globals are missing. Check " + mod.dataScript + ".");
        return;
      }
      if (!TRACTATE_META || !TRACTATE_META.id) {
        showRootError("Module \"" + mod.id + "\" has malformed TRACTATE_META. Check " + mod.dataScript + ".");
        return;
      }
      if (TRACTATE_META.id !== mod.id) {
        showRootError("Module \"" + mod.id + "\" received the data of another tractate. Check " + mod.dataScript + ".");
        return;
      }
      let running = null;
      for (const d of (DAF_INDEX || [])) {
        const content = DAF_CONTENT[d.id];
        if (!content) continue;
        applyEnCorrections(content, TRACTATE_META.enCorrections);
        running = applyPrintedLineKinds(content, running);
      }
      renderReader();
    };
    s.onerror = function() {
      showRootError("Failed to load module data: " + mod.dataScript);
    };
    document.head.appendChild(s);
  }

  if (!mod.split || qp.get("data") === "full") {
    loadComplete();
    return;
  }
  loadModuleIndex(mod).then(idx => {
    DAF_PARTS = idx;
    // The same names the complete file defines.
    Object.assign(window, { TRACTATE_META: idx.meta, PERAKIM: idx.perakim, DAF_INDEX: idx.dafIndex, DAF_CONTENT: {}, DATA_VERSION: idx.dataVersion });
    renderReader();
  }).catch(err => {
    // The parts are an optimization: without them the complete file still works.
    console.warn("[MySugya] index failed, loading the complete file:", err && err.message);
    if (!DAF_PARTS) loadComplete();
  });
})();
