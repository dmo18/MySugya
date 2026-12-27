/* ============================================
   My Sugya - raw data view (?view=data)
   ============================================
   A read-only browser for everything stored in a tractate's data file
   (modules/<id>/learning_data.js). It is opened from the version number in the
   footer of the main page and is linked from nowhere else.

   It is out of sight, not protected: the site is public, and so is the data
   file that every reader's browser downloads. Never show anything here that is
   not already in that file.

   Values are shown as stored. The reader's own adjustments (corrected English,
   withheld rulings) are not applied, and nothing here writes to the data.

   Loaded before app.jsx, which calls window.MySugyaRawData.mount. The whole
   file is one function scope because the development shell runs every script
   in one shared global scope.
   ============================================ */
(function () {
  const { useState, useEffect, useMemo, useRef, useCallback } = React;

  const RESULT_STEP = 100;
  const DISTINCT_LIMIT = 40;
  const TABS = [["pages", "Pages"], ["fields", "Fields"], ["tractate", "Tractate info"]];

  // Which part of shared/schema_map.js describes the fields of each kind of record.
  const SCHEMA_GROUPS = {
    "": "daf",
    "sugyot[]": "sugya",
    "sugyot[].display": "display",
    "sugyot[].learning": "learning",
    "sugyot[].lines[]": "line",
    "sugyot[].argumentFlow[]": "argumentFlow",
    "sugyot[].visualizableElements[]": "visualizableElements",
    "rashiLines[]": "rashiLine",
  };

  // ----- data helpers ------------------------------------------------------
  const isObject = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
  const isSimple = (v) => v === null || typeof v !== "object";
  const isSimpleList = (v) => Array.isArray(v) && v.every(isSimple);
  const isRecordList = (v) => Array.isArray(v) && v.length > 0 && v.every(isObject);
  const isEmpty = (v) =>
    v === undefined || v === null || v === "" ||
    (typeof v === "object" && Object.keys(v).length === 0);
  const joinPath = (base, key) => (base ? base + "." + key : key);
  const toPattern = (path) => path.replace(/\[\d+\]/g, "[]");
  const hasHebrew = (s) => /[\u05D0-\u05EA]/.test(s);
  const plural = (n, word) => n.toLocaleString() + " " + word + (n === 1 ? "" : "s");

  // Calls visit(record, path, pattern) for every object inside a daf.
  function walkRecords(value, visit, path = "", pattern = "") {
    if (Array.isArray(value)) {
      value.forEach((v, i) => {
        if (!isSimple(v)) walkRecords(v, visit, path + "[" + i + "]", pattern + "[]");
      });
    } else if (isObject(value)) {
      visit(value, path, pattern);
      for (const key of Object.keys(value)) {
        if (!isSimple(value[key])) {
          walkRecords(value[key], visit, joinPath(path, key), joinPath(pattern, key));
        }
      }
    }
  }

  // Every field that occurs anywhere in the tractate, grouped by the record it sits in.
  function buildFieldIndex(content, dafIds) {
    const groups = new Map();
    for (const daf of dafIds) {
      walkRecords(content[daf], (record, path, pattern) => {
        let group = groups.get(pattern);
        if (!group) groups.set(pattern, group = { pattern, records: 0, fields: new Map() });
        group.records++;
        for (const key of Object.keys(record)) {
          let field = group.fields.get(key);
          if (!field) {
            field = { key, path: joinPath(pattern, key), group: pattern, filled: 0 };
            group.fields.set(key, field);
          }
          if (!isEmpty(record[key])) field.filled++;
        }
      });
    }
    return groups;
  }

  // Each record that can carry the field, with its value there (undefined when absent).
  function collectField(content, dafIds, field) {
    const rows = [];
    for (const daf of dafIds) {
      walkRecords(content[daf], (record, path, pattern) => {
        if (pattern === field.group) {
          rows.push({ daf, path: joinPath(path, field.key), value: record[field.key] });
        }
      });
    }
    return rows;
  }

  const stripTags = (s) => s.replace(/<\/?[a-z][^>]*>/gi, "");

  // Search form of a text: no nikud or cantillation, lower case, straight quotes.
  function foldChar(c) {
    if (c === "\u05BE" || c === "\n") return " ";
    if (/[\u0591-\u05C7]/.test(c)) return "";
    if (/[\u2018\u2019\u05F3]/.test(c)) return "'";
    if (/[\u201C\u201D\u05F4]/.test(c)) return '"';
    const lower = c.toLowerCase();
    return lower.length === 1 ? lower : c;
  }
  const fold = (s) =>
    s.toLowerCase()
      .replace(/[\u05BE\n]/g, " ")
      .replace(/[\u0591-\u05C7]/g, "")
      .replace(/[\u2018\u2019\u05F3]/g, "'")
      .replace(/[\u201C\u201D\u05F4]/g, '"');

  function buildSearchIndex(content, dafIds) {
    const entries = [];
    const add = (daf, path, value) => {
      if (Array.isArray(value)) value.forEach((v, i) => add(daf, path + "[" + i + "]", v));
      else if (isObject(value)) Object.keys(value).forEach((k) => add(daf, joinPath(path, k), value[k]));
      else if (typeof value === "string" && value) {
        const text = stripTags(value);
        entries.push({ daf, path, text, folded: fold(text) });
      }
    };
    for (const daf of dafIds) add(daf, "", content[daf]);
    return entries;
  }

  // The part of a text around the first match, split as [before, match, after].
  function snippet(text, query) {
    let folded = "";
    const at = [];
    for (let i = 0; i < text.length; i++) {
      const c = foldChar(text[i]);
      if (c) { folded += c; at.push(i); }
    }
    at.push(text.length);
    const hit = folded.indexOf(query);
    if (hit < 0) return [text.slice(0, 160), "", ""];
    const start = at[hit], end = at[hit + query.length];
    const from = Math.max(0, start - 70), to = Math.min(text.length, end + 110);
    return [
      (from > 0 ? "\u2026" : "") + text.slice(from, start),
      text.slice(start, end),
      text.slice(end, to) + (to < text.length ? "\u2026" : ""),
    ];
  }

  function schemaEntry(field) {
    if (typeof LEARNING_SCHEMA_MAP === "undefined") return null;
    const group = LEARNING_SCHEMA_MAP[SCHEMA_GROUPS[field.group]];
    return (group && group[field.key]) || null;
  }

  // ----- values ------------------------------------------------------------

  // Stored text. Bold and italic tags are drawn; every other character is literal.
  function RawText({ value }) {
    if (typeof value !== "string") return <span className="rd-code">{String(value)}</span>;
    const parts = value.split(/(<\/?(?:b|strong|i|em)>)/i);
    let bold = false, italic = false;
    const out = [];
    parts.forEach((part, i) => {
      const tag = part.match(/^<(\/?)(b|strong|i|em)>$/i);
      if (tag) {
        if (/^(b|strong)$/i.test(tag[2])) bold = !tag[1]; else italic = !tag[1];
        return;
      }
      if (!part) return;
      const text = italic ? <i key={i}>{part}</i> : part;
      out.push(bold ? <b key={i}>{text}</b> : <React.Fragment key={i}>{text}</React.Fragment>);
    });
    const rtl = hasHebrew(value) && !/[a-z]/i.test(stripTags(value));
    return (
      <span className={"rd-text" + (rtl ? " rd-text--he" : "")} dir={rtl ? "rtl" : "auto"} lang={rtl ? "he" : undefined}>
        {out}
      </span>
    );
  }

  function Empty({ missing }) {
    return <span className="rd-empty">{missing ? "not there" : "empty"}</span>;
  }

  // A value small enough to sit in one row or cell.
  function InlineValue({ value }) {
    if (isEmpty(value)) return <Empty missing={value === undefined} />;
    if (isSimple(value)) return <RawText value={value} />;
    if (isSimpleList(value)) {
      const prose = value.some((v) => typeof v === "string" && v.includes(" "));
      return (
        <ul className={prose ? "rd-list" : "rd-list rd-list--short"}>
          {value.map((v, i) => <li key={i}><RawText value={v} /></li>)}
        </ul>
      );
    }
    if (Array.isArray(value)) {
      return (
        <ol className="rd-nested">
          {value.map((v, i) => <li key={i}><InlineValue value={v} /></li>)}
        </ol>
      );
    }
    return (
      <dl className="rd-mini">
        {Object.keys(value).map((k) => (
          <div key={k}><dt>{k}</dt><dd><InlineValue value={value[k]} /></dd></div>
        ))}
      </dl>
    );
  }

  function FieldName({ path, name, onField }) {
    if (!onField) return <span className="rd-key">{name}</span>;
    return (
      <button type="button" className="rd-key rd-key--link" title={"See " + name + " on every page"}
        onClick={() => onField(toPattern(path))}>{name}</button>
    );
  }

  // Records as a table. Columns that hold one same value in every row are listed once above it.
  function RecordTable({ rows, path, rowPath, rowLabel, onField }) {
    const columns = [];
    for (const row of rows) for (const k of Object.keys(row)) if (!columns.includes(k)) columns.push(k);
    const constant = rows.length < 3 ? [] : columns.filter((k) => {
      const first = JSON.stringify(rows[0][k]);
      return first !== undefined && first.length < 80 && rows.every((r) => JSON.stringify(r[k]) === first);
    });
    const shown = columns.filter((k) => !constant.includes(k));
    return (
      <div className="rd-tablewrap">
        {constant.length > 0 && (
          <p className="rd-constant">
            Same in all {rows.length} rows:{" "}
            {constant.map((k, i) => (
              <span key={k}>{i > 0 && ", "}<span className="rd-key">{k}</span>{" "}
                {isEmpty(rows[0][k]) ? <Empty /> : isSimple(rows[0][k]) ? String(rows[0][k]) : JSON.stringify(rows[0][k])}</span>
            ))}
          </p>
        )}
        <table className="rd-table">
          <thead>
            <tr>
              <th scope="col">{rowLabel ? "key" : "#"}</th>
              {shown.map((k) => (
                <th scope="col" key={k}><FieldName path={joinPath(path + "[]", k)} name={k} onField={onField} /></th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr key={i} data-path={rowPath(i)}>
                <th scope="row">{rowLabel ? rowLabel(i) : i + 1}</th>
                {shown.map((k) => (
                  <td key={k} data-label={k} data-path={joinPath(rowPath(i), k)}
                    className={typeof row[k] === "string" && row[k].length > 40 ? "rd-wide" : undefined}>
                    <InlineValue value={row[k]} />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  // A complex value under its own heading.
  function Block({ name, path, value, fieldIndex, onField }) {
    let body, count = null;
    if (isRecordList(value)) {
      count = value.length;
      body = <RecordTable rows={value} path={path} rowPath={(i) => path + "[" + i + "]"} onField={onField} />;
    } else if (isObject(value)) {
      const keys = Object.keys(value);
      if (keys.length > 3 && keys.every((k) => isObject(value[k]))) {
        count = keys.length;
        body = <RecordTable rows={keys.map((k) => value[k])} path={path}
          rowPath={(i) => joinPath(path, keys[i])} rowLabel={(i) => keys[i]} onField={onField} />;
      } else {
        body = <RawRecord record={value} path={path} fieldIndex={fieldIndex} onField={onField} />;
      }
    } else {
      body = <InlineValue value={value} />;
    }
    return (
      <section className="rd-block" data-path={path}>
        <h3 className="rd-block-title">
          <FieldName path={path} name={name} onField={onField} />
          {count !== null && <span className="rd-count">{count}</span>}
        </h3>
        {body}
      </section>
    );
  }

  // One record: its short fields as a list, then each larger field under its own heading.
  function RawRecord({ record, path, skip = [], fieldIndex, onField }) {
    const keys = Object.keys(record).filter((k) => !skip.includes(k));
    const inline = keys.filter((k) => isEmpty(record[k]) || isSimple(record[k]) ||
      (isSimpleList(record[k]) && record[k].length <= 30));
    const group = fieldIndex && fieldIndex.get(toPattern(path));
    const absent = group ? [...group.fields.keys()].filter((k) => !(k in record)) : [];
    return (
      <>
        {inline.length > 0 && (
          <dl className="rd-fields">
            {inline.map((k) => (
              <div className="rd-field" key={k} data-path={joinPath(path, k)}>
                <dt><FieldName path={joinPath(path, k)} name={k} onField={onField} /></dt>
                <dd><InlineValue value={record[k]} /></dd>
              </div>
            ))}
          </dl>
        )}
        {keys.filter((k) => !inline.includes(k)).map((k) => (
          <Block key={k} name={k} path={joinPath(path, k)} value={record[k]} fieldIndex={fieldIndex} onField={onField} />
        ))}
        {absent.length > 0 && (
          <p className="rd-absent">Used on other pages but not stored here: {absent.join(", ")}</p>
        )}
      </>
    );
  }

  function Section({ title, detail, open, path, children }) {
    return (
      <details className="rd-section" open={open} data-path={path}>
        <summary>
          <span className="rd-section-title">{title}</span>
          {detail && <span className="rd-section-detail">{detail}</span>}
        </summary>
        <div className="rd-section-body">{children}</div>
      </details>
    );
  }

  function CopyButton({ value }) {
    const [state, setState] = useState("");
    useEffect(() => {
      if (!state) return undefined;
      const t = setTimeout(() => setState(""), 2000);
      return () => clearTimeout(t);
    }, [state]);
    const copy = () => {
      const done = navigator.clipboard
        ? navigator.clipboard.writeText(JSON.stringify(value, null, 2))
        : Promise.reject(new Error("no clipboard"));
      done.then(() => setState("Copied"), () => setState("Copy failed"));
    };
    return <button type="button" className="rd-btn" onClick={copy} aria-live="polite">{state || "Copy as JSON"}</button>;
  }

  // ----- Pages tab ---------------------------------------------------------
  function PageIndex({ chapters, daf, onDaf }) {
    const current = useRef(null);
    useEffect(() => {
      const el = current.current, box = el && el.closest(".rd-side");
      if (!box) return;
      const top = el.getBoundingClientRect().top - box.getBoundingClientRect().top;
      if (top < 0 || top > box.clientHeight - 40) box.scrollTop += top - box.clientHeight / 2;
    }, [daf]);
    return (
      <nav className="rd-side" aria-label="Pages">
        {chapters.map((c) => (
          <div className="rd-chapter" key={c.n}>
            <h2>{c.title}</h2>
            <div className="rd-dafgrid">
              {c.dafs.map((d) => (
                <button type="button" key={d.id} title={d.topic} ref={d.id === daf ? current : null}
                  aria-current={d.id === daf ? "page" : undefined} onClick={() => onDaf(d.id)}>{d.id}</button>
              ))}
            </div>
          </div>
        ))}
      </nav>
    );
  }

  function PageView({ mod, data, daf, at, chapters, fieldIndex, onDaf, onField }) {
    const page = data.content[daf];
    const ids = data.dafIds, pos = ids.indexOf(daf);
    const [exact, setExact] = useState(false);
    const body = useRef(null);
    const entry = data.dafIndex.find((d) => d.id === daf);

    // Arriving from a search result or a field list: open the way to the value and show it.
    useEffect(() => {
      if (!at || exact || !body.current) return undefined;
      let path = at, target = null;
      while (path && !target) {
        target = body.current.querySelector('[data-path="' + CSS.escape(path) + '"]');
        if (!target) path = path.replace(/(\.[^.[\]]+|\[\d+\]|^[^.[\]]+)$/, "");
      }
      if (!target) return undefined;
      for (let el = target; el && el !== body.current; el = el.parentElement) {
        if (el.tagName === "DETAILS") el.open = true;
      }
      target.scrollIntoView({ block: "center" });
      target.classList.add("rd-found");
      return () => target.classList.remove("rd-found");
    }, [at, daf, exact]);

    const setAll = (open) => {
      body.current.querySelectorAll("details").forEach((d) => { d.open = open; });
    };
    const lists = Object.keys(page).filter((k) => k !== "sugyot" && isRecordList(page[k]));
    return (
      <>
        <div className="rd-pagepick">
          <label>Page{" "}
            <select value={daf} onChange={(e) => onDaf(e.target.value)}>
              {chapters.map((c) => (
                <optgroup key={c.n} label={c.title}>
                  {c.dafs.map((d) => <option key={d.id} value={d.id}>{d.id}</option>)}
                </optgroup>
              ))}
            </select>
          </label>
        </div>
        <header className="rd-head">
          <div className="rd-head-text">
            <h1>{data.meta.title} {daf}</h1>
            {entry && entry.topic && <p>{entry.topic}</p>}
          </div>
          <div className="rd-actions">
            <button type="button" className="rd-btn" disabled={pos <= 0} onClick={() => onDaf(ids[pos - 1])}>Previous page</button>
            <button type="button" className="rd-btn" disabled={pos >= ids.length - 1} onClick={() => onDaf(ids[pos + 1])}>Next page</button>
            <a className="rd-btn" href={"?module=" + mod.id + "&daf=" + daf}>Open in reader</a>
          </div>
        </header>
        <div className="rd-toolbar">
          <label className="rd-check">
            <input type="checkbox" checked={exact} onChange={(e) => setExact(e.target.checked)} /> Exact JSON
          </label>
          <CopyButton value={page} />
          {!exact && <button type="button" className="rd-btn" onClick={() => setAll(true)}>Open all</button>}
          {!exact && <button type="button" className="rd-btn" onClick={() => setAll(false)}>Close all</button>}
        </div>
        {exact ? <pre className="rd-json" dir="ltr">{JSON.stringify(page, null, 2)}</pre> : (
          <div ref={body} key={daf}>
            <Section title="Page fields" open>
              <RawRecord record={page} path="" skip={["sugyot", ...lists]} fieldIndex={fieldIndex} onField={onField} />
            </Section>
            {page.sugyot.map((s, i) => (
              <Section key={s.id} path={"sugyot[" + i + "]"} open={i === 0}
                title={"Sugya " + s.sugyaNumber + ": " + ((s.display && s.display.title) || s.id)}
                detail={plural((s.lines || []).length, "line")}>
                <RawRecord record={s} path={"sugyot[" + i + "]"} fieldIndex={fieldIndex} onField={onField} />
              </Section>
            ))}
            {lists.map((k) => (
              <Section key={k} path={k} title={k} detail={plural(page[k].length, "row")}>
                <RecordTable rows={page[k]} path={k} rowPath={(i) => k + "[" + i + "]"} onField={onField} />
              </Section>
            ))}
          </div>
        )}
      </>
    );
  }

  // ----- Fields tab --------------------------------------------------------
  const groupTitle = (pattern) => pattern || "page";

  function FieldList({ fieldIndex, field, onField }) {
    const [filter, setFilter] = useState("");
    const needle = filter.trim().toLowerCase();
    const groups = [...fieldIndex.values()]
      .map((g) => ({ ...g, list: [...g.fields.values()].filter((f) => f.path.toLowerCase().includes(needle)) }))
      .filter((g) => g.list.length);
    return (
      <nav className={"rd-side rd-side--fields" + (field ? " rd-side--picked" : "")} aria-label="Fields">
        <input type="search" className="rd-input" placeholder="Filter field names" aria-label="Filter field names"
          value={filter} onChange={(e) => setFilter(e.target.value)} />
        {groups.map((g) => (
          <div className="rd-fieldgroup" key={g.pattern}>
            <h2>{groupTitle(g.pattern)}</h2>
            {g.list.map((f) => (
              <button type="button" key={f.path} aria-current={field && f.path === field.path ? "page" : undefined}
                onClick={() => onField(f.path)}>
                <span>{f.key}</span>
                <span className="rd-fill">{f.filled === g.records ? "all" : f.filled.toLocaleString() + " of " + g.records.toLocaleString()}</span>
              </button>
            ))}
          </div>
        ))}
        {!groups.length && <p className="rd-note">No field name contains "{filter}".</p>}
      </nav>
    );
  }

  function FieldView({ data, field, schemaReady, onPlace, onBack }) {
    const [filter, setFilter] = useState("");
    const [show, setShow] = useState("filled");
    const [limit, setLimit] = useState(RESULT_STEP);
    const rows = useMemo(() => collectField(data.content, data.dafIds, field), [data, field]);
    const info = schemaReady ? schemaEntry(field) : null;
    const filled = rows.filter((r) => !isEmpty(r.value));
    const blank = rows.length - filled.length;

    const distinct = useMemo(() => {
      const counts = new Map();
      for (const r of rows) {
        for (const v of Array.isArray(r.value) ? r.value : [r.value]) {
          if (!isSimple(v)) return null;
          if (!isEmpty(v)) counts.set(v, (counts.get(v) || 0) + 1);
        }
      }
      if (counts.size < 1 || counts.size > DISTINCT_LIMIT) return null;
      return [...counts].sort((a, b) => b[1] - a[1]);
    }, [rows]);

    const needle = fold(filter.trim());
    const pool = show === "filled" ? filled : rows.filter((r) => isEmpty(r.value));
    const matches = needle
      ? pool.filter((r) => fold(stripTags(isSimple(r.value) ? String(r.value) : JSON.stringify(r.value))).includes(needle))
      : pool;
    return (
      <>
        <button type="button" className="rd-btn rd-back" onClick={onBack}>All fields</button>
        <header className="rd-head">
          <div className="rd-head-text">
            <h1 className="rd-code">{field.path}</h1>
            {info && <p>{info.purpose}</p>}
            {info && info.notes && <p className="rd-note">{info.notes}</p>}
          </div>
        </header>
        <p className="rd-summary">
          Filled in {filled.length.toLocaleString()} of {plural(rows.length, "place")}
          {blank > 0 ? ", empty or not there in " + blank.toLocaleString() + "." : "."}
        </p>
        {distinct && (
          <div className="rd-distinct">
            <h2>{plural(distinct.length, "different value")}</h2>
            <ul>
              {distinct.map(([v, n]) => (
                <li key={String(v)}>
                  <button type="button" onClick={() => { setShow("filled"); setFilter(String(v)); setLimit(RESULT_STEP); }}>
                    <span dir="auto">{String(v)}</span><span className="rd-fill">{n.toLocaleString()}</span>
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}
        <div className="rd-toolbar">
          <input type="search" className="rd-input" placeholder="Filter these values" aria-label="Filter these values"
            value={filter} onChange={(e) => { setFilter(e.target.value); setLimit(RESULT_STEP); }} />
          {blank > 0 && (
            <select className="rd-input" aria-label="Which places to list" value={show}
              onChange={(e) => { setShow(e.target.value); setLimit(RESULT_STEP); }}>
              <option value="filled">Filled in ({filled.length.toLocaleString()})</option>
              <option value="blank">Empty or not there ({blank.toLocaleString()})</option>
            </select>
          )}
        </div>
        {matches.length === 0 && <p className="rd-note">Nothing here matches.</p>}
        <ul className="rd-results">
          {matches.slice(0, limit).map((r) => (
            <li key={r.daf + r.path}>
              <button type="button" className="rd-place" onClick={() => onPlace(r.daf, r.path)}>
                <b>{r.daf}</b> <span className="rd-code">{r.path}</span>
              </button>
              <div className="rd-result-value">
                {isSimple(r.value) || isEmpty(r.value) || isSimpleList(r.value)
                  ? <InlineValue value={r.value} />
                  : <span className="rd-note">{Array.isArray(r.value)
                      ? plural(r.value.length, "row") : plural(Object.keys(r.value).length, "field")}</span>}
              </div>
            </li>
          ))}
        </ul>
        <More shown={Math.min(limit, matches.length)} total={matches.length} onMore={() => setLimit(limit + RESULT_STEP)} />
      </>
    );
  }

  function More({ shown, total, onMore }) {
    if (shown >= total) return null;
    return (
      <p className="rd-more">
        Showing {shown.toLocaleString()} of {total.toLocaleString()}.{" "}
        <button type="button" className="rd-btn" onClick={onMore}>Show more</button>
      </p>
    );
  }

  // ----- Search ------------------------------------------------------------
  function SearchView({ data, query, onPlace }) {
    const [limit, setLimit] = useState(RESULT_STEP);
    const [pattern, setPattern] = useState("");
    const index = useMemo(() => buildSearchIndex(data.content, data.dafIds), [data]);
    const needle = fold(query.trim());
    const hits = useMemo(() => index.filter((e) => e.folded.includes(needle)), [index, needle]);
    const fields = useMemo(() => {
      const counts = new Map();
      for (const h of hits) {
        const p = toPattern(h.path);
        counts.set(p, (counts.get(p) || 0) + 1);
      }
      return [...counts].sort((a, b) => b[1] - a[1]);
    }, [hits]);
    useEffect(() => { setLimit(RESULT_STEP); setPattern(""); }, [needle]);
    const shown = pattern ? hits.filter((h) => toPattern(h.path) === pattern) : hits;
    return (
      <>
        <header className="rd-head">
          <div className="rd-head-text">
            <h1>{plural(hits.length, "result")} for "<span dir="auto">{query.trim()}</span>"</h1>
            <p>Every field of every page of {data.meta.title}. Vowel marks and capital letters are ignored.</p>
          </div>
        </header>
        {fields.length > 1 && (
          <div className="rd-toolbar">
            <select className="rd-input" aria-label="Limit to one field" value={pattern}
              onChange={(e) => { setPattern(e.target.value); setLimit(RESULT_STEP); }}>
              <option value="">All fields</option>
              {fields.map(([p, n]) => <option key={p} value={p}>{p} ({n.toLocaleString()})</option>)}
            </select>
          </div>
        )}
        <ul className="rd-results">
          {shown.slice(0, limit).map((h) => {
            const [before, match, after] = snippet(h.text, needle);
            return (
              <li key={h.daf + h.path}>
                <button type="button" className="rd-place" onClick={() => onPlace(h.daf, h.path)}>
                  <b>{h.daf}</b> <span className="rd-code">{h.path}</span>
                </button>
                <div className="rd-result-value" dir="auto">{before}<mark>{match}</mark>{after}</div>
              </li>
            );
          })}
        </ul>
        <More shown={Math.min(limit, shown.length)} total={shown.length} onMore={() => setLimit(limit + RESULT_STEP)} />
      </>
    );
  }

  // ----- shell -------------------------------------------------------------
  function readAddress(data) {
    const p = new URLSearchParams(window.location.search);
    const daf = p.get("daf");
    const tab = p.get("tab");
    return {
      tab: TABS.some(([id]) => id === tab) ? tab : "pages",
      daf: data.dafIds.includes(daf) ? daf : data.dafIds[0],
      field: p.get("field") || "",
      at: p.get("at") || "",
      q: p.get("q") || "",
    };
  }

  function RawDataView({ mod, modules, data }) {
    const [view, setView] = useState(() => readAddress(data));
    const [schemaReady, setSchemaReady] = useState(typeof LEARNING_SCHEMA_MAP !== "undefined");
    const [typed, setTyped] = useState(view.q);
    const fieldIndex = useMemo(() => buildFieldIndex(data.content, data.dafIds), [data]);

    const chapters = useMemo(() => data.perakim.map((p) => ({
      n: p.n,
      title: "Chapter " + p.n + ": " + p.name_en,
      dafs: data.dafIndex.filter((d) => d.perek === p.n && data.dafIds.includes(d.id)),
    })), [data]);

    const go = useCallback((change, replace) => {
      setView((old) => {
        const next = { ...old, at: "", ...change };
        const p = new URLSearchParams({ view: "data", module: mod.id, tab: next.tab });
        if (next.tab === "pages") p.set("daf", next.daf);
        if (next.tab === "fields" && next.field) p.set("field", next.field);
        if (next.at) p.set("at", next.at);
        if (next.q) p.set("q", next.q);
        const url = "?" + p.toString();
        if (url !== window.location.search) {
          window.history[replace ? "replaceState" : "pushState"](null, "", url);
        }
        return next;
      });
    }, [mod.id]);

    useEffect(() => {
      const onPop = () => { const next = readAddress(data); setView(next); setTyped(next.q); };
      window.addEventListener("popstate", onPop);
      return () => window.removeEventListener("popstate", onPop);
    }, [data]);

    // Search runs shortly after typing stops.
    useEffect(() => {
      if (typed === view.q) return undefined;
      const t = setTimeout(() => go({ q: typed }, true), 250);
      return () => clearTimeout(t);
    }, [typed, view.q, go]);

    useEffect(() => { if (!view.at) window.scrollTo(0, 0); }, [view.tab, view.daf, view.field, view.at]);

    // Field descriptions are optional: the view works without them.
    useEffect(() => {
      if (schemaReady) return;
      const s = document.createElement("script");
      s.src = "shared/schema_map.js";
      s.onload = () => setSchemaReady(true);
      s.onerror = () => console.warn("[MySugya] field descriptions could not be loaded");
      document.head.appendChild(s);
    }, [schemaReady]);

    const openTab = (change) => { setTyped(""); go({ q: "", ...change }); };
    const onDaf = (daf) => openTab({ tab: "pages", daf });
    const onField = (field) => openTab({ tab: "fields", field });
    const onPlace = (daf, at) => openTab({ tab: "pages", daf, at });

    let field = null;
    for (const g of fieldIndex.values()) {
      for (const f of g.fields.values()) if (f.path === view.field) field = f;
    }
    const searching = view.q.trim().length > 1;

    let side = null, body;
    if (searching) {
      body = <SearchView data={data} query={view.q} onPlace={onPlace} />;
    } else if (view.tab === "fields") {
      side = <FieldList fieldIndex={fieldIndex} field={field} onField={onField} />;
      body = field
        ? <FieldView key={field.path} data={data} field={field} schemaReady={schemaReady} onPlace={onPlace}
            onBack={() => openTab({ tab: "fields", field: "" })} />
        : <p className="rd-note rd-pickfield">Pick a field to see what it is for and every value it holds.</p>;
    } else if (view.tab === "tractate") {
      body = (
        <>
          <header className="rd-head"><div className="rd-head-text"><h1>{data.meta.title}</h1></div></header>
          <Section title="TRACTATE_META" detail="settings and lists for the whole tractate" open>
            <RawRecord record={data.meta} path="" />
          </Section>
          <Section title="PERAKIM" detail={plural(data.perakim.length, "chapter")} open>
            <RecordTable rows={data.perakim} path="" rowPath={(i) => "PERAKIM[" + i + "]"} />
          </Section>
          <Section title="DAF_INDEX" detail={plural(data.dafIndex.length, "row")}>
            <RecordTable rows={data.dafIndex} path="" rowPath={(i) => "DAF_INDEX[" + i + "]"} />
          </Section>
        </>
      );
    } else {
      side = <PageIndex chapters={chapters} daf={view.daf} onDaf={onDaf} />;
      body = <PageView mod={mod} data={data} daf={view.daf} at={view.at} chapters={chapters}
        fieldIndex={fieldIndex} onDaf={onDaf} onField={onField} />;
    }

    return (
      <div className="rd">
        <div className="rd-top">
          <a className="rd-home" href="./">My Sugya</a>
          <span className="rd-title">Raw data</span>
          <select className="rd-input" aria-label="Tractate" value={mod.id}
            onChange={(e) => window.location.assign("?view=data&module=" + e.target.value)}>
            {modules.map((m) => <option key={m.id} value={m.id}>{m.title}</option>)}
          </select>
          <input type="search" className="rd-input rd-search" placeholder="Search all the data" aria-label="Search all the data"
            value={typed} onChange={(e) => setTyped(e.target.value)} />
          <div className="rd-tabs" role="group" aria-label="View">
            {TABS.map(([id, label]) => (
              <button type="button" key={id} aria-pressed={!searching && view.tab === id}
                onClick={() => openTab({ tab: id })}>{label}</button>
            ))}
          </div>
          <a className="rd-file" href={mod.dataScript}>Original file</a>
          <a className="rd-file" href="about.html">Credits</a>
        </div>
        <div className={"rd-body" + (side ? " rd-body--side" : "")}>
          {side}
          <main className="rd-main">{body}</main>
        </div>
      </div>
    );
  }

  function mount({ modules, moduleId, load, read, onError }) {
    const mod = modules.find((m) => m.id === moduleId) || modules[0];
    document.title = "Raw data - My Sugya";
    const robots = document.createElement("meta");
    robots.name = "robots";
    robots.content = "noindex, nofollow";
    document.head.appendChild(robots);
    load(mod).then(() => {
      const g = read();
      if (!g.meta || !g.perakim || !g.dafIndex || !g.dafContent) {
        throw new Error("the data file loaded but parts of it are missing");
      }
      if (g.meta.id !== mod.id) throw new Error("the data file belongs to another tractate");
      const data = {
        meta: g.meta,
        perakim: g.perakim,
        dafIndex: g.dafIndex,
        content: g.dafContent,
        dafIds: g.dafIndex.map((d) => d.id).filter((id) => g.dafContent[id]),
      };
      ReactDOM.createRoot(document.getElementById("root"))
        .render(<RawDataView mod={mod} modules={modules} data={data} />);
    }).catch((err) => onError("Could not open the raw data: " + ((err && err.message) || err)));
  }

  window.MySugyaRawData = { mount };
})();
