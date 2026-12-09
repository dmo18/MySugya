#!/usr/bin/env python3
"""Representation-only migration of sugyot[*].relatedSugyot to the canonical
object form.

Canonical form (see shared/schema_map.js and
docs/reports/yoma-enrichment-contract-decision.md):

    { "daf": "<daf of the target>", "sugyaId": "<resolving sugya id>", "reason"?: "<prose>" }

The legacy form is a bare sugya id string. This script converts every bare
string that resolves to a real sugya in the module into
{ "daf": <that sugya's daf>, "sugyaId": <the id> }. Nothing else is touched:
objects already in canonical form, their reasons, element order, and every
other field stay byte-identical. A string that does not resolve is left as
it is and reported; it is never guessed at or dropped.

Run on an enrichment-schema-migration branch whose manifest declares
--migration-kind related-sugyot, then rebuild learning_data.js and rebind
certificates with scripts/migrate_enrichment_schema_certifications.py.

Usage:
    python3 scripts/apply_related_sugyot_migration.py --module yoma [--check]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SUGYA_ID_DAF = re.compile(r"^[a-z0-9]+-(\d+)([ab])-s\d+$")


def learning_files(module: str) -> list[pathlib.Path]:
    return sorted((ROOT / "modules" / module / "assets" / "learning" / module).glob("*.learning.json"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", default="yoma")
    ap.add_argument("--check", action="store_true",
                    help="report what would change and exit 1 if anything would; write nothing")
    args = ap.parse_args()

    files = learning_files(args.module)
    docs = {p: json.loads(p.read_text(encoding="utf-8")) for p in files}
    sugya_daf = {}
    for p, doc in docs.items():
        for s in doc.get("sugyot", []):
            sugya_daf[s["id"]] = doc.get("daf") or p.name.split(".")[0]

    converted = unresolved = 0
    touched = []
    for p, doc in docs.items():
        changed = False
        for s in doc.get("sugyot", []):
            related = s.get("relatedSugyot")
            if not isinstance(related, list):
                continue
            for i, value in enumerate(related):
                if not isinstance(value, str):
                    continue
                m = SUGYA_ID_DAF.match(value)
                if value in sugya_daf and m and sugya_daf[value] == f"{int(m.group(1))}{m.group(2)}":
                    related[i] = {"daf": sugya_daf[value], "sugyaId": value}
                    converted += 1
                    changed = True
                else:
                    unresolved += 1
                    print(f"UNRESOLVED {s['id']} relatedSugyot[{i}] = {value!r} (left unchanged)")
        if changed:
            touched.append(p)
            if not args.check:
                p.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    mode = "would convert" if args.check else "converted"
    print(f"{mode} {converted} legacy related-sugya id(s) in {len(touched)} daf file(s); "
          f"{unresolved} unresolved string(s) left unchanged")
    if args.check and converted:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
