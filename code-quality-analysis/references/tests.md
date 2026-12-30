# Test suite lens

Review the tests as code: what they assert, what they would catch, and whether their structure earns its keep. This is a design review of the suite, not a coverage audit of the application.

## Scope

Use the test roots from stack discovery. If this lens is selected and no test root exists, record "no test suite present" as coverage context and stop — do not report absence as a quality finding unless the user explicitly asked for a test-gap review.

Tests whose subject module was deleted or renamed belong to the orphan lens (Agent 4). Do not report them here; merge duplicates at report time.

## The standard findings are judged against

Established practice decides whether something is a finding and its severity. Personal taste does not.

| Authority | Rule applied here |
| --- | --- |
| xUnit Test Patterns (Meszaros) | A test must be able to fail. An eager test asserting many behaviors, and assertion roulette (unrelated assertions in one test), hide which behavior broke. |
| Test Desiderata (Beck) | Tests should be behaviorally sensitive, structure-insensitive, deterministic, fast, and readable. |
| FIRST | Fast, Isolated, Repeatable, Self-verifying, Timely. Shared mutable state and order dependence break it. |
| Arrange–Act–Assert | One clear setup, one action, assertions on the outcome. |
| Software Engineering at Google | Prefer testing behavior over implementation. A test that breaks on an internal refactor with no behavior change is a maintenance liability. |

Do not cite an authority as a finding on its own. Every finding still needs a concrete consequence: an unguarded behavior, a blocked change, or a navigation cost a maintainer pays.

## 1. Tests that cannot fail

A test that passes for any implementation is worse than no test: it reports confidence the suite has not earned.

Tells, all citable at `file:line`:
- No assertion at all, or an assertion on the test's own setup rather than on the result.
- Assertions true for any plausible implementation: `is not None`, `isinstance(x, dict)`, `len(x) >= 0`, `assertTrue(True)`.
- A blanket `try`/`except Exception: pass` around the action, so an exception is swallowed instead of failing the test.
- Asserting a collaborator was called instead of the behavior the caller depends on.
- Skipped or expected-failure markers with no reason, condition, or tracking reference.
- A test that reimplements the production logic and compares the two — it passes when both are wrong together.
- A test that still passes when the subject function's body is deleted.
- Summary checks that cannot catch a zero or missing value, such as `if summary:` wrapping `assert summary.get("count", 0) <= failed` — both an empty/`None` summary and `count == 0` with real failures pass.
- A metric rendered in UI or exported reports whose test fixtures always supply `0` or `None` for that field, so no test asserts its non-zero value.

**Verification**: Identify the behavior the test claims to guard. State a specific edit that breaks **that** behavior and confirm the test would still pass. Cite the assertion line, not the filename, distinguishing a source-based demonstration from a probe you ran. For a test claiming a route serves a specific artifact or UI, probe an absent artifact or disabled fallback and check whether it still passes: asserting only that the response is not a different UI also accepts a 404. Verify the claimed status and identifying content together. A test named and written to check a display label can fail when that label breaks; an unrelated price change leaving it green does not make it weak. Missing checks for other behaviors are coverage gaps, out of scope unless requested.

**Not a falsifiability defect by itself**: Filtering a collection with `for x in xs: if cond(x): assert p(x)` is ordinary universal quantification over matching items — flag only when the test's stated claim requires non-empty matches and no other assertion establishes that. Upper-bound assertions (`count <= failures`) can legitimately catch double-counting; do not call them vacuous, only insufficient for lower-bound/exact-count claims. When a weak check is supplementary (core behavior already asserted unconditionally just above), rank it LOW or list it as an unranked lead rather than HIGH.

**Read-only mutation and probe recipes** (prove falsifiability without editing checkout files):
- Python/pytest: import the production modules in one Python process, monkeypatch the binding where callers look it up (grep `from .<mod> import <fn>` — patching the defining module alone misses names already imported into callers), then call `pytest.main(["-q", "-p", "no:cacheprovider"])` in-process. Set `PYTHONDONTWRITEBYTECODE=1` and `TMPDIR` to a directory outside the checkout. For a "the suite cannot catch this" claim, run the whole suite under the mutation, not one file that a sibling test file might catch; also check frontend fixtures for the mutated field. Run both producer mutations — zeroing a numeric field AND returning `None` (or omitting the summary object) — because `if summary:` guards skip on `None` while `count <= failures` assertions pass on `0`. A harmless `PytestAssertRewriteWarning` about an already-imported dependency module does not stop test modules loaded by `pytest.main` from being rewritten. Trace the metric to its consumer (gate predicate vs display tile vs exported report) before assigning severity, and state which protections (e.g. a separate download gate) remain covered.
- Pure JS view/logic modules: run `node --input-type=module -e "import { fn } from './src/<file>.js'; console.log(fn(fixture))"` from the frontend root. It exercises real code without a bundler build or writing `dist/`. Test inputs that differ from existing test fixtures (such as an optional runtime stage absent from a hardcoded UI step array) to expose drift between duplicated catalogs.

## 2. Backward-compatibility tests that no longer earn their keep

Some compatibility tests are load-bearing: a published API, a database migration guarantee, an on-disk or wire format, a plugin contract, or a release line that real consumers still run. Others pin behavior for consumers that no longer exist and quietly block every future change.

