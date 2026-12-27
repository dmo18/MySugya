#!/usr/bin/env python3
"""Generate the manifest used by holistic semantic repair/certification PRs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from semantic_certification import load_corpus


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--daf", required=True)
    ap.add_argument("--type", choices=["semantic-daf-repair", "semantic-daf-certify"], required=True)
    ap.add_argument("--review-id", required=True)
    ap.add_argument("--sugya", action="append", dest="sugya_ids")
    ap.add_argument("--all-sugyot", action="store_true")
    ap.add_argument("--placement-change", action="append", default=[],
                    help="one owner-approved segment placement change in words (a segment moves topic, its printed line "
                         "is renumbered, or a display break moves); repeat per change; needs --authorize "
                         "ownerApprovedSegmentPlacement and --approval")
    ap.add_argument("--rename-line-id", action="append", default=[], metavar="OLD=NEW",
                    help="line id renamed by a printed line renumbering; repeat for each id")
    ap.add_argument("--catchword-row", type=int, metavar="VILNA_LINE",
                    help="the PR also adds the page's missing printed catchword row at this Vilna line (needs --authorize and --approval)")
    ap.add_argument("--structure-change", action="store_true",
                    help="the topic set of this daf changes (split, merge or removal); run AFTER editing the learning file "
                         "and source store; needs --all-sugyot, --authorize sugyaStructureChange, --reason and the ids")
    ap.add_argument("--add-sugya", action="append", default=[], metavar="ID", help="sugya id that is new on this daf")
    ap.add_argument("--remove-sugya", action="append", default=[], metavar="ID", help="sugya id that leaves this daf")
    ap.add_argument("--reason", help="why the topic division changes, from the source (40+ characters)")
    ap.add_argument("--authorize", action="append", default=[])
    ap.add_argument("--missing-segment", metavar="REF=VILNA_LINE",
                    help="the PR also adds the one Sefaria segment no line of the page carries (needs --authorize ownerApprovedMissingSegment and --approval)")
    ap.add_argument("--approval", help="who approved the catchword row and when (the owner's decision, quoted or dated)")
    ap.add_argument("--out", default=".semantic-repair-manifest.json")
    args = ap.parse_args()

    corpus = load_corpus(args.module)
    daf_ids = sorted(sid for sid, (daf, _, _) in corpus.items() if daf == args.daf)
    if not daf_ids:
        raise SystemExit(f"unknown/empty daf {args.daf!r}")
    if args.all_sugyot:
        ids = daf_ids
    else:
        ids = args.sugya_ids or []
        if not ids:
            raise SystemExit("provide --sugya one or more times, or --all-sugyot")
    unknown = sorted(set(ids) - set(daf_ids))
    if unknown:
        raise SystemExit(f"sugya ids not on {args.daf}: {unknown}")

    data = {
        "schemaVersion": "1.0",
        "type": args.type,
        "module": args.module,
        "daf": args.daf,
        "sugyaIds": ids,
        "firstReviewId": args.review_id,
        "policy": {
            "sourceFirst": True,
            "independentSecondPassRequired": True,
            "rawSourceImmutable": True,
            "rashiTranslationsImmutable": True,
            "certificationRegistryRequired": True,
        },
    }
    if args.catchword_row is not None:
        if "ownerApprovedCatchwordRow" not in args.authorize or not (args.approval and len(args.approval.strip()) >= 20):
            raise SystemExit("--catchword-row needs --authorize ownerApprovedCatchwordRow and --approval with the owner's decision")
        if args.type != "semantic-daf-repair" or ids != daf_ids:
            raise SystemExit("--catchword-row needs --type semantic-daf-repair and --all-sugyot")
        data["catchwordRow"] = {"vilnaLine": args.catchword_row, "authorization": "ownerApprovedCatchwordRow", "approval": args.approval.strip()}
        data["policy"]["rawSourceImmutable"] = "except the one catchword row named in catchwordRow"
    if args.missing_segment is not None:
        ref, sep, line = args.missing_segment.partition("=")
        if "ownerApprovedMissingSegment" not in args.authorize or not (args.approval and len(args.approval.strip()) >= 20):
            raise SystemExit("--missing-segment needs --authorize ownerApprovedMissingSegment and --approval with the owner's decision")
        if args.type != "semantic-daf-repair" or ids != daf_ids or not sep or not line.isdigit():
            raise SystemExit("--missing-segment REF=VILNA_LINE needs --type semantic-daf-repair and --all-sugyot")
        if args.catchword_row is not None or args.placement_change or args.rename_line_id or args.structure_change or args.add_sugya or args.remove_sugya:
            raise SystemExit("a missing segment may not share a page with another source store change")
        data["missingSegment"] = {"sefariaRef": ref, "vilnaLine": int(line), "authorization": "ownerApprovedMissingSegment", "approval": args.approval.strip()}
        data["policy"]["rawSourceImmutable"] = "except the one Sefaria segment named in missingSegment"
    if args.placement_change or args.rename_line_id:
        if "ownerApprovedSegmentPlacement" not in args.authorize or not (args.approval and len(args.approval.strip()) >= 20):
            raise SystemExit("--placement-change needs --authorize ownerApprovedSegmentPlacement and --approval with the owner's decision")
        if args.type != "semantic-daf-repair" or ids != daf_ids or not args.placement_change:
            raise SystemExit("segment placement needs --type semantic-daf-repair, --all-sugyot and at least one --placement-change")
        if args.catchword_row is not None:
            raise SystemExit("segment placement and a catchword row may not share one pull request")
        renames = {}
        for item in args.rename_line_id:
            old, sep, new = item.partition("=")
            if not sep or not old or not new:
                raise SystemExit(f"--rename-line-id must be OLD=NEW, got {item!r}")
            renames[old] = new
        data["segmentPlacement"] = {
            "authorization": "ownerApprovedSegmentPlacement",
            "approval": args.approval.strip(),
            "changes": args.placement_change,
            "lineIdRenames": renames,
        }
        data["policy"]["rawSourceImmutable"] = "Hebrew and English letter for letter; segment placement only (segmentPlacement)"
        data["policy"]["rashiTranslationsImmutable"] = "except linkedGemaraLineIds that follow a declared line id rename"
    if args.structure_change or args.add_sugya or args.remove_sugya:
        if "sugyaStructureChange" not in args.authorize or not (args.reason and len(args.reason.strip()) >= 40):
            raise SystemExit("--structure-change needs --authorize sugyaStructureChange and --reason (40+ characters, from the source)")
        if args.type != "semantic-daf-repair" or ids != daf_ids:
            raise SystemExit("--structure-change needs --type semantic-daf-repair and --all-sugyot")
        if args.catchword_row is not None or args.placement_change or args.rename_line_id:
            raise SystemExit("a structure change may not share a pull request with a catchword row or a placement fix")
        if not (args.add_sugya or args.remove_sugya):
            raise SystemExit("--structure-change needs at least one --add-sugya or --remove-sugya")
        missing = sorted(set(args.add_sugya) - set(daf_ids))
        if missing:
            raise SystemExit(f"--add-sugya ids are not on {args.daf} yet (edit the learning file first): {missing}")
        still = sorted(set(args.remove_sugya) & set(corpus))
        if still:
            raise SystemExit(f"--remove-sugya ids are still in the corpus (edit the learning file first): {still}")
        data["sugyaStructure"] = {
            "authorization": "sugyaStructureChange",
            "reason": args.reason.strip(),
            "addedSugyaIds": sorted(args.add_sugya),
            "removedSugyaIds": sorted(args.remove_sugya),
        }
        data["policy"]["rawSourceImmutable"] = "Hebrew and English letter for letter, same segments in the same order; topic grouping only (sugyaStructure)"
    Path(args.out).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {args.out}: {args.type} {args.daf}, {len(ids)} sugya(s)")


if __name__ == "__main__":
    main()
