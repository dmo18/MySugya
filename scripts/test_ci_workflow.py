#!/usr/bin/env python3
"""The required `build` check stands for every check job.

The pull request checks run as parallel jobs and branch protection requires
only `build`. A check job that `build` does not wait for could fail while the
pull request merges, so this test reads the workflow and fails when a job is
left out, when `build` could be skipped (a skipped required check counts as
passed), or when a gate is no longer called at all."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "deploy-pages.yml"

# Every command the one-job workflow ran before it was split (2026-12-22).
REQUIRED = [
    "npm run lint", "npm run validate:offline:yoma", "npm run validate:offline:kiddushin",
    "test_semantic_certification.py", "test_semantic_self_heal.py", "test_semantic_certification_v2.py",
    "test_semantic_trust_policy.py", "test_campaign_packet.py", "test_measured_cert.py", "test_measured_batch.py",
    "content_lints.py --module yoma", "content_lints.py --module kiddushin",
    "measured_cert.py validate --module yoma", "measured_cert.py validate --module kiddushin",
    "measured_cert.py history-check --module yoma", "measured_cert.py history-check --module kiddushin",
    "npm run check:rashi-pr-scope:yoma", "semantic_repair_scope_v2.py --base", "worker_pipeline.py ci-check --base",
    "test_check_snapshot_changes.py", "test_ci_check_guards.py", "check_snapshot_changes.py --base",
    "--module yoma --ratchet", "--module kiddushin --ratchet", "npm run build:site", "npm run check:deploy-html",
    "npm run test:quick", "npm run test:worker-pipeline-integration", "SCHEMA_FIELDS_DAF=all npm run test:browser",
    "npm run test:browser:kiddushin", "npm run test:fixture-onboarding", "npm run test:module-scaffold",
]


def problems(text: str) -> list[str]:
    out = []
    jobs = dict(re.findall(r"(?ms)^  ([a-z][\w-]*):\n(.*?)(?=^  [a-z][\w-]*:\n|\Z)", text.split("\njobs:\n", 1)[1]))
    build = jobs.get("build", "")
    needs = re.search(r"^    needs: \[(.*)\]$", build, re.M)
    listed = {x.strip() for x in needs.group(1).split(",")} if needs else set()
    checks = set(jobs) - {"build", "deploy"}
    if listed != checks:
        out.append(f"build waits for {sorted(listed)} but the check jobs are {sorted(checks)}")
    if not re.search(r"^    if: always\(\)$", build, re.M):
        out.append("build must run always(): a skipped required check counts as passed")
    if "join(needs.*.result, ' ')" not in build or 'test "$result" = "success"' not in build:
        out.append("build must fail unless every check job succeeded")
    for name in sorted(checks):
        if re.search(r"^    (if|continue-on-error):", jobs[name], re.M):
            out.append(f"{name}: a check job may not be conditional or allowed to fail")
    if re.search(r"continue-on-error|\|\| true", text):
        out.append("a step is allowed to fail")
    body = "\n".join(jobs[n] for n in sorted(checks))
    out += [f"no check job runs: {cmd}" for cmd in REQUIRED if cmd not in body]
    return out


def main() -> int:
    text = WORKFLOW.read_text(encoding="utf-8")
    bad = problems(text)
    scripts = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["scripts"]
    if scripts["test"] != "npm run test:quick && npm run test:worker-pipeline-integration":
        bad.append("npm test must be test:quick plus the integration test, the two parts CI runs side by side")
    # The test must notice each way the required check could be hollowed out.
    for label, broken in {
        "a job missing from needs": text.replace("needs: [gates, unit,", "needs: [gates,"),
        "a build job that can be skipped": text.replace("    if: always()\n", ""),
        "a result that is not checked": text.replace('test "$result" = "success"', "true"),
        "a dropped gate": text.replace("npm run validate:offline:yoma", "true"),
    }.items():
        if broken == text or not problems(broken):
            bad.append(f"self-test: {label} was not caught")
    for b in bad:
        print(f"  FAIL {b}")
    print("CI workflow test: " + ("FAILED" if bad else "OK, build stands for every check job"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
