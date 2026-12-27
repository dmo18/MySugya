/* ============================================
   My Sugya - daf picker and search
   ============================================
   One picker for the home page and the reader: a button for each tractate, its
   perakim, and a grid of daf numbers. The same box searches daf numbers,
   topics and sugya titles in every tractate, and the Hebrew words of the
   Gemara when Hebrew is typed.

   Loaded before app.jsx, which shows window.MySugyaPicker.DafPicker and passes
   in what it needs. The whole file is one function scope because the
   development shell runs every script in one shared global scope.
   ============================================ */
(function () {
  const { useState, useEffect, useMemo, useRef } = React;

  const MAX_ROWS = 40;

  // ----- matching ----------------------------------------------------------
  // English is compared without case or apostrophes, Hebrew without vowels and marks.
  const plain = (s) => String(s || "").toLowerCase().replace(/['’‘"“”]/g, "").replace(/\s+/g, " ").trim();
  const bareHebrew = (s) => String(s || "").replace(/\u05BE/g, " ").replace(/[\u0591-\u05C7]/g, "").replace(/\s+/g, " ").trim();
  const hasHebrew = (s) => /[\u05D0-\u05EA]/.test(s);
  // First tractate wins a tie, so the one on show comes first.
  const named = (mods, text, name) => mods.find(m => text.startsWith(name(m) + " ") || text === name(m));

  // Reads the query: which tractate it names (if any), a daf number, or words.
  function readQuery(query, mods, hebrewNum) {
    let text = query.trim().toLowerCase().replace(/\s+/g, " ");
    const hebrew = hasHebrew(text);
    if (hebrew) text = bareHebrew(text);
    const mod = named(mods, text, m => (hebrew ? bareHebrew(m.title_he) : m.title.toLowerCase()));
    if (mod) text = text.slice((hebrew ? bareHebrew(mod.title_he) : mod.title).length).trim();
    const out = { mod: mod || null, hebrew, text: hebrew ? text : plain(text), n: null, side: null, perek: null };
    if (hebrew) {
      const m = text.replace(/["'״׳]/g, "").match(/^(?:דף )?([א-ת]{1,4})(?:([.:])|(?: עמוד| ע)? ?([אב]))?$/);
      if (m) {
        for (let n = 2; n < 180; n++) if (hebrewNum(n) === m[1]) out.n = n;
        if (out.n) out.side = m[2] ? (m[2] === "." ? "a" : "b") : m[3] ? (m[3] === "א" ? "a" : "b") : null;
      }
    } else {
      const m = text.match(/^(?:daf |page )?(\d{1,3}) ?([ab])?$/);
      if (m) { out.n = Number(m[1]); out.side = m[2] || null; }
      const p = text.match(/^(?:perek|chapter) (\d{1,2})$/);
      if (p) out.perek = Number(p[1]);
    }
    return out;
  }

  // The words around the first match, so a Hebrew result shows why it matched.
  function snippet(text, word) {
    const at = text.indexOf(word);
    if (at < 0) return "";
    const from = Math.max(0, text.lastIndexOf(" ", Math.max(0, at - 25)) + 1);
    const to = text.indexOf(" ", at + word.length + 30);
    return (from > 0 ? "… " : "") + text.slice(from, to < 0 ? undefined : to) + (to < 0 ? "" : " …");
  }

  // Result rows: { mod, daf, sugya, text, he }.
  function search(q, mods, indexes, words) {
    const numbered = []; // the page a number names, always above matches in the text
    const rows = [];
    const tokens = q.text.split(" ").filter(Boolean);
    const all = (hay) => tokens.every(t => hay.includes(t));
    for (const mod of mods) {
      const idx = indexes[mod.id];
      if (!idx || (q.mod && q.mod !== mod)) continue;
      const pages = idx.dafIndex.filter(d => d.status !== "title");
      const add = (d) => rows.push({ mod, daf: d.id, text: d.topic });
      if (q.n) pages.filter(d => parseInt(d.id, 10) === q.n && (!q.side || d.id.endsWith(q.side))).forEach(d => numbered.push({ mod, daf: d.id, text: d.topic }));
      else if (q.perek) pages.filter(d => d.perek === q.perek).forEach(add);
      if ((q.n && !q.hebrew) || q.perek || !tokens.length) {
        if (!tokens.length && q.mod) pages.forEach(add);
        continue;
      }
      if (!q.hebrew) pages.filter(d => all(plain(d.topic))).forEach(add);
      for (const d of pages) {
        for (const [id, title] of idx.sugyot[d.id] || []) {
          const he = q.hebrew && words[mod.id] ? words[mod.id][id] || "" : "";
          if (q.hebrew ? he && all(he) : all(plain(title))) {
            rows.push({ mod, daf: d.id, sugya: id, text: title, he: q.hebrew ? snippet(he, he.includes(q.text) ? q.text : tokens[0]) : "" });
          }
        }
      }
    }
    return numbered.concat(rows);
  }

  // ----- picker ------------------------------------------------------------
  // moduleId and currentDaf: the page on screen, or null on the home page.
  // onPick(mod, daf, sugyaId) opens a page. tools: loadIndex(mod),
  // loadWords(mod), store, gemaraId, hebrewNum.
  function DafPicker({ open, ...rest }) {
    return open ? <OpenPicker {...rest}/> : null;
  }

  function OpenPicker({ onClose, modules, moduleId, currentDaf, onPick, tools }) {
    const first = modules.find(m => m.id === moduleId) || modules[0];
    const [modId, setModId] = useState(first.id);
    const [q, setQ] = useState("");
    const [focusIdx, setFocusIdx] = useState(0);
    const [indexes, setIndexes] = useState({});
    const [words, setWords] = useState({});
    const panelRef = useRef(null);
    const inputRef = useRef(null);

    const searching = !!q.trim();
    const query = useMemo(() => readQuery(q, modules, tools.hebrewNum), [q, modules, tools]);
    const needWords = searching && query.hebrew;

    // The tractate on show loads at once, the others when a search needs them.
    useEffect(() => {
      let alive = true;
      for (const mod of modules) {
        if (!indexes[mod.id] && (searching || mod.id === modId)) {
          tools.loadIndex(mod).then(idx => { if (alive) setIndexes(all => ({ ...all, [mod.id]: idx })); });
        }
        if (needWords && !words[mod.id]) {
          tools.loadWords(mod).then(w => { if (alive) setWords(all => ({ ...all, [mod.id]: w })); });
        }
      }
      return () => { alive = false; };
    }, [modId, searching, needWords]);

    // The phone's Back button closes the picker: opening it is a history step,
    // and closing it any other way takes that step back again.
    const closing = useRef(onClose);
    closing.current = onClose;
    useEffect(() => {
      history.pushState({ picker: true }, "", window.location.href);
      const onPop = () => closing.current();
      window.addEventListener("popstate", onPop);
      return () => window.removeEventListener("popstate", onPop);
    }, []);
    const close = () => { if (history.state && history.state.picker) history.back(); else onClose(); };

    // Focus: the box when there is a real keyboard. On a phone that would cover
    // the grid with the on-screen keyboard, so the panel takes it instead.
    useEffect(() => {
      const before = document.activeElement;
      const touch = window.matchMedia && window.matchMedia("(hover: none)").matches;
      (touch ? panelRef.current : inputRef.current).focus();
      const overflow = document.body.style.overflow;
      document.body.style.overflow = "hidden";
      return () => {
        document.body.style.overflow = overflow;
        if (before && document.contains(before) && typeof before.focus === "function") before.focus({ preventScroll: true });
      };
    }, []);

    const mod = modules.find(m => m.id === modId);
    const idx = indexes[modId];
    const ordered = useMemo(() => [mod, ...modules.filter(m => m !== mod)], [mod, modules]);
    const rows = useMemo(() => (searching ? search(query, ordered, indexes, words) : []), [searching, query, ordered, indexes, words]);
    const loading = searching && modules.some(m => !indexes[m.id] || (needWords && !words[m.id]));
    const shown = rows.slice(0, MAX_ROWS);
    useEffect(() => { setFocusIdx(0); }, [q]);
    useEffect(() => {
      const el = panelRef.current && panelRef.current.querySelector(".modal-row.is-focused");
      if (el) el.scrollIntoView({ block: "nearest" });
    }, [focusIdx]);

    const onKeyDown = (e) => {
      if (e.key === "Escape") { e.stopPropagation(); close(); }
      else if (searching && e.key === "ArrowDown") { e.preventDefault(); setFocusIdx(i => Math.max(0, Math.min(i + 1, shown.length - 1))); }
      else if (searching && e.key === "ArrowUp") { e.preventDefault(); setFocusIdx(i => Math.max(i - 1, 0)); }
      else if (e.key === "Enter" && e.target === inputRef.current) {
        const row = shown[focusIdx];
        if (row) onPick(row.mod, row.daf, row.sugya);
      } else if (e.key === "Tab") {
        const items = [...panelRef.current.querySelectorAll("button, input, summary")].filter(el => el.getClientRects().length);
        const last = items[items.length - 1];
        if (e.shiftKey && (document.activeElement === items[0] || document.activeElement === panelRef.current)) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); items[0].focus(); }
      }
    };

    return (
      <div className="modal-backdrop" onClick={close}>
        <div ref={panelRef} className="modal picker" role="dialog" aria-modal="true" aria-label="Find a daf" tabIndex={-1}
          onClick={e => e.stopPropagation()} onKeyDown={onKeyDown}>
          <div className="modal-search">
            <span aria-hidden="true">⌕</span>
            <input ref={inputRef} value={q} onChange={e => setQ(e.target.value)} dir="auto" enterKeyHint="search"
              placeholder="Daf, topic or word" aria-label="Search by daf, topic or word, in English or Hebrew"/>
            <button type="button" className="picker-close" onClick={close} aria-label="Close">×</button>
          </div>
          {!searching && (
            <div className="picker-mods" role="group" aria-label="Tractate">
              {modules.map(m => (
                <button type="button" key={m.id} className="picker-mod" aria-pressed={m.id === modId} onClick={() => setModId(m.id)}>{m.title}</button>
              ))}
            </div>
          )}
          <div className="modal-list">
            {searching
              ? <Results rows={shown} more={rows.length - shown.length} loading={loading} focusIdx={focusIdx} setFocusIdx={setFocusIdx} onPick={onPick} tools={tools}/>
              : idx
                ? <Grid key={modId} mod={mod} idx={idx} currentDaf={modId === moduleId ? currentDaf : null} onPick={onPick} tools={tools}/>
                : <p className="picker-note" role="status">Loading…</p>}
          </div>
        </div>
      </div>
    );
  }

  function Results({ rows, more, loading, focusIdx, setFocusIdx, onPick, tools }) {
    return (
      <>
        {rows.map((r, i) => (
          <button type="button" key={r.mod.id + r.daf + (r.sugya || "")} className={"modal-row" + (i === focusIdx ? " is-focused" : "")}
            onClick={() => onPick(r.mod, r.daf, r.sugya)} onMouseMove={() => setFocusIdx(i)}>
            <span className="n">{r.mod.title} {r.daf} <span className="n-he" lang="he" translate="no" dir="rtl">{tools.gemaraId(r.daf)}</span></span>
            <span className="t">
              {r.text}
              {r.he && <span className="picker-he" lang="he" translate="no" dir="rtl">{r.he}</span>}
            </span>
          </button>
        ))}
        {more > 0 && <p className="picker-note">{more} more. Add a word to narrow it down.</p>}
        {!rows.length && <p className="picker-note" role="status">{loading ? "Searching…" : "Nothing found. Try a daf number or another word."}</p>}
      </>
    );
  }

  function Grid({ mod, idx, currentDaf, onPick, tools }) {
    const done = new Set(tools.store.get(mod.id + ":completed", []));
    const marked = new Set(tools.store.get(mod.id + ":bookmarks", []));
    const at = currentDaf || tools.store.get(mod.id + ":lastDaf", null);
    const pages = idx.dafIndex.filter(d => d.status !== "title");
    const front = idx.dafIndex.filter(d => d.status === "title");
    const perakim = [...new Set(pages.map(d => d.perek))];
    const here = (pages.find(d => d.id === at) || pages[0] || {}).perek;
    const listRef = useRef(null);
    useEffect(() => {
      const el = listRef.current.querySelector("[aria-current]");
      if (el) el.scrollIntoView({ block: "center" });
    }, []);
    return (
      <div ref={listRef}>
        {perakim.map(n => {
          const own = pages.filter(d => d.perek === n);
          const perek = idx.perakim.find(p => p.n === n);
          const count = own.filter(d => done.has(d.id)).length;
          return (
            <details className="picker-perek" key={n} open={n === here || perakim.length === 1}>
              <summary>
                <span className="pp-name">Perek {n}{perek && perek.name_en ? " · " + perek.name_en : ""}</span>
                <span className="pp-count">{count ? count + " of " + own.length + " done" : own[0].id + " to " + own[own.length - 1].id}</span>
              </summary>
              <div className="picker-grid">
                {own.map(d => (
                  <button type="button" key={d.id} className="picker-daf" title={d.topic} data-done={done.has(d.id) ? "1" : undefined}
                    aria-current={d.id === currentDaf ? "page" : undefined}
                    aria-label={mod.title + " " + d.id + (done.has(d.id) ? ", finished" : "") + (marked.has(d.id) ? ", bookmarked" : "")}
                    onClick={() => onPick(mod, d.id)}>
                    {d.id}{marked.has(d.id) && <span className="picker-star" aria-hidden="true">★</span>}
                  </button>
                ))}
              </div>
            </details>
          );
        })}
        {front.length > 0 && (
          <p className="picker-front">
            {front.map(d => (
              <button type="button" key={d.id} onClick={() => onPick(mod, d.id)}>{d.topic.split(" -- ")[0]}</button>
            ))}
          </p>
        )}
      </div>
    );
  }

  window.MySugyaPicker = { DafPicker, readQuery, search };
})();
