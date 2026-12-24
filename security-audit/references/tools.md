# Optional local scanners

Scanners are optional leads, never required engines and never proof of a vulnerability by themselves. Do not install missing tools. If a tool is absent or cannot run within the privacy boundary, skip it and record the gap in **Scope and coverage**.

## Privacy and execution defaults

- Never upload repository files, package lists, or snippets to external services without explicit user approval.
- Never run project build scripts or untrusted project code merely to satisfy a scanner.
- Verify every scanner alert against the actual source before promoting it to **Confirmed findings**; leave unverified alerts in **Scanner leads and unresolved questions**.

## Tool-specific rules

### Semgrep
- Run with local rules only and disable metrics (`--metrics=off`).
- Do not use `--config auto` or remote rule registries by default, because they make network requests and may transmit telemetry.

### OSV-Scanner
- Run only against resolved lockfiles where exact package versions are pinned.
- Default scans query external advisory APIs; use a local offline database (`--offline`) when network transfer is disallowed, or skip and disclose the unrun dependency check.
- Never convert a range-only manifest (for example, `pkg>=1,<2`) into a CVE verdict.

### Gitleaks
- Use for bounded Git-history or tracked-file secret review only.
- Keep redaction enabled (`--redact`, default 100%) so raw secret values never appear in logs, stdout, or reports.
- Never probe or validate discovered tokens against live services.

### Trivy
- Use only when IaC, container, or deployment configuration files make it relevant.
- Misconfiguration scanning is disabled by default in `fs`, `repo`, and `image` subcommands and must be opted in explicitly (for example, `--scanners misconfig`).
- Respect offline/no-network constraints and disclose if vulnerability or misconfig databases are unavailable.
