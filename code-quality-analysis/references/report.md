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
- **Distinguish composition from competing paths.** A hook or method that calls an injected callback prop (e.g. `onSave` passed as `onSave: writer.save` at the component call site) is forwarding to the same implementation, not opening a second route to the endpoint — trace what the prop binds to before counting competing patterns.
- **Verify producer formats before flagging formatters.** Before flagging date/string concatenation or boundary normalization as fragile (such as appending a fixed time suffix), read what the producer actually writes and what every caller passes. Discard the finding when all reachable callers supply the expected shape. For normalizers that build an object key-by-key, diff its keys against the actual backend response schema to see whether any current field is already dropped rather than only hypothetical future ones.
- **Re-rank delegate severity by consequence and check documented legacy rules.** Private package names labeled `prototype`, dated historical verification logs, comment-only tracker IDs, or documented legacy identifier/CSS aliases (check project glossary/ontology `legacyExceptions` and `AGENTS.md` first) are LOW or unranked leads, never HIGH merely because they touch naming or policy text.
- **Keep audits read-only.** Skip checks that write to the checkout, including builds targeting `dist/` or `build/`. Treat building into a directory served live by a running app as mutating the running preview, not merely local output. When running tests that fixtures isolate to temp databases/dirs, disable runner caches and bytecode writes (`-p no:cacheprovider`, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR` outside the checkout) so the suite itself does not dirty the checkout; use `--check`/dry-run flags on code generators instead of write modes, and confirm `git status --short` is unchanged after checks. Record skipped checks in coverage.

End with a short overall pattern summary and open questions/coverage limits. For completed changes, summarize measured before/after code metrics using [code-metrics.md](code-metrics.md), including behavior and verification results. For read-only reviews, do not present proposed code as a measured after-state. Detailed changes and prescriptions belong in the optional plan. Never present proposed changes as completed work.