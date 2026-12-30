# Analysis Lenses

Use the relevant roots and commands from stack discovery. If a selected backend lens has no server root in a static/SPA repo, check build/ops tooling (`scripts/`, `bin/`, `tools/`) and auxiliary servers; record those paths in discovery. Otherwise explain a skip or note that no test suite was found. See the [dispatch rule](../SKILL.md#2-analyze) for broad audits.

---

## SOLID principles reference

Apply to both Agent 1 and Agent 2 using the idiomatic tells below.

| Principle | Core smell |
|-----------|-----------|
| **SRP** | Unit has >1 reason to change |
| **OCP** | Adding entity/status/role requires editing, not extending |
| **LSP** | Subclass/impl narrows preconditions, weakens postconditions, or raises unexpected errors |
| **ISP** | Consumer depends on surface area it doesn't use |
| **DIP** | High-level module directly imports concrete low-level concern |

These are search cues, not automatic violations. Report only a concrete consequence supported by the code: incorrect behavior, repeated change sites, unnecessary coupling obstructing a real change, or demonstrated testing/navigation difficulty. Simple switches, direct service/API imports, and a single implementation can be appropriate. Do not require interfaces, factories, DI, or more layers merely to match SOLID vocabulary. For each principle, sample breadth before concluding. Report violations with `file:line` and a one-sentence smell description.

---

## Agent 1 — SOLID (backend)

**Context to pass**: backend root from stack discovery.

Idiomatic tells per principle:
- **SRP** — HTTP handling + persistence + business rules + formatting mixed in one place.
- **OCP** — type-switches and isinstance/switch chains that grow with each new case.
- **LSP** — subclasses or interface implementations that raise errors callers don't expect.
- **ISP** — fat base classes, catch-all utility modules.
- **DIP** — direct imports of DB session, ORM model, or HTTP client inside business logic.

**Verification**: Before reporting a finding, read the full function or class body at the cited line. Do not infer a violation from a file name, directory placement, or function signature alone. Discard if the smell is absent when read in full. Trace callback and method wiring before counting competing paths: a method calling a callback supplied by its caller is composition over one path, not a second implementation. Never claim `@staticmethod` helpers cannot be unit-tested without instantiating their class — call them on the class to verify directly.

**Framework convention**: If a pattern is mandated by the framework's plugin/extension contract, do NOT report it as a SOLID violation. Examples: Moodle's `global $DB` inside `*_add_instance`/`*_update_instance`/`*_delete_instance` callbacks and the `*_supports()` feature-match expression; WordPress `add_action`/`add_filter` hooks; Rails lifecycle callbacks; Django signals. At most, note it once as "framework convention" so the orchestrator can filter it. Only report smells independent of what the framework forces.

---

## Agent 2 — SOLID (frontend)

**Context to pass**: frontend root from stack discovery.

Idiomatic tells per principle:
- **SRP** — components that fetch + transform + validate + render; hooks owning unrelated state.
- **OCP** — adding a field/entity/status requires touching N files in lockstep.
- **LSP** — wrappers that silently change the contract callers expect.
- **ISP** — prop interfaces with optionals only one caller uses; contexts that expose everything to everyone.
- **DIP** — components importing API functions or data sources directly instead of receiving them as props or via context.

Also: is client-side state ownership (local state / hook / server cache) legible from the code alone?

**Verification**: Before claiming a concern is not separated, explicitly state what IS already in a separate file or hook. Only report an SRP violation if the unseparated logic is actually present in the cited file — not merely absent from a dedicated module. Trace callback props to their source before reporting overlapping write ownership across hooks (two hooks passing `hookB.ask` down as a prop is one call path). A component importing the app's shared store/API singleton directly follows the dominant SPA convention — do not rate it HIGH without a demonstrated failure or change cost.

---

## Agent 3 — Agentic discoverability

**Context to pass**: all source roots from stack discovery.

Answer with evidence: "If an agent added a new entity tomorrow (routes, service, repo, frontend list + form + detail), what would it get wrong, and why?"

- **Pattern legibility** — can the canonical pattern for any concern be inferred from reading one representative file?
- **Naming truthfulness** — do filenames and class names match their actual contents?
- **Convergence vs. divergence** — how many variants exist per concern? Which dominates by count?
- **Stale artifacts** — files or docs describing something other than the current codebase.
- **Doc truthfulness** — compare `README.md`, `AGENTS.md` against reality. Check if documented absolute reference directories, environment configurations, or integration paths (e.g. `references/...`) actually exist in the checkout.
- **Hardcoded environments** — absolute paths to physical directories outside the active workspace, or system/user-specific layout assumptions that break portability for a fresh agent clone.
- **State consistency** — persistent state expectations silently discarded during save/serialize while other engine loops implicitly expect them intact.
- **Recent drift** — skim `git log --oneline -15`; has recent work diverged without doc updates?

Do not label anything "canonical" unless the code has clearly converged on it.

---

## Agent 4 — Orphaned artifacts

**Context to pass**: all source roots, test roots, asset directories, migration directories, and API client path from stack discovery.

**Model hint**: Use the configured model. Local-model routing is optional; every finding still requires source verification.

Goal: find anything no longer actively used by the running application. Prioritize evidence over suspicion — only report what you can cite.

### Load-bearing files (check FIRST)

Before flagging anything orphaned, read the project's own docs for files declared load-bearing: the README's repository-layout table, any "Guardrails for agents" / "do not delete" / "looks unused but required" section, `AGENTS.md`, and nested topic docs under `docs/` (search `docs/` for the module or filename before concluding it is unused — offline CLI tools, schema generators, and verification utilities packaged under an app directory are often declared in a subdirectory `README.md` rather than the root README). Files listed there are NOT orphaned even when no import site exists — they may be build inputs, dev-only code stripped from production, SEO/discovery keys, or workflow tooling. DO note when the doc's claim no longer matches reality (a declared file is gone, or a declared purpose is stale) — that is a doc-truthfulness finding, not an orphan finding.

### Routes
- List all backend route definitions (`file:line`).
- For each, search the API client layer (path from stack discovery) for a corresponding call. If no call exists anywhere in frontend or API client source, flag as potentially orphaned.
- **Exceptions**: infrastructure routes (health checks, metrics, webhooks called by third parties) are not orphaned — note them but do not flag.
- **Client-only SPA routes**: when the backend mounts a catch-all SPA fallback (`spa_fallback` or static mount serving `index.html`), a redirect or screen defined only in the frontend router still resolves on direct URL load once the SPA boots. Check for that fallback before claiming an SPA-only redirect route fails on direct entry; reserve 'no backend route' as context, not an orphan or broken-link defect.

### Dead code
- Exported functions, classes, or modules with no import sites anywhere in the project (grep/glob the full source tree). Grep the exported function name and the module stem separately — a module mentioned only in a package docstring listing or a test's expected-filename-set assertion is still uncalled dead code, and that listing test is the only thing pinning it in place.
- Commented-out code blocks longer than 5 lines.
- Feature-flagged code where the flag is hardcoded to off, or the flag name no longer appears in any config or env file.

### Comment noise
Code should be self-descriptive; a comment earns its place only when it adds information the code cannot express.
- Flag comments that restate the code: line-by-line narration, echoes of an obvious name or type, section banners that add nothing, or the same explanation repeated at several call sites.
- Report the comment and the code it duplicates with `file:line`, and state the concrete consequence (the comment can go stale without any check, or its density hides the logic).
- Do NOT flag comments that explain *why* — non-obvious constraints, workarounds, upstream bug links, ordering requirements, framework requirements, deprecation warnings, or docstrings the language or framework requires. License headers, shebangs, and linter/type pragmas are never findings.
- A long comment that documents an algorithm or invariant is not noise; judge by information added, not length alone.

### Orphaned files
- Source files not imported or required by any other file and not an entry point.
- Config files referencing paths, commands, or services that no longer exist.
- Migration files that appear obsolete: verify migration history and fresh-install requirements before flagging them; removed tables alone are not evidence of an orphan.

### Orphaned tests
- Test files whose subject module has been deleted or renamed (file no longer at the imported path).
- Test helpers or fixtures with no import, automatic registration, or runner-discovery path. Weak or vacuous assertions in reachable tests belong to the test-suite lens.

### Orphaned assets
- Static files (images, fonts, icons, CSS) not referenced in any source file or template.
- Translation / i18n keys defined but never referenced in source.
- Environment variables declared in `.env.example` but never read anywhere in source. Check the reverse direction too: variables read in code (`os.getenv`, `os.environ.get`, `_split_csv_env(name)`, or role/profile tuple loops building key names) that `.env.example` omits. Look at repo-root `.env.example` as well as package subdirectory files before claiming none exists, and resolve dynamic key construction before declaring a variable unread.

### Recent work rule
Run `git log --oneline -15`. If a finding touches code committed in the last 5 commits, note this explicitly — it may be a migration in progress rather than dead code.

### Confirmation rule
Before flagging anything as orphaned, do a second-pass grep across the full source tree using alternative search terms (partial name, string interpolation patterns). Dynamic references (string interpolation, reflection, `eval`, `require(variable)`) can mask real usage — if dynamic dispatch or external consumers leave usage uncertain, record an open question instead of calling it dead code. Severity is not a substitute for evidence.

---

## Agent 5 — Test suite

**Context to pass**: test roots, test framework and runner, and the source roots those tests cover, from stack discovery.

This lens reviews the tests as code. It is selectable on its own and alongside the server or interface lenses, and requires neither.

Goal, in priority order:

1. **Tests that cannot fail** — no assertion, an assertion on the test's own setup, a truth that holds for any implementation (`is not None`, `isinstance`, `len(x) >= 0`), a blanket `try`/`except: pass`, asserting a collaborator was called instead of the behavior the caller depends on, or a body that would still pass with the subject deleted. For each, name the edit that would break the behavior and confirm the test would still pass.
2. **Unnecessary backward-compatibility tests** — tests pinning a legacy path, format, or version that production code can no longer reach and that no supported consumer still uses. Check public surface, external consumers, reachability, and any stated compatibility promise before flagging; a published API, migration guarantee, wire format, or plugin contract is intentional and is not a finding.
3. **Test-file sprawl** — many files holding one or two tests each, one behavior area fragmented by operation, or a tree mirroring every source file one-to-one. Target: one file per module or cohesive behavior area, grouped sections, shared fixtures. Do not flag splits the runner requires, platform-specific suites, or one-file-per-command CLI layouts.

Read [tests.md](tests.md) for the practice standard, complete tell lists, verification rules, and rules to follow when an authorized change edits tests.

Do not report coverage gaps as findings, do not impose a coverage target, and do not flag shapes the test framework mandates. Orphaned tests belong to Agent 4. Return observations only — `file:line`, no prescriptions.