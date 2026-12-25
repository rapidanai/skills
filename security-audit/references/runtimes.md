# Runtime guidance

Use the host's exposed tool schemas rather than assuming tool names or parameters from another runtime.

| Host | Clarification | Read-only analysis | Explicit invocation |
| --- | --- | --- | --- |
| Codex | Available question tool, or chat | File/search tools and read-only shell commands | `$security-audit` |
| Claude Code | Available question tool, or chat | Native Read/Grep/Glob and read-only Bash | `/security-audit` |
| Hermes | `clarify` when exposed, or chat | Native file/search tools and read-only `terminal` | Ask to use `security-audit` |

Keep audits read-only in all runtimes. Skip commands that modify the checkout, install dependencies, or write caches into the target repository.

In Claude Code, the built-in `/security-review` is a quick alternative for pending branch changes. Use this skill's diff mode when the full evidence and coverage report is wanted. Neither replaces a repository audit.

Run small or focused audits in the current session. For large multi-component repositories, read-only subagents may inspect separate areas in parallel when permitted; pass the absolute target path, read-only boundary, and required `file:line` evidence format, and verify all returned citations before reporting.
