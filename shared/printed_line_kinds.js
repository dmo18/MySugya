/* Mishnah and Gemara labels follow the printed headings: a line from מתני׳ on is
   Mishnah until גמ׳ opens the Gemara, also across the foot of a page. The stored
   kind marks only the heading's own line reliably, so a long Mishnah used to read
   "Gemara" from its second segment on. Lines before the first heading, and any
   other kind, keep what they carry.

   Takes one daf and the heading still running from the daf before it (null at
   the start of a tractate); returns the heading running at its end. The app
   applies it before showing a daf; scripts/split_module_data.mjs only follows it
   (apply: false) to store each daf's starting heading. */
function applyPrintedLineKinds(content, running, apply = true) {
  for (const sugya of ((content && content.sugyot) || [])) {
    for (const line of (sugya.lines || [])) {
      if (!line) continue;
      const opening = String(line.he || "").replace(/<[^>]+>/g, "").replace(/[\u0591-\u05C7]/g, "").trim();
      // A chapter opens its Mishnah in large type with no heading; the English says so.
      const english = String(line.en || "").replace(/<[^>]+>/g, "").trim();
      if (/^מתני[׳'’]/.test(opening) || /^MISHNA:/.test(english)) running = "mishna";
      else if (/^גמ[׳'’]/.test(opening)) running = "gemara";
      if (apply && running && (line.kind === "mishna" || line.kind === "gemara")) line.kind = running;
    }
  }
  return running;
}

/* CommonJS export for Node tooling; harmless as a plain browser script. */
if (typeof module !== "undefined" && module.exports) module.exports = { applyPrintedLineKinds };
