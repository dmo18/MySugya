# Pipeline hardening after the outside audit, 2026-12-17

On 2026-12-16 the owner had another vendor's model (ChatGPT) audit the
measured certification pipeline, using the prompt in
`/mnt/project-files/pipeline-verification-2026-12-16/chatgpt-prompt.md`. Its
verdict was "trust with these fixes". The owner's standing rule for this work
is that the pipeline is fixed before anything new is certified. This report
takes each point of that audit as a finding, and adds one more found the same
day: a real-error benchmark on Yoma 11a to 15b.

Standard version after this change: 1.2 (`docs/certification-standard.md`,
section "Standard 1.2"). Code: `scripts/measured_cert.py`. Tests:
`scripts/test_measured_cert.py` (287 checks).

## Point by point

| # | Audit point | Ruling | What changed |
|---|---|---|---|
| 1a | Findings could be fabricated by someone holding the seed key | Real, partly fixable | Each review names its harness agent id and model and keeps its verbatim hand-back; no two reviews share a session. This makes an invented review something to forge consistently in several places. It cannot prove a review ran: every file is written by the lead's session. Only outside audits prove that, and the standard now says so. |
| 1b | The same AI produced both reviews | Real, fixed | The two clean reviews of the final page must come from two different models (`reviewerModel`). |
| 1c | contextId was only checked for uniqueness | Real, fixed | Under 1.2 contextId is the harness agent id (format checked, unique). The 1.1 records used labels such as `isolated-agent-folder-mc1-3a-c1`, which identified nothing. |
| 1d | The lead could reject a real finding with any 20-character reason | Real, fixed | A rejection, spillover, or lowering to S3 of a reviewer's S1/S2 needs a ruling by an independent blind adjudicator on a model other than the lead's; its ruling counts, not the lead's. Brief: `docs/certification-adjudicator-brief.md`. |
| 1e | Earlier versions could be left out of the version count | Real, fixed | Every committed seed key counts as a version, every committed review must be in the record, and `history-check` (CI on every pull request) refuses a deleted record, a dropped review or version, a changed evidence file, or a changed committed ruling. |
| 1f | The waiver was an unauthenticated string of 30 characters | Real, partly fixable | A 1.2 waiver names the owner's message or decision card id, date and reason, and a new or changed waiver fails the pull request without the `ownerApprovedRoundLimitWaiver` manifest authorization. The repository still cannot authenticate the owner. |
| 2a | Planted recall is not real-error recall | Real, fixed | Published separately; real-error benchmark below. |
| 2b | The `(1-r)^k` figure is misleading | Real, fixed | Removed from the records' published numbers and from the standard. |
| 2c | 75% planted recall is weak as the only bar | Agreed in part | The bar stays, because it is a floor for attention, not the evidence of accuracy. It no longer stands alone: two models, independent rulings on every downgrade, and the published real-error recall. |
| 3 | P5 and P11 allow subjective downgrades | Real, fixed | Covered by 1d: any downgrade out of S1/S2, under any precedent, needs the independent ruling. |
| 4a | The standard on main lacked escalation | Already fixed | PR 857 (merged 2026-12-17) added escalation; the auditor saw main before it merged. |
| 4b | Unlimited reviewer replacement | Real, fixed | At most four confirmation reviews of one version, all kept in the record. |
| 5 | The verification report and selfcheck were not on main | Already fixed | Both merged in PR 857. |
| 5b | The 6b record's note about "two new reviews" next to four entries is confusing | Explained, not changed | 6b lists two discovery reviews of an earlier version and two confirmation reviews of the final page; the note refers to the final two. Changing a committed record now fails `history-check` unless the page is measured again, so the explanation lives here. |
| 6 | Spot check of 6b found no S1 | Noted | Consistent with the 2026-12-16 blind rechecks. |

## Real-error benchmark (new finding)

Data: `docs/reports/data/real-error-benchmark/` (per page and summary).
On the ten pages 11a to 15b as first written, a separate agent counted 108
distinct real S1/S2 errors (30 of them S1): 85 from reviewer findings the
leads confirmed, 23 found by the leads alone, each checked against the
Hebrew; 7 doubtful lead claims were left out.

- One blind reviewer reported 152 of 216 chances (70%, one-sided 95% lower
  bound 65%). Counting only findings that reached the lead, 117 of 216 (54%).
- Either of two reviewers reported 95 of 108 (88%, lower bound 82%). S1 only:
  27 of 30.
- Planted recall on the same reviews was 186 of 200 (93%).

So planted recall overstates real recall by about 20 points for one
reviewer, and errors neither reviewer nor the lead found are not counted at
all. Two clean reviews of a final page therefore do not mean the page has no
errors; they mean two reviewers on two models, each shown to catch most
planted errors, found none.

The benchmark also exposed a pipeline defect: a finding that touched a
planted path was filed as a planted catch and never reached the lead, even
when it described a real error in the clean text (28 of the 108 errors were
reported only that way). Under 1.2 every S1/S2 finding is ruled on, the
adjudication template lists planted matches with a flag saying whether the
finding quotes planted text, and a finding that quotes only clean text cannot
be ruled PLANTED without an independent ruling.

## Blind red-team of the first 1.2 code

Before merging, a separate agent on a different model (Sonnet; the lead is
Opus) got only the code, the tests and the standard and tried to make a page
pass when it should not. It demonstrated ten loopholes by running code; all
are closed in the same pull request, each with a test in
`test_v12_redteam` or `test_history_check`:

| # | Loophole | Fix |
|---|---|---|
| G1 | Setting a record's standardVersion back to 1.1 (or "1.x") switched every 1.2 rule off | 1.1 rules only for records pinned byte for byte in `scripts/baselines/measured_v11_pins.json`; history-check refuses a new or rewritten record below 1.2 and new pins |
| G2 | Relabelling reviews of the final page as other versions hid their findings and beat the review cap | One packet, one version label, and one label, one packet |
| G3 | The escalation block was content-free and trusted a typed list of reviewer models | Under 1.2 it needs an agent id and hand-back; reviewer models come from the reviews |
| G4 | "S1 ", "s1" or no severity counted as S3 | Any other severity is refused; a finding id may be used once |
| G5 | An independent adjudicator could reuse a reviewer's session, and model aliases passed as different models | Agent ids unique across every role; models compared by family |
| G6 | A later independent ruling silently overrode an earlier one | One independent ruling per finding |
| G7 | A finding quoting a plant and a real error could be ruled PLANTED by the lead alone | PLANTED alone only when every path touches a plant and every quoted piece is planted text |
| G8 | Escalation files and other evidence could be edited after commit | Every evidence file except the two append-only ruling files is immutable |
| G9 | The waiver authorization sits on a manifest the same session writes | Not fixable in the repository; recorded as a limit, like every owner authorization |
| G10 | All hand-backs could be one shared text | Each hand-back names its own review id and no two may be identical |

## What is still not proven

No check in this repository can prove that a review took place, that a
hand-back is genuine, or that the reviewers did not share a blind spot. The
answer to that is outside: blind rechecks and audits by parties the lead
does not control, like the owner's ChatGPT audit of 2026-12-16. An updated
prompt for the next outside audit is in
`/mnt/project-files/pipeline-verification-2026-12-17/chatgpt-prompt.md`.
