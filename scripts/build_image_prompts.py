#!/usr/bin/env python3
"""Build infographic image prompts from the canonical sugya knowledge fields.

shared/schema_map.js IMAGE GENERATION POLICY: an image is a rendering of what
is already in the schema. Prompts are generated on demand from argumentFlow,
visualizableElements and learning, and are NEVER stored in learning_data.js or
in the enrichment JSON. This script is that generator. It reads the module's
enrichment through the semantic certification core, so every prompt also
carries the sugya's live certification state.

It only builds prompt text. It does not call any image model, write any image,
or touch module data.

Every content sentence in a prompt is copied from a schema field. The only
words this script adds are the fixed house-style frame and the section labels
around those fields. A sugya with nothing visual to show still gets a prompt
from its argument flow, and is flagged so a person can decide whether an image
is wanted at all.

Usage:
  python3 scripts/build_image_prompts.py --module yoma --sugya yoma-002a-s02
  python3 scripts/build_image_prompts.py --module yoma --daf 2a --format md
  python3 scripts/build_image_prompts.py --module yoma --all --certified-only --out /tmp/prompts.json
  python3 scripts/build_image_prompts.py --module yoma --stats
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from semantic_certification import corpus_status, daf_sort_key, load_corpus  # noqa: E402

PROMPT_BUILDER_VERSION = "1"

# How many argument steps one image can carry before it stops being readable.
MAX_STEPS = 6

# Fixed house style. Presentation only: it names no person, object, ruling or
# event. Change it here, in one place, to restyle every image.
STYLE_FRAME = (
    "Create one clean educational infographic for a Talmud study app. "
    "Flat editorial illustration, warm parchment background, deep ink line work, "
    "one muted accent color, generous spacing, landscape 3:2. "
    "Lay the content out as a clear left-to-right flow that a learner can follow at a glance."
)

RULES = [
    "Show only what this prompt lists. Do not add people, objects, places, events, rulings or reasons that are not listed.",
    "Any words in the image must be copied exactly from the 'Text allowed in the image' list. English only. Do not draw Hebrew or Aramaic lettering.",
    "Do not depict God or any divine figure. Show people respectfully, in simple period dress, without caricature.",
    "Do not show which side of a dispute is right unless the content below says so.",
    "No logos, watermarks, decorative lettering or photographic realism.",
]

ROLE_ORDER = {"anchor": 0, "aha": 1, "contrast": 2, "sequence": 3}


def _clean(value: Any) -> str:
    return re.sub(r"\s+", " ", value).strip() if isinstance(value, str) else ""


def _humanize(value: Any) -> str:
    return re.sub(r"[_-]+", " ", _clean(value))


def visual_elements(sugya: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Authored visualizableElements, most important first.

    Order: explicit priority (1 is highest) when authored, then the authored
    role, then the order the author wrote them in. Nothing is invented: an
    element with no priority or role keeps its authored position after the
    ones that have them.
    """
    out = []
    for position, el in enumerate(sugya.get("visualizableElements") or []):
        if isinstance(el, str):
            el = {"item": el}
        if not isinstance(el, dict):
            continue
        item = _clean(el.get("item")) or _clean(el.get("description"))
        if not item:
            continue
        priority = el.get("priority") if isinstance(el.get("priority"), (int, float)) else None
        out.append({
            "item": item,
            "type": _clean(el.get("type")),
            "label": _clean(el.get("label")),
            "role": _clean(el.get("role")),
            "priority": priority,
            "_position": position,
        })
    out.sort(key=lambda e: (
        e["priority"] if e["priority"] is not None else 10**6,
        ROLE_ORDER.get(e["role"], 99),
        e["_position"],
    ))
    for e in out:
        del e["_position"]
    return out


def argument_steps(sugya: Dict[str, Any]) -> List[Dict[str, str]]:
    out = []
    for step in sugya.get("argumentFlow") or []:
        if not isinstance(step, dict):
            continue
        text = _clean(step.get("text"))
        label = _clean(step.get("label"))
        if not text and not label:
            continue
        out.append({
            "type": _clean(step.get("type")),
            "speaker": _clean(step.get("speaker")),
            "label": label,
            "text": text,
        })
    return out


