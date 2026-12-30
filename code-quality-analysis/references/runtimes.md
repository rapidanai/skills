# Runtime guidance

Use the host's exposed tool schemas rather than assuming tool names or parameters from another runtime.

| Host | Clarification | Analysis and delegation | Explicit invocation |
| --- | --- | --- | --- |
| Codex | Available question tool, or chat; some input tools are restricted by mode | Shell/file tools; native subagents such as `spawn_agent` when exposed and permitted | `$code-quality-analysis` |
| Claude Code | Available question tool, or chat | Native Read/Grep/Glob/Bash tools and read-only subagents when exposed and permitted | `/code-quality-analysis` |
| Hermes | `clarify` when exposed, or chat | Native file/shell tools and `delegate_task` when exposed and permitted | Ask to use `code-quality-analysis` |

On Hermes, `clarify` caps `choices` at 4 items per question and auto-appends an `Other` free-text row. Because the 5-lens Focus question plus `Explain this` exceeds 4 choices, bundle the common presets into 3 choices plus `Explain this` (e.g. all applicable lenses, backend + frontend + test suite, test suite only, Explain this) and note in the prompt that `Other` accepts any custom lens mix or path scope.

On Hermes, parallel `delegate_task` batches in an interactive session run in the background and deliver their results only between turns, after the parent ends its turn. Run baseline suites and finish local work that does not depend on delegates before dispatching or while they run, then give a one-line status and end the turn — never poll live transcript or artifact files to wait for children. Match the live `delegate_task` schema (typically `tasks: [{goal, context}]`; omit parameters such as `toolsets` or `role` unless the exposed schema lists them), and note that delegate results are unverified leads until you read each cited `file:line` yourself. For local contract checks on FastAPI backends, point any probe at a disposable SQLite DB outside the checkout with Alembic upgraded first rather than the working database file.

Run narrow or small reviews in the current session. Treat delegation as an optimization for broad, multi-lens audits. When delegation is unavailable, disallowed, or fails, finish the selected passes locally and disclose any actual coverage limitation; do not install tools or change configuration.

Pass the full lens brief and discovered context to each delegate; do not assume it inherits the conversation or working directory. Use the current delegation schema for roles, context, and working-directory fields. Ask for read-only analysis and no further delegation. Keep model selection as configured unless the user authorizes a change.

The same bundled plan template works in all three hosts. Honor a project's existing plan directory; otherwise use `docs/code-quality/plans/`. Do not require `.hermes/plans/`, `.claude/plans/`, or another installed skill.