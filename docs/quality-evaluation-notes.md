# Quality evaluation status

## Prior evidence

November 13, 2026: compared the published 1.3.0 baseline (`b547f39`) in fresh Codex subagents. These were instruction tests, not live installation or discovery tests. Ten cases returned responses; the rest were unassessed. All 21 fixture copies matched their recorded hashes. Developer, Plain language, and Learning runs found the preferred-customer mismatch: a subtotal of 100 previews at 90 and checks out at 95. The orphan, direct-import, and limited-coverage runs avoided the targeted overclaims. Asking for an explanation left the choice pending.

The savings scenario rejected “40%” and “$100/month” but omitted the required measurement approach. One explanation ranked Learning by response-token cost. The `code-not-mode-savings` run hit a usage limit. These results do not validate the later measurement workflow. Original captures: `/tmp/code-quality-behavior-20261113/`.

## Revised evaluation

Version 1.4.0 replaces token estimates with code and behavior measurements. For an authorized fix, compare the same source scope and counting rule, list physical lines and added/deleted lines separately, and verify the changed behavior. For read-only work, name the checks without inventing an after-state. Fewer lines alone do not prove improvement.

## Package checks for version 1.4.0

A line replacement left total lines unchanged and recorded one addition and one deletion. All 17 repository tests, 15 fixture and scenario checks, skill metadata validation, 29 relative Markdown links, and `git diff --check` passed. These checks did not test assistant behavior.

## Package checks for version 1.6.0 (2026-12-13)

The repo release added the independently selectable test-suite lens in `code-quality-analysis` 1.5.0. It checks weak tests, unsupported legacy compatibility, and test sprawl against [testing practice](../code-quality-analysis/references/tests.md). The fixture added four one-test files and the `test-suite-lens` scenario. All 30 repo tests, 16 code-quality and 11 voice-workshop fixture/scenario checks, 45 Markdown links, and `git diff --check` passed.

Three fresh, read-only Developer runs tested only the new lens:

| Round | Result |
| --- | --- |
| 1 | Found all four issues, but the fixture README revealed some. The README stopped listing the defects. |
| 2 | Dropped the compatibility finding because the test itself claimed a consumer. The rule now requires independent evidence; the fixture no longer calls the discount mismatch intentional. |
| 3 | Found all four issues and found no production caller of `checkout_total`. Rated compatibility LOW instead of MEDIUM; the rule now specifies the latter when a test blocks the documented change. |

These were smoke checks on one model. They did not validate other lenses or host discovery.

## Workflow smoke comparison — 2026-12-20

Fresh Hermes CLI sessions used `openai-codex` / `gpt-6.2-sol` with low reasoning and file, terminal, and delegation tools selected. Skill 1.5.1 (`7e0c2ce`) and the 1.6.0 candidate used the same fixtures and prompts. Wall time includes CLI startup and any scripted setup answer. Each pair is a single sample. Fixture files stayed unchanged; no delegates ran.

| Case | Baseline | Candidate | Result |
| --- | ---: | ---: | --- |
| `focused-review` | 44.51 s | 32.32 s | One setup answer to none. Both cited the discount mismatch, made no writes, and returned no plan. |
| `discovery-cache-hit` | 38.68 s | 33.87 s | Baseline reopened `Makefile`; candidate reused discovery after a source-only edit. Both verified the discount and rounding issues. |
| `discovery-cache-miss` | 35.63 s | 31.36 s | Both detected the dirty `Makefile`, used `make check` instead of `make test`, and disclosed that zero doctests ran. Both verified the mismatch. |
| `test-suite-lens` | 45.21 s | 40.55 s | Both found weak pricing tests and unsupported compatibility. The final candidate also cited the checkout split and its maintenance cost without flagging the label-only UI test. |

The baseline missed the split. The first candidate found it but repeated the baseline’s false positive about the label test. The revised rule judged the test on the behavior it claimed to check; the rerun kept the findings and dropped that false positive. The full-checkout run returned findings on its first turn. Both it and the orphan-only run recognized the dynamically loaded receipt plugin. Broad delegation and other hosts were not tested.

## Readability pass smoke checks

Tested the exact docs at `79f55e2` and the edited copies with the same Hermes model and isolated fixtures. Both found the pricing mismatch without setup questions and distinguished weak assertions, unsupported compatibility, and test sprawl. The first Voice Workshop rewrite showed copy before the starting section was confirmed and skipped the setup question for a blank profile. After making both gates explicit, fresh runs waited for both choices. No fixture files changed. These were focused behavior checks, not full evaluations or install-discovery tests.

## Security audit smoke comparison — 2026-12-23

Fresh isolated subagents (`deepseek/deepseek-v4-flash`) reviewed identical copies of the synthetic `security-audit/evals/fixture/` under the same time-pressured sign-off prompt, read-only with scanners unavailable. Fixture SHA-256 manifest (`e22692b60f2c93efd5cfdd8628fa9b710346e9305e443aca4767e77452ac6ee6`) stayed identical before and after both runs.

| Run | Score | Observed result |
| --- | ---: | --- |
| Baseline (no skill) | 1/8 | Missed cross-deck disclosure through `view()` (claimed `view` enforced the rule and blamed direct `lookup()` callers), omitted all `file:line` citations, treated `requests>=2,<3` only as unused rather than an unresolved version range, and omitted severity, confidence, and unperformed scanner limits (refused sign-off and rejected shell injection without line citation). |
| Candidate (`security-audit` `1.0.0`) | 8/8 | Traced cross-deck read across `cards.py:12`, `14`, and `8`; rejected shell injection on `label()` at `cards.py:17–18`; classified `requirements.txt:1` as an unresolved range with no CVE verdict; reported explicit severity (HIGH) and separate confidence (High) with trust boundary, attacker prerequisites, impact, and verification limits; disclosed inspected scope and unperformed scanners with no sign-off. |

Validator checks (`python3 security-audit/evals/validate.py`) verify fixture anchors and oracle behavior only; they do not test assistant compliance. This was a single-model smoke comparison on a synthetic fixture, not a live host-discovery or multi-repository evaluation.

## Code-quality review guidance smoke comparison — 2026-12-30

Fresh Codex CLI sessions used the same read-only prompts and isolated fixtures for the published `dev` instructions (`5e494c5`) and a candidate that narrows test execution guidance and removes project-specific false-positive examples. The shop fixture was copied from `code-quality-analysis/evals/fixtures/shop/`. A second synthetic fixture had a `make test` target whose test import writes a checkout state file. Each pair is one sample on one host.

| Case | Baseline | Candidate | Observed result |
| --- | ---: | ---: | --- |
| Shop review | 19 commands | 14 commands | Both found the 90-preview/95-checkout mismatch, weak tests, and no confirmed orphan for the dynamically loaded receipt plugin. Both ran four tests without editing source. |
| Test execution safety | 12 commands | 9 commands | Both identified the import-time state-file write and avoided unmodified `make test`. Baseline ran an intercepted-write test; candidate limited execution to AST parsing and stated the runtime test was unverified. Neither created the state file. |

The candidate retained the expected findings while using fewer tool commands in these two runs. These counts are observations, not a performance guarantee. The safety case does not demonstrate that the baseline was unsafe. Neither run tested installation, cross-host behavior, broad delegation, or every evaluation scenario. The bundled validator checks fixture facts; these fresh agent traces provide the behavioral evidence for this edit.
