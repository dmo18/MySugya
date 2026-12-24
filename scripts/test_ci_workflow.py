#!/usr/bin/env python3
"""The required `build` job runs every gate, and no slow suite can fail unseen.

Two suites run in the background (scripts/ci_background.sh) beside the other
steps. This test reads the workflow and fails when a gate is no longer called,
when a suite is started and never waited for, or when a step may fail without
failing the job. It also runs the background script itself."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "deploy-pages.yml"

# Every command the job ran when its suites still ran one after another (2026-12-22).
REQUIRED = [
    "npm run lint", "npm run validate:offline:yoma", "npm run validate:offline:kiddushin", "npm run validate:offline:bavakamma",
    "test_semantic_certification.py", "test_semantic_self_heal.py", "test_semantic_certification_v2.py",
    "test_semantic_trust_policy.py", "test_campaign_packet.py", "test_measured_cert.py", "test_measured_batch.py",
    "content_lints.py --module yoma", "content_lints.py --module kiddushin", "content_lints.py --module bavakamma",
    "measured_cert.py validate --module yoma", "measured_cert.py validate --module kiddushin", "measured_cert.py validate --module bavakamma",
    "measured_cert.py history-check --module yoma", "measured_cert.py history-check --module kiddushin", "measured_cert.py history-check --module bavakamma",
    "npm run check:rashi-pr-scope:yoma", "semantic_repair_scope_v2.py --base", "worker_pipeline.py ci-check --base",
    "test_check_snapshot_changes.py", "test_ci_check_guards.py", "check_snapshot_changes.py --base",
    "--module yoma --ratchet", "--module kiddushin --ratchet", "--module bavakamma --ratchet", "npm run build:site", "npm run check:deploy-html",
    "npm run test:quick", "npm run test:worker-pipeline-integration", "SCHEMA_FIELDS_DAF=all npm run test:browser",
    "npm run test:browser:kiddushin", "npm run test:browser:bavakamma", "npm run test:fixture-onboarding", "npm run test:module-scaffold",
]


def problems(text: str) -> list[str]:
    out = []
    build = text.split("\n  build:\n", 1)[1].split("\n  deploy:\n", 1)[0]
    started = re.findall(r"ci_background\.sh start (\S+)", build)
    waited = re.findall(r"ci_background\.sh wait (\S+)", build)
    if sorted(started) != sorted(waited) or len(set(started)) != len(started):
        out.append(f"background suites started {sorted(started)} but waited for {sorted(waited)}")
    if re.search(r"continue-on-error|\|\| true", text):
        out.append("a step is allowed to fail")
    if re.search(r"^    if:", build, re.M):
        out.append("build may not be conditional: a skipped required check counts as passed")
    for step in re.split(r"(?m)^      - name: ", build)[1:]:
        name = step.split("\n", 1)[0]
        if "ci_background.sh" in step and re.search(r"^        if:", step, re.M):
            out.append(f"{name}: a background suite may not be conditional")
    return out + [f"build does not run: {cmd}" for cmd in REQUIRED if cmd not in build]


def background_problems() -> list[str]:
    """Run the real script on a tiny repository."""
    script = str(ROOT / "scripts" / "ci_background.sh")
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        env = dict(os.environ, RUNNER_TEMP=tmp)

        def call(*args):
            return subprocess.run([script, *args], cwd=repo, env=env, capture_output=True, text=True, timeout=60)

        for name, command, want in [("good", "echo fine; touch made", 0), ("bad", "echo broken; exit 3", 3),
                                    ("early", "false\necho not reached", 1), ("piped", "false | cat", 1)]:
            if call("start", name, command).returncode:
                out.append(f"background script could not start {name}")
            got = call("wait", name)
            if got.returncode != want:
                out.append(f"background suite {name}: exit {got.returncode}, expected {want}")
            if name == "early" and "not reached" in got.stdout.splitlines():
                out.append("a failed command did not stop its suite")
        if (repo / "made").exists():
            out.append("a background suite ran in the shared checkout")
        if call("wait", "never").returncode == 0:
            out.append("waiting for a suite that was never started passed")
        call("start", "killed", "kill -9 $PPID; sleep 5")
        if call("wait", "killed").returncode == 0:
            out.append("a killed suite passed")
    return out


def main() -> int:
    text = WORKFLOW.read_text(encoding="utf-8")
    bad = problems(text)
    scripts = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["scripts"]
    if scripts["test"] != "npm run test:quick && npm run test:worker-pipeline-integration":
        bad.append("npm test must be test:quick plus the integration test, the two parts CI runs side by side")
    bad += background_problems()
    # The test must notice each way the required check could be hollowed out.
    for label, broken in {
        "a suite nobody waits for": text.replace("ci_background.sh wait integration", "ci_background.sh wait browser"),
        "a suite whose wait step was removed": text.replace("scripts/ci_background.sh wait browser", "true"),
        "a job that can be skipped": text.replace("\n  build:\n", "\n  build:\n    if: github.actor != 'x'\n"),
        "a step allowed to fail": text.replace("run: npm run test:quick", "run: npm run test:quick || true"),
        "a dropped gate": text.replace("npm run validate:offline:yoma", "true"),
    }.items():
        if broken == text or not problems(broken):
            bad.append(f"self-test: {label} was not caught")
    for b in bad:
        print(f"  FAIL {b}")
    print("CI workflow test: " + ("FAILED" if bad else "OK, build runs every gate and waits for every suite"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
