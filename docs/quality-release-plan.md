# Audience modes and code-quality evaluation plan

Historical plan for replacing token estimates with measured changes to code and behavior. Scope at the time: four lenses, three presentation modes, question explanations, and packaged evals.

1. Preserve verified findings, impact, coverage, and false-positive checks across modes.
2. For read-only work, name the baseline and future checks without inventing an after-state.
3. After authorized edits, compare the same source scope, counting rules, behavior, and tests or lint. Report physical lines and added/deleted lines separately.
4. Test one read-only review and one isolated implementation. Keep prior runs as historical evidence.
5. Validate the package before publishing.

Fewer lines do not prove better code; good tests can add lines. Reject unsupported token-cost claims. Do not flag a dynamic plugin or a simple import without evidence. State coverage limits.
