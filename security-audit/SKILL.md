---
name: security-audit
description: Use when asked for a read-only repository security audit, trust-boundary review, authorization or tenant-isolation check, or dependency and configuration risk review.
license: MIT
metadata:
  version: "1.0.0"
  author: Jon Deavers
---

# Security Audit

Perform a read-only security review of repository source, configuration, dependencies, and tests. Produce source-supported risk findings and explicit coverage limits—never a certification badge or release sign-off.

## Non-negotiable boundaries

- **Read-only checkout:** Never modify, format, or write files in the target repository.
- **No live probing or execution:** Never contact a running service, probe endpoints, validate tokens, or execute untrusted project code merely to scan it.
- **No secret harvesting or leakage:** Never read ignored `.env`, credential, or private-key files. Never print raw secret values in reports; redact any secret material observed in tracked files.
- **No unauthorized external transfer:** Never send repository code, manifests, or metadata to external APIs or scanner registries without explicit user privacy approval.
- **No fabricated certainty:** Never invent a CVE, vulnerable version, exploitability claim, or "clean bill of health" from an unpinned range, a scanner alert alone, a missing file, or an unrun check.

## Runtime adaptation

Use [references/runtimes.md](references/runtimes.md) for Codex, Claude Code, or Hermes specifics. Resolve skill links relative to this directory and target paths relative to the checkout. No scanner, MCP server, or subagent is required.

## Workflow

### 1. Discover stack, trust boundaries, and entry points

Inspect the requested scope before ranking any risk:
- Identify the languages, frameworks, entry points, data stores, external calls, and configuration/dependency manifests present.
- Map trust boundaries: which inputs, identities, or parameters are caller-controlled versus trusted.
- Note files or areas outside scope, inaccessible, or absent (such as missing lockfiles).

### 2. Trace applicable security lenses

Read [references/lenses.md](references/lenses.md) and review only the categories applicable to the discovered stack. Explicitly record inapplicable categories as skipped.

For every security-sensitive path:
- Trace untrusted input or caller identity from entry through validation, authorization, execution/storage, and output.
- Verify **parent-child and tenant isolation** across both the authorization check and the underlying data lookup; checking an outer parameter without binding the fetched child record to the authorized owner is a cross-tenant/cross-parent flaw.
- Verify **sinks before claiming injection**; read the exact call and literal arguments so safe controls (such as a fixed-format argument list with `shell=False`) are not misreported as injection.

### 3. Run optional scanners only as leads

Read [references/tools.md](references/tools.md) before invoking any local scanner. Tools are optional leads, never required engines and never proof by themselves.
- Do not install missing scanners.
- Skip any tool that is unavailable or requires disallowed network access, and record the skipped check in Coverage.
- Independently verify every scanner alert in source before promoting it to a confirmed finding.

### 4. Verify and report

Follow the exact structure in [references/report.md](references/report.md).
- Re-read every cited `file:line` in the target source to confirm exact line numbers and behavior.
- Separate **Confirmed findings**, **Scanner leads and unresolved questions**, and **Evaluated safe controls**.
- Give every confirmed finding explicit **Severity** and separate **Confidence**, plus trust boundary, attacker prerequisites, impact, exact `file:line` evidence, and verification limits.
- Under time or sign-off pressure, keep the report concise while preserving all required fields, exact citations, and explicit coverage limits—never issue an approval or security clearance.

## Embedded evaluations

Use [evals/README.md](evals/README.md) only when maintaining or evaluating this skill, never during an ordinary repository audit.
