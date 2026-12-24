#!/usr/bin/env python3
"""
offline_gates.py - run the offline gates of a tractate that is added page by page.

  python3 scripts/offline_gates.py bavakamma            the offline chain
  python3 scripts/offline_gates.py bavakamma --browser  the browser chain

Before the first finished page lands, the module holds only its printed text and
outside witnesses. The gates that read pages would then have nothing to read, and
several rightly fail on that, so only `validate:stored:<id>` runs. That is allowed
only while the module really has no page: no page file, no learning file and no
entry in manifest.js. One of these without the others fails here. From the first
page on, every gate runs.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def has_pages(module, root=ROOT):
    base = root / "modules" / module
    if not (base / "module.json").is_file():
        sys.exit(f"ERROR: no module {module}")
    signs = {
        "page files": any((base / "assets" / "pages").glob("*.json")),
        "learning files": any((base / "assets" / "learning" / module).glob("*.json")),
        "a manifest.js entry": f'id: "{module}"' in (root / "manifest.js").read_text(encoding="utf-8"),
    }
    if len(set(signs.values())) != 1:
        sys.exit(f"ERROR: {module} is half added: " + ", ".join(f"{k}: {'yes' if v else 'no'}" for k, v in signs.items()))
    return signs["page files"]


def main():
    module, browser = sys.argv[1], "--browser" in sys.argv[2:]
    pages = has_pages(module)
    chain = ([f"test:browser-pages:{module}"] if pages else []) if browser else \
        [f"validate:stored:{module}"] + ([f"validate:pages:{module}"] if pages else [])
    if not pages:
        print(f"{module}: no page in the reader yet; " + ("nothing to open in a browser" if browser else "checking the stored text only"))
    for script in chain:
        r = subprocess.run(["npm", "run", "-s", script], cwd=ROOT)
        if r.returncode:
            sys.exit(r.returncode)


if __name__ == "__main__":
    main()
