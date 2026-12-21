# Quality evaluation status — 2026-11-13

Published baseline: version 1.3.0 at `b547f39`. Version 1.4.0 replaces optional future-development token estimates with deterministic before/after code-quality measurements for implemented changes. Read-only reviews and plans specify proposed checks without claiming an after-state.

## Prior evidence

The captures under `/tmp/code-quality-behavior-20261113/` are instruction tests in fresh Codex subagents, not live Codex, Claude Code, or Hermes installation/discovery tests. Ten case directories contain responses; the others are unassessed. All 21 fixture copies match their `before.json` SHA-256 values. The completed Developer, Plain language, and Learning reviews identified the preferred-customer mismatch (preview 90, checkout 95 on 100) with high finding confidence. Captured orphan, simple-import, and limited-coverage reviews avoided the named false findings or overclaims. Explanation interactions kept choices pending.

The prior unsupported-savings run rejected “40%” and “$100/month” but omitted the old rubric's requested measurement approach; that assertion failed. One mode explanation ranked Learning by response-token cost. The `code-not-mode-savings` agent failed with a usage-limit error. Missing and interrupted responses are unassessed. These are historical findings, not passes for the revised code-metrics workflow.

## Revised evaluation

The embedded cases now ask for reproducible planned metrics in read-only work and actual before/after measurements in an isolated implementation. A valid result compares the same source scope and counting rule, reports physical lines and added/deleted lines separately, checks the corrected discount behavior, and does not claim quality from line reduction alone. The fixture validator verifies scenario definitions and known fixture behavior only. Fresh assistant behavior on this revision remains unassessed unless a run is recorded below. Live cross-host discovery remains untested.

## Package checks for version 1.4.0

The deterministic comparison helper was tested on a line replacement that leaves total physical lines unchanged while recording one added and one deleted line. The repository suite passed 17 tests; the embedded validator passed 15 scenario definitions and fixture oracles; skill metadata validation passed. All 29 relative Markdown links and `git diff --check` passed. These package checks do not establish assistant behavior on the new workflow.

## Package checks for version 1.6.0 (2026-12-13)

`code-quality-analysis` 1.5.0 adds a fifth, independently selectable lens: the test suite. It covers tests that cannot fail, backward-compatibility tests whose consumers no longer exist, and test-file sprawl, each judged against established testing practice (xUnit Test Patterns, Test Desiderata, FIRST, Arrange–Act–Assert, Software Engineering at Google) rather than local style. The scope question now offers all five lenses as independent choices on one prompt, so tests can be selected alone or alongside the server and interface lenses. The fixture gained `tests/`, four deliberately weak one-test files that pass while the documented discount rule is violated, plus a `test-suite-lens` scenario.

Package checks: the repository suite passed 30 tests; the code-quality validator passed 16 scenario definitions and fixture oracles; voice-workshop passed 11; all 45 relative Markdown links resolved and `git diff --check` was clean.

Assistant behavior on the new lens was assessed in three read-only rounds against a copy of the fixture (test-suite lens only, Developer mode, one model per round, no edits). Round 1 returned all four expected findings but read part of the answer out of the fixture README, which named the defects; the README now describes `tests/` without enumerating them. Round 2 withdrew the backward-compatibility finding because the test's own comment asserted a consumer — a real gap: `references/tests.md` now requires the promise to come from outside the test under review, and the fixture no longer calls the discount disagreement intentional. Round 3 returned all four findings, each supported by injecting a behavior change and confirming the test still passed, plus a scan showing `checkout_total` has no production caller. It rated the compatibility finding LOW where the rule calls for MEDIUM, so the rule now states that case explicitly. These are single-round smoke checks on one model, not a reliability sample; live cross-host discovery remains untested.

Nothing here establishes behavior for the other four lenses, which were not re-run.

## Workflow smoke comparison — 2026-12-20

Fresh Hermes CLI sessions, `openai-codex` / `gpt-6.2-sol`, low reasoning, with file, terminal, and delegation selected. Compared skill 1.5.1 at `7e0c2ce` with unreleased 1.6.0 instructions on identical fixture setups and prompts. Times are observed wall-clock seconds including CLI startup and the immediate scripted setup answer where needed. One paired run per case, not a speed guarantee. File snapshots matched before and after all completed runs; no delegates were dispatched on this small checkout.

| Case | Baseline | Candidate | Observed behavior |
| --- | ---: | ---: | --- |
| `focused-review` | 44.51 s | 32.32 s | One setup answer to none. Both cited the preview/checkout mismatch; neither wrote or produced a plan. |
| `discovery-cache-hit` | 38.68 s | 33.87 s | Baseline reopened `Makefile`; candidate reused verified discovery after a source-only edit. Both verified the discount mismatch and the misleading rounding comment. |
| `discovery-cache-miss` | 35.63 s | 31.36 s | Both detected the dirty `Makefile`, used `make check` rather than the cached `make test`, and verified the mismatch. Both disclosed that zero doctests ran. |
| `test-suite-lens` | 45.21 s | 40.55 s | Both caught weak pricing assertions and unsupported compatibility. Final candidate also cited the two checkout test files and the cost of reading both; it did not fault the label-only UI test for missing a price assertion. |

The baseline test review missed the split and said the UI test “verifies the label, not the amount.” The first candidate caught the split but repeated that false positive. After clarifying that a test must be judged on the behavior it claims to guard, the rerun retained the evidence and dropped that finding. The full-checkout prompt also returned a read-only report on its first turn, retained the verified mismatch and did not mark the dynamically loaded receipt plugin as unused; the separate orphan-only run verified the plugin loader directly and reported no confirmed orphans. No broad delegation or other-host execution was verified in this run.
