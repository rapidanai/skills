# Evidence-based report

Render according to [modes.md](modes.md). Keep the same finding identities, severity, confidence, evidence, across modes.

Begin with scope and coverage: selected lenses, inspected paths, sampling limits, inaccessible areas, and checks actually run. Briefly distinguish discovery reused, refreshed, and unavailable when it affects the evidence or checks. Distinguish “no findings in inspected scope” from “not inspected.” Rank by demonstrated practical consequence, not the number of SOLID labels. Merge only the same underlying issue across lenses; unrelated defects in one file remain separate.

## Finding record (Developer; retained as evidence in other modes)

### N. [Title] [HIGH | MEDIUM | LOW]
**Lens / concern**: Applicable lenses and relevant principle, if any.
**Observation**: What the source actually does.
**Practical impact**: Who or what is affected; concrete failure, change amplification, or navigation/testing burden.
**Evidence**: Verified `file:line` references, including both sites for a repeated pattern. A unique finding can have one citation.
**Confidence**: High / Medium / Low, with what was verified and what remains uncertain. Unsupported suspicions belong in open questions, not ranked findings.
**Divergence**: Number of competing instances where relevant.
**Agent impact**: What future AI-assisted work could get wrong or needlessly repeat.
**Session context**: Recent changes or migration-in-progress evidence, when applicable.

Learning adds a short “Why this matters” paragraph per finding. Plain language leads with the practical consequence and keeps the verified evidence in a concise appendix keyed to finding IDs. Do not hide unresolved risk to make the summary reassuring.

## Severity and evidence

- **HIGH:** evidenced significant behavior/data risk or repeated change failure with broad reach; state the affected behavior and reach. File size, a direct import, or a principle label is insufficient.
- **MEDIUM:** concrete local defect or recurring maintenance/navigation burden with limited reach.
- **LOW:** isolated clarity or housekeeping problem with demonstrated relevance.

Separate confidence from severity. Do not downgrade an unsupported guess to MEDIUM or LOW and report it anyway. Before reporting any finding, read the full relevant function/class and check callers, conventions, or dynamic discovery as needed. When verifying delegate counts of undocumented environment variables, interface methods, or hook parameters, inspect the full `__init__`/class/signature block and grep the whole file (e.g. `os.environ.get`) rather than trusting a partial tally — delegates routinely stop at the first config block and miss later overrides or omitted abstract methods. For divergence or pattern-split findings reported by delegates, verify exact counts and named examples with a direct search rather than trusting a delegate's ratio, and confirm that cited files actually serve the same concern before calling them competing variants (for example, client-side SPA routes vs. backend API paths). For read-only audits, run read-only test commands only and skip build commands that write into tracked or served output directories (`dist/`, `build/`), noting the skipped build in coverage limits. A clean/simple implementation is a valid outcome.

End with a short overall pattern summary and open questions/coverage limits. For completed changes, summarize measured before/after code metrics using [code-metrics.md](code-metrics.md), including behavior and verification results. For read-only reviews, do not present proposed code as a measured after-state. Detailed changes and prescriptions belong in the optional plan. Never present proposed changes as completed work.