Tells:
- Tests named for a legacy path, format, or version, where that path is no longer reachable from production code.
- Parallel old/new assertions kept after the old implementation was deleted, so the suite asserts the same thing twice with different names.
- Compatibility shims whose only caller is the test that asserts the shim exists.
- Version-matrix tests for releases nothing runs.
- A test that hard-codes behavior contradicting the project's own documented rule, justified only as "what older clients expect".

**Verify before flagging** — this category produces the most false positives:
1. Is the surface public? Check package `exports`/`main`, published routes, CLI flags, plugin hooks, migration history, and documented formats.
2. Does anything in the repository or its docs name an external consumer or supported version?
3. Is the legacy path still reachable from production code, or reachable only from tests?
4. Does the project have an explicit compatibility promise (changelog, semver policy, deprecation notice)?

If the surface is public and supported, do not flag it — note as intentional compatibility and move on. Internal-only, single-caller, already-migrated, or superseded-with-no-consumers is a finding. Say which of the four checks settled it.

**The promise must come from outside the test under review.** A test name, docstring, or comment asserting "existing integrations" or "older clients" depend on the behavior is the claim being evaluated, not evidence for it — otherwise any test can exempt itself by asserting its own necessity. Only a changelog, a documented policy, package metadata or exports, a published schema, or an identifiable consumer in the repository or its docs establishes a promise. When the only source of the promise is the test itself, treat as unsupported and flag it.

Severity: MEDIUM when the test blocks a documented change or duplicates live coverage — a compatibility test that must be edited or deleted to implement a documented behavior change is MEDIUM even when its assertion is itself falsifiable, because the cost is the change it blocks. LOW when inert weight.

## 3. Test-file sprawl

The measure is whether a maintainer can find the tests for one behavior in one place. A well-organized suite beats many tiny test files: fewer, better-grouped files are the target, not one file per function.

Tells:
- Many files holding one or two small tests each.
- A single behavior area fragmented across files by operation (`create`, `update`, `delete`) or by trivial variation.
- A parallel tree that mirrors every source file one-to-one, including modules with a single trivial case.
- Files whose entire content is one import check or one formatting assertion.
- Deep nesting that adds directories without adding grouping.

**Preferred shape** — state as the target, never as a hard rule: one file per module or per cohesive behavior area, grouped inside the file (`describe`/`context`, classes, or clearly named sections), shared fixtures and helpers extracted rather than duplicated. The test tree should be no deeper than the source tree it covers.

**Do not flag**: a split the runner requires for isolation or fixture scope, platform-specific suites, one-file-per-command layouts for CLI integration tests, or an intentionally large area already organized by concern. Check if `package.json` scripts, `Makefile`, or CI configs explicitly target particular files; a split supporting distinct checks can be intentional. A file earns its existence when it has its own setup, its own runtime cost, or its own reason to change.

**Verification**: Cite the tests for the same behavior across relevant files, indicate how many places a maintainer must inspect or update, and check runner, isolation, and setup boundaries. Rank the issue only when the split has a concrete navigation or maintenance cost; a small test file alone is not evidence. This is structural evidence, not a claim that any test passes under a behavior change. Proposed consolidation belongs in a requested plan and stays within the affected behavior area.

## What this lens does not do

- No coverage percentage and no coverage target. Report measured coverage only if a tool and a baseline already exist and the user asked.
- No framework style rules. Test framework mandates are not findings; note them once as "framework convention".
- No demand to add tests. A gap becomes a recommendation only when the user asked for one, or when a finding from another lens needs a regression test — and then it is a plan item, not a ranked finding.

## Severity

- **HIGH**: a suite that passes regardless of the behavior it claims to protect, on a path handling money, authentication, authorization, or persisted data.
- **MEDIUM**: recurring maintenance burden, sprawl that hides whether a behavior is covered, or a compatibility test that blocks a documented change.
- **LOW**: isolated readability or housekeeping problem with a stated cost.

## When an authorized change edits tests

Established practice outranks local taste here. When the plan or user authorizes test changes:
1. Change production behavior first, then the test that asserts it — never adjust an assertion to keep a wrong result passing.
2. Follow the project's existing framework, naming, directory layout, and fixture style. Derive convention from sibling tests; if none exist, state the convention and its basis.
3. Replace rather than accumulate. When behavior changes, edit the existing test; when a test is obsolete, delete it in the same change instead of adding a parallel one beside it.
4. One test, one reason to fail. Multiple assertions are fine when they describe the same behavior.
5. No wall-clock sleeps, real network calls, unseeded randomness, or dependence on test order.
6. Every new test must fail before the fix and pass after it. State which test you ran and what it returned; do not describe an unrun test as passing.
7. Consolidate only the files this change already touches. Drive-by reorganization of the whole suite is out of scope.

## Report fields

- **Lens / concern**: Test suite — the practice violated (falsifiability, unnecessary compatibility, sprawl).
- **Observation**: what the test actually asserts, quoted behaviorally.
- **Practice**: the rule from the table above and why this case violates it.
- **Impact**: the edit that would slip past the suite, the change the test blocks, or the number of files a maintainer must open to find one behavior.
- **Evidence**: `file:line` for each cited assertion, or the file list for a sprawl finding.