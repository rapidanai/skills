---
name: code-quality-analysis
description: Use when asked for a codebase quality review, SOLID analysis, design inconsistencies, test-suite quality, agentic discoverability, dead code, or orphaned artifacts.
license: MIT
metadata:
  version: "1.6.0"
  author: Jon Deavers
---

# Code Quality Analysis

Analyze code through five lenses: backend SOLID, frontend SOLID, the test suite, agentic discoverability, and orphaned artifacts. Any lens or combination is selectable, including the test suite on its own. Reports describe practical problems with verified `file:line` evidence. Plans prescribe implementation separately. Presentation can be Developer, Plain language, or Learning; analysis quality stays the same.

## Runtime adaptation

This skill supports Codex, Claude Code, and Hermes without requiring another skill, MCP server, local model, or delegation. Use [runtime guidance](references/runtimes.md) when you need to map a host-specific interaction to available tools. Resolve reference links relative to the installed skill; resolve project paths relative to the repository under review. Respect the user's scope and repository instructions.

## Workflow

### 0. Set scope and start

When the target checkout or paths are clear, start the review in the same turn. Defaults: Developer presentation, findings only, read-only, all applicable lenses **within the requested target**. A named path or lens narrows that scope; honor supplied choices, including requests for Plain language, Learning, or a plan. No question is needed just to confirm a default. State material defaults and actual coverage in the report.

Ask only when a missing decision materially changes the work (for example, two plausible checkouts), or the user requests a choice. Use [questions.md](references/questions.md) for those decisions and [modes.md](references/modes.md) for presentation or “Explain this”. Report-only work never needs a refactor-appetite decision; a plan never authorizes implementation.

### 1. Discover the stack

Check `docs/code-quality/stack-discovery.md` and use the [discovery freshness rules](references/stack-discovery-format.md). If the recorded baseline matches relevant inputs and paths, reuse it without rescanning manifests or command sources. If discovery is missing, unverified, or stale, inspect current files; refresh only affected fields when the change is localized. Always inspect current finding evidence, regardless of discovery reuse. Never infer paths from framework knowledge alone.

Keep discovery in working context unless a write is authorized. A read-only review adds or refreshes no files and does not run checks that write into the checkout. Respect any restriction on paths you may inspect, and disclose resulting coverage gaps.

### 2. Analyze

Read only the relevant sections of [lenses.md](references/lenses.md). Handle one-path or one-lens reviews and small checkouts in the current session. Consider up to five independent read-only delegates only for a broad audit with multiple selected lenses and enough independent work to justify handoffs. If delegation is unavailable, disallowed, or fails, finish the selected work locally with the same evidence standard.

Give each delegate its lens brief, discovered paths, absolute repository root, scope, and the instruction to return `file:line` observations without prescriptions or further delegation. Do not seed suspected issues. Skip lenses with no relevant path and say why. If a selected test lens has no test root, record no suite present; for a static/SPA project, include build/ops tooling or auxiliary servers in a selected backend lens when present.

### 3. Verify and report

Use [report.md](references/report.md) for all modes. Read each finding's cited source yourself, verify line numbers and context, discard unsupported observations, and merge duplicates. Require a concrete consequence, such as incorrect behavior, repeated change sites, or demonstrated testing/navigation difficulty. For test findings, use the category-specific evidence in [tests.md](references/tests.md): a behavior the test misses, an independently unsupported compatibility claim, or a documented navigation/maintenance cost from fragmentation. SOLID heuristics are investigation cues, not reasons to impose abstractions. Distinguish framework requirements from avoidable design problems. Consult [ecosystem notes](references/ecosystem-notes.md) where applicable.

Confirm potential orphans with a second search using alternate names and dynamic-reference patterns. Lack of an internal caller does not prove a public API is unused; historical migrations can remain necessary. Report unresolved usage as uncertainty, not confirmed dead code. Explicitly distinguish lenses with no findings from skipped or incomplete lenses. Do not invent findings. Report inspected/skipped/inaccessible scope and checks actually performed. This review is not a comprehensive security, correctness, performance, or accessibility audit.

### 4. Plan when requested

If a plan was requested, produce it using [plan.md](references/plan.md) in the selected mode. Otherwise stop at findings. Return plans in chat unless writing one is authorized; when saving, follow the project convention or use `docs/code-quality/plans/<descriptive-name>.md`.

### 5. Implement only when authorized

Before editing, capture the baseline needed for a comparable code-quality evaluation. Implement only the approved scope in dependency order. Derive new-file conventions from the checkout. Run the relevant lint and tests identified in discovery, distinguish existing failures from regressions, and report checks that could not run. Refresh discovery when the project shape changes. Commit, push, deploy, or run database upgrades only when those actions are authorized; this skill grants no extra permission.

### 6. Compare measured code quality

After an authorized implementation, use [code-metrics.md](references/code-metrics.md) to compare the same code scope with the captured baseline. Report deterministic measurements such as physical source lines, files changed, and relevant tests or lint results alongside observed behavior. Report added and deleted lines separately; a net line reduction alone is not proof of quality. A review or plan without implemented changes has no after-state: identify useful baseline checks and proposed success criteria, but do not fabricate after metrics.

## Optional integrations

Existing local-model delegation may be used when configured and suitable, but do not change global model settings to run this skill. It is not required.

## Embedded evaluations

When maintaining or evaluating this skill, use [evals/README.md](evals/README.md) for runnable fixtures, behavioral scenarios, and scoring. Do not run or load the eval suite during ordinary user audits. Fixture validation is not evidence that an assistant follows the skill; behavioral results and code-change measurements must be reported separately.
