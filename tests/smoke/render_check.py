#!/usr/bin/env python3
import re
import sys
import time
import urllib.request
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import socket


def _free_port() -> int:
    # Ask the OS for a free port. A fixed port silently tested whatever
    # server was already listening there (another checkout, a stale
    # `npm run serve`), so a run could pass or fail on the wrong build.
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


PORT = _free_port()
BASE = f"http://127.0.0.1:{PORT}"
DIST = ROOT / "dist"
VERSION = (ROOT / "VERSION").read_text().strip()


def fetch(path: str) -> str:
    with urllib.request.urlopen(BASE + path, timeout=10) as r:
        return r.read().decode("utf-8", errors="replace")


def assert_contains(html: str, needle: str, label: str):
    if needle not in html:
        raise AssertionError(f"Missing {label}: {needle}")


def re_search_bundle(html: str) -> str:
    import re
    match = re.search(r'src="(assets/app-[^"]+\.js)"', html)
    if not match:
        raise AssertionError("Missing production bundle script tag")
    return match.group(1)


def main() -> int:
    subprocess.run(["npm", "run", "build"], cwd=str(ROOT), check=True)

    server = subprocess.Popen(
        ["python3", "-m", "http.server", str(PORT), "--bind", "127.0.0.1", "--directory", str(DIST)],
        cwd=str(ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(0.6)
        index_html = fetch("/index.html")
        daf_html = fetch("/daf.html?daf=15a")

        assert_contains(index_html, "id=\"root\"", "root mount")
        assert_contains(index_html, f"assets/app-{VERSION}.js", "versioned production app bundle")
        assert_contains(index_html, f"manifest.js?v={VERSION}", "versioned manifest script")
        bundle_html_match = re_search_bundle(index_html)
        bundle_js = fetch("/" + bundle_html_match)
        assert_contains(bundle_js, "createRoot", "React production bundle code")
        if "text/babel" in index_html or "babel.min.js" in index_html or "react.development.js" in index_html:
            raise AssertionError("Built output should not load Babel or React development UMD scripts")

        assert_contains(daf_html, "window.location.replace", "legacy redirect")
        assert_contains(daf_html, "index.html", "redirect target")

        # Basic responsiveness guardrails in stylesheet
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        for needle in ["@media (max-width: 720px)", "@media (max-width: 560px)"]:
            if needle not in styles:
                raise AssertionError(f"Missing responsive CSS rule: {needle}")

        # Transliteration option intentionally removed per product decision
        app = (ROOT / "app.jsx").read_text(encoding="utf-8")
        if "Transliteration" in app:
            raise AssertionError("Transliteration UI should be removed")

        # Mobile browser guardrail: argument-flow data remains in the DOM, but
        # the native details wrapper defaults closed at phone widths.
        assert_contains(bundle_js, "argument-flow-disclosure", "mobile argument flow details wrapper")
        assert_contains(bundle_js, "Argument flow", "argument flow disclosure label")
        assert_contains(bundle_js, "(max-width: 720px)", "mobile argument flow breakpoint")
        assert_contains(bundle_js, "matchMedia", "browser media query detection")
        if "!window.matchMedia(\"(max-width: 720px)\").matches" not in bundle_js:
            raise AssertionError("Argument flow should default collapsed when the mobile media query matches")

        # Build plugin guard: home-link plugin must have replaced the brand div with an anchor.
        assert_contains(bundle_js, 'href:"./"', "home-link anchor injected by build plugin")

        # Module script safety guard: production bundle must reject unsafe dataScript paths.
        assert_contains(bundle_js, "unsafe dataScript path", "module dataScript allowlist guard")

        # Rich text safety: linkifier must HTML-escape text nodes and use safe anchor attributes.
        # These string literals survive minification and confirm the sanitizer is present in the bundle.
        assert_contains(bundle_js, "&amp;", "HTML entity escaping of & in text nodes")
        assert_contains(bundle_js, "&lt;", "HTML entity escaping of < in text nodes")
        assert_contains(bundle_js, "&quot;", "HTML entity escaping of quotes in text nodes")
        assert_contains(bundle_js, 'rel="noreferrer"', "safe rel attribute on generated anchors")

        # Module loading guards: dataScript validation and post-load globals check.
        assert_contains(bundle_js, "missing a dataScript", "module descriptor validation guard")
        assert_contains(bundle_js, "required globals are missing", "module globals validation guard")

        # Manifest structure check (static).
        # dataVersion in manifest.js is the data-layer version for each module's learning
        # corpus and is managed independently from the platform VERSION in the VERSION file.
        # They are not required to match.
        manifest_src = (ROOT / "manifest.js").read_text(encoding="utf-8")
        if not re.search(r'\bMYSUGYA_MANIFEST\s*=\s*\[', manifest_src):
            raise AssertionError("manifest.js must export MYSUGYA_MANIFEST array")
        for field in ["id", "title", "dataScript", "dataVersion", "dafRange"]:
            if not re.search(rf'\b{field}\s*:', manifest_src):
                raise AssertionError(f"manifest.js entry missing required field: {field}")
        if not re.search(r'dataVersion\s*:\s*"[^"]+"', manifest_src):
            raise AssertionError("manifest.js dataVersion must be a non-empty quoted string")

        # Cache keys: the built manifest must carry a content hash of each
        # module's data file in dataVersion, and the stylesheet link must be
        # versioned, so a content merge can never be masked by a cached copy.
        import hashlib
        built_manifest = fetch("/manifest.js")
        stamped = re.findall(r'dataScript\s*:\s*"([^"]+)"\s*,\s*dataVersion\s*:\s*"[^"+]+\+([0-9a-f]{10})"', built_manifest)
        if not stamped:
            raise AssertionError("built manifest.js dataVersion is not stamped with a data content hash")
        for data_script, digest in stamped:
            expected = hashlib.sha256((DIST / data_script).read_bytes()).hexdigest()[:10]
            if digest != expected:
                raise AssertionError(f"built manifest cache key for {data_script} is {digest}, data hash is {expected}")
        if not re.search(r'href="styles\.css\?v=[0-9a-f]{10}"', index_html):
            raise AssertionError("built index.html must load styles.css with a content-hash cache key")

        print("OK: built pages render and key UI hooks are present")
        return 0
    except Exception as e:
        print(f"FAIL: {e}")
        return 1
    finally:
        server.terminate()
        try:
            server.wait(timeout=2)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == "__main__":
    sys.exit(main())
