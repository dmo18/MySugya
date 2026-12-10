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
    ap.add_argument("--authorize", action="append", default=[])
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
    Path(args.out).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {args.out}: {args.type} {args.daf}, {len(ids)} sugya(s)")


if __name__ == "__main__":
    main()
