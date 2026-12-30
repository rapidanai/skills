# Evidence-based report

Render according to [modes.md](modes.md). Keep the same finding identities, severity, confidence, and evidence across modes.

Begin with scope and coverage: selected lenses, inspected paths, sampling limits, inaccessible areas, and checks actually run. Briefly distinguish discovery reused, refreshed, and unavailable when it affects evidence or checks. Distinguish "no findings in inspected scope" from "not inspected." Rank by demonstrated practical consequence, not the number of SOLID labels. Merge only the same underlying issue across lenses; unrelated defects in one file remain separate.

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

Learning adds a short "Why this matters" paragraph per finding. Plain language leads with the practical consequence and keeps verified evidence in a concise appendix keyed to finding IDs. Do not hide unresolved risk to make the summary reassuring.

## Severity and evidence

- **HIGH:** evidenced significant behavior/data risk or repeated change failure with broad reach; state the affected behavior and reach. File size, a direct import, or a principle label is insufficient.
- **MEDIUM:** concrete local defect or recurring maintenance/navigation burden with limited reach.
- **LOW:** isolated clarity or housekeeping problem with demonstrated relevance.

- **Verify before ranking.** Read the full function or class and check callers, conventions, or dynamic references as needed. Keep confidence separate from severity; an unsupported guess belongs in open questions. A clean implementation may have no findings.
- **Verify delegated counts.** For environment variables, methods, or hook parameters, read the full `__init__`/class/signature and search the file (e.g. `os.environ.get`) for overrides or omissions. For competing patterns, count the exact examples and check that they serve the same concern; SPA routes and backend API paths are different.
- **Trace before ranking.** Follow callback bindings before calling two paths competing implementations. Check producer and caller formats against real schemas before flagging normalization. Treat documented legacy aliases and dated verification records as intentional unless current code contradicts them.
- **Keep audits read-only.** Inspect a test command and relevant imports or fixtures before executing it; cache flags do not prevent database, network, or import-time writes. Run only relevant checks with known isolated effects. Skip builds targeting `dist/` or `build/`, generators without a dry-run mode, and checks that may change a running preview or external state. For safe Python suites, disable runner caches and bytecode writes (`-p no:cacheprovider`, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR` outside the checkout). Confirm `git status --short` is unchanged when Git is available, and record skipped checks in coverage.

End with a short overall pattern summary and open questions/coverage limits. For completed changes, summarize measured before/after code metrics using [code-metrics.md](code-metrics.md), including behavior and verification results. For read-only reviews, do not present proposed code as a measured after-state. Detailed changes and prescriptions belong in the optional plan. Never present proposed changes as completed work.