def build_prompt(module: str, daf: str, doc: Dict[str, Any], sugya: Dict[str, Any], state: str = "") -> Dict[str, Any]:
    """Return the prompt record for one sugya. Pure function of its inputs."""
    display = sugya.get("display") or {}
    learning = sugya.get("learning") or {}
    takeaway = learning.get("takeaway") if isinstance(learning.get("takeaway"), dict) else {}

    title = _clean(display.get("title"))
    ref = _clean(doc.get("canonicalRef")) or _clean(sugya.get("canonicalRef")) or daf
    elements = visual_elements(sugya)
    steps = argument_steps(sugya)
    shown_steps = steps[:MAX_STEPS]

    core_tension = _clean(learning.get("coreTension"))
    core_move = _clean(learning.get("coreMove"))
    resolution = _clean(learning.get("resolution"))
    takeaway_text = _clean(takeaway.get("text"))
    memory_anchor = _clean(learning.get("memoryAnchor"))
    aha = _clean(learning.get("ahaMoment"))

    warnings: List[str] = []
    if not elements:
        warnings.append("no visualizableElements authored: prompt is built from the argument flow only")
    if not steps:
        warnings.append("no argumentFlow authored")
    if len(steps) > MAX_STEPS:
        warnings.append(f"argument flow has {len(steps)} steps; only the first {MAX_STEPS} are shown")
    if not title:
        warnings.append("no display.title")
    if state and state != "CERTIFIED":
        warnings.append(f"sugya is {state}: its content has not passed fresh source-first certification")

    allowed_text: List[str] = []
    for candidate in [title] + [s["label"] for s in shown_steps] + [e["label"] for e in elements if e["label"]]:
        if candidate and candidate not in allowed_text:
            allowed_text.append(candidate)

    lines: List[str] = [STYLE_FRAME, ""]
    lines.append(f"Subject: {title or ref} ({ref}).")
    if core_tension:
        lines.append(f"The problem the image must make clear: {core_tension}")
    if core_move:
        lines.append(f"The key move to put at the visual center: {core_move}")
    if resolution:
        lines.append(f"How it ends: {resolution}")
    if takeaway_text:
        lines.append(f"What the learner should walk away with: {takeaway_text}")
    if memory_anchor:
        lines.append(f"Memory hook to echo in the composition: {memory_anchor}")
    if aha:
        lines.append(f"The surprise to highlight: {aha}")

    if elements:
        lines += ["", "What to draw, most important first:"]
        for i, e in enumerate(elements, 1):
            tags = [t for t in (_humanize(e["type"]), ("role: " + _humanize(e["role"])) if e["role"] else "") if t]
            head = f"{i}. {e['item']}"
            if e["label"]:
                head += f" [label: {e['label']}]"
            if tags:
                head += f" ({'; '.join(tags)})"
            lines.append(head)

    if shown_steps:
        lines += ["", "The argument, in order, one panel or stage per step:"]
        for i, s in enumerate(shown_steps, 1):
            who = f"{s['speaker']}: " if s["speaker"] else ""
            kind = f"[{_humanize(s['type'])}] " if s["type"] else ""
            label = (s["label"] if s["label"][-1] in ".?!:" else s["label"] + ".") + " " if s["label"] else ""
            lines.append(f"{i}. {kind}{label}{who}{s['text']}".rstrip())

    lines += ["", "Text allowed in the image (copy exactly, nothing else):"]
    lines += [f"- {t}" for t in allowed_text] or ["- (none: use no text)"]
    lines += ["", "Rules:"]
    lines += [f"- {r}" for r in RULES]

    alt_bits = [f"Infographic for {ref}: {title}." if title else f"Infographic for {ref}."]
    if elements:
        alt_bits.append("Shows " + "; ".join(e["item"].rstrip(".") for e in elements[:3]) + ".")
    elif shown_steps:
        alt_bits.append("Shows the argument in " + str(len(shown_steps)) + " steps.")

    sid = sugya.get("id")
    return {
        "sugyaId": sid,
        "module": module,
        "daf": daf,
        "ref": ref,
        "title": title,
        "semanticState": state,
        "promptBuilderVersion": PROMPT_BUILDER_VERSION,
        "suggestedFilename": f"{sid}.webp",
        "suggestedAlt": " ".join(alt_bits),
        "elementCount": len(elements),
        "stepCount": len(steps),
        "warnings": warnings,
        "prompt": "\n".join(lines),
    }


