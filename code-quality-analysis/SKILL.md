---
name: code-quality-analysis
description: Use when asked for a codebase quality review, SOLID analysis, design inconsistencies, test-suite quality, agentic discoverability, dead code, or orphaned artifacts.
license: MIT
metadata:
  version: "1.7.0"
  author: Jon Deavers
---

# Code Quality Analysis

Review any combination of five lenses: backend SOLID, frontend SOLID, test suite, agentic discoverability, and orphaned artifacts. Report practical problems with verified `file:line` evidence. Keep findings separate from implementation plans.

## Runtime adaptation

Use the [guide for Codex, Claude Code, or Hermes](references/runtimes.md) as needed. Resolve skill links from this directory and project paths from the checkout. No other skill, MCP server, local model, or delegate is required.

When asked whether this installation is current, run `python3 scripts/check_update.py` from this skill directory. It only compares versions against the published `main` branch; report an unavailable check as unknown and do not replace installed files.

## Workflow

### 0. Set scope and start

Start a clear request in the same turn. Default to Developer mode, findings only, read-only, and all applicable lenses within the requested scope. A named path or lens narrows scope. Respect explicit choices and repository instructions.

Ask only if the answer changes the work or the user requests a choice. See [questions](references/questions.md) for scope and approvals and [modes](references/modes.md) for Developer, Plain language, Learning, and “Explain this.” Findings alone need no refactor appetite. A plan does not authorize edits.

### 1. Discover the stack

If `docs/code-quality/stack-discovery.md` exists, check it against the [freshness rules](references/stack-discovery-format.md). Reuse verified fields; discover only what the requested scope needs. Keep discovery in working context unless writing is authorized.

Before running project code or tests in a read-only review, inspect the command and relevant imports or fixtures for writes, database, network, and process effects. Run only checks that are relevant and known to keep effects in disposable or scratch locations; disabling caches alone does not establish this. Otherwise use source inspection and report the skipped check. Compare `git status --short` before and after checks when Git is available.

### 2. Analyze

Read only the selected [lens sections](references/lenses.md). Handle small reviews locally. For broad work that benefits from parallelism, use available read-only delegates; finish locally if delegation is unavailable or unhelpful.

Give delegates the relevant lens brief, paths, scope, and any safely obtained baseline results. Ask for read-only `file:line` observations without prescriptions or further delegation. Avoid repeating expensive checks. Explain skipped lenses and missing test roots. In static/SPA projects, a selected backend lens includes build/ops tooling or auxiliary servers when present.

### 3. Verify and report

Use the [report format](references/report.md) in all modes. Read the cited source, confirm line numbers and practical impact, discard unsupported claims, and merge duplicates. For duplicated status or step catalogs, compare UI ordering and labels with the authoritative runtime contract before trusting a passing test; tests can faithfully freeze a wrong sequence. Report actual coverage and checks. Distinguish clean, skipped, and incomplete lenses. Use [category-specific evidence](references/tests.md) for test findings. SOLID is a search aid, not a mandate to add abstractions; check [framework conventions](references/ecosystem-notes.md).

Before ranking a lead, trace real callers, input and output shapes, runtime routes, documented compatibility, and whether a document is a historical record. Recompute delegated counts and `file:line` numbers yourself. Put hypothetical failures without a reachable path in open questions.

For suspected orphans, search again with alternate names and dynamic-reference patterns. Check external consumers and migration history where relevant. Unresolved usage is an open question, not confirmed dead code. A short verified findings list is not a cleanliness certificate: disclose sampling limits and material unranked maintenance leads without promoting file size, unused-looking artifacts, or warnings to defects. These lenses do not replace a security, correctness, performance, or accessibility audit.

### 4. Plan when requested

Use [plan.md](references/plan.md). Return it in chat unless authorized to save it. Use the project’s convention or `docs/code-quality/plans/<descriptive-name>.md`.

### 5. Implement only when authorized

Capture the baseline first. Edit only the approved scope, in dependency order and using checkout conventions. Run relevant tests and lint; separate existing failures from regressions and note unavailable checks. Refresh discovery if project structure changes. Commit, push, deploy, or run migrations only when authorized.

### 6. Compare measured code quality

Use [code-metrics.md](references/code-metrics.md) on the same scope before and after. Report physical lines, adds/deletes separately, files changed, observed behavior, and verification results. Fewer lines alone do not prove quality. Without implementation, name baseline checks and success criteria; report no measured after-state.

## Optional integrations

Use configured local-model delegation if suitable. Do not change global model settings.

## Embedded evaluations

Use the [eval guide](evals/README.md) only when maintaining or evaluating the skill, not during ordinary audits. Report fixture checks, observed assistant behavior, and code measurements separately.