def build_prompts(module: str, daf: Optional[str] = None, sugya_id: Optional[str] = None,
                  certified_only: bool = False) -> List[Dict[str, Any]]:
    corpus = load_corpus(module)
    _, details = corpus_status(module)
    rows = sorted(corpus.items(), key=lambda kv: (daf_sort_key(kv[1][0]), kv[0]))
    out = []
    for sid, (sugya_daf, doc, sugya) in rows:
        if sugya_id and sid != sugya_id:
            continue
        if daf and sugya_daf != daf:
            continue
        state = (details.get(sid) or {}).get("state", "")
        if certified_only and state != "CERTIFIED":
            continue
        out.append(build_prompt(module, sugya_daf, doc, sugya, state))
    return out


def to_markdown(records: Iterable[Dict[str, Any]]) -> str:
    parts = []
    for r in records:
        parts.append(f"## {r['ref']}: {r['title'] or r['sugyaId']}")
        parts.append(f"`{r['sugyaId']}` | state: {r['semanticState'] or 'unknown'} | "
                     f"{r['elementCount']} visual elements | {r['stepCount']} argument steps")
        for w in r["warnings"]:
            parts.append(f"> Warning: {w}")
        parts.append("```text\n" + r["prompt"] + "\n```")
        parts.append(f"Suggested alt text: {r['suggestedAlt']}")
        parts.append("")
    return "\n\n".join(parts).rstrip() + "\n"


def stats(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    lengths = [len(r["prompt"]) for r in records]
    by_state: Dict[str, int] = {}
    for r in records:
        by_state[r["semanticState"] or "unknown"] = by_state.get(r["semanticState"] or "unknown", 0) + 1
    return {
        "prompts": len(records),
        "byState": by_state,
        "visualElements": sum(r["elementCount"] for r in records),
        "withoutVisualElements": [r["sugyaId"] for r in records if not r["elementCount"]],
        "overStepLimit": sum(1 for r in records if r["stepCount"] > MAX_STEPS),
        "promptChars": {"min": min(lengths), "max": max(lengths), "mean": round(sum(lengths) / len(lengths))} if lengths else {},
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--module", default="yoma")
    scope = ap.add_mutually_exclusive_group(required=True)
    scope.add_argument("--sugya", help="one sugya id")
    scope.add_argument("--daf", help="every sugya on one daf, e.g. 2a")
    scope.add_argument("--all", action="store_true", help="every sugya in the module")
    scope.add_argument("--stats", action="store_true", help="corpus summary only, no prompts")
    ap.add_argument("--certified-only", action="store_true",
                    help="skip any sugya whose live semantic state is not CERTIFIED")
    ap.add_argument("--format", choices=["json", "md"], default="json")
    ap.add_argument("--out", help="write here instead of stdout (never inside modules/)")
    args = ap.parse_args(argv)

    records = build_prompts(args.module, daf=args.daf, sugya_id=args.sugya, certified_only=args.certified_only)
    if not records and not args.stats:
        print("No sugya matched.", file=sys.stderr)
        return 1
    if args.stats:
        text = json.dumps(stats(records), indent=1, ensure_ascii=False) + "\n"
    elif args.format == "md":
        text = to_markdown(records)
    else:
        text = json.dumps(records, indent=1, ensure_ascii=False) + "\n"

    if args.out:
        out = Path(args.out).resolve()
        repo = Path(__file__).resolve().parent.parent
        if (repo / "modules") in out.parents:
            print("Refusing to write prompts inside modules/: prompts are never stored with module data.", file=sys.stderr)
            return 2
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"Wrote {len(records)} prompt(s) to {out}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
