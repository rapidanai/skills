---
name: security-audit
description: Use when asked for a read-only repository security audit, trust-boundary review, authorization or tenant-isolation check, dependency and configuration risk review, or a security review of a branch or diff.
license: MIT
metadata:
  version: "1.1.0"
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

When delegating broad passes to subagents, repeat the non-negotiable boundaries explicitly in every delegate brief — especially **no project code execution** (no pytest, TestClient, server startup, or importing project modules to call functions; stdlib `ast.parse` on file text and grep are fine), no live service probing, no `.env` or key reads, and no external network. Subagents coming from general code-quality audits default to running verification probes that this skill forbids.

## Workflow

### 1. Discover stack, trust boundaries, and entry points

Choose the mode from the request: **repository mode** (default) covers the whole checkout or the named paths; **diff mode** applies only when the user asks for a review of a branch, commit range, or pending changes.

In diff mode:
- Establish the base from the request or the repository's default branch, and state it. Use read-only Git commands; do not fetch, check out, or stash. Include uncommitted and untracked files when reviewing pending changes, but never open ignored or credential files.
- Read enough unchanged code to trace each changed path end to end; a diff hunk alone cannot establish a finding.
- Confirm findings the change introduces, exposes, or worsens. List pre-existing flaws noticed along the way separately, labeled as pre-existing.

Inspect the requested scope before ranking any risk:
- Identify the languages, frameworks, entry points, data stores, external calls, and configuration/dependency manifests present.
- Map trust boundaries: which inputs, identities, or parameters are caller-controlled versus trusted.
- Note files or areas outside scope, inaccessible, or absent (such as missing lockfiles).
- Check the project's issue tracker for prior security-audit epics and open security tickets before finalizing findings. Cross-reference already-ticketed open gaps (such as a filed sign-in or role requirement) by their tracker identifier instead of reporting them as new defects — and when tickets are slated to become implementation specs, avoid creating duplicate children for them. Re-read any prior audit's unticketed/unresolved list and verify each lead in current source: close what source now proves safe or broken, and carry forward what remains unproven. Flag tracker inconsistencies (such as a Done parent epic that still has an open security child) in Scope and coverage.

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
- Give every confirmed finding explicit **Severity** and separate **Confidence**, plus trust boundary, attacker prerequisites, impact, exact `file:line` evidence, recommended fix, and verification limits.
- Under time or sign-off pressure, keep the report concise while preserving all required fields, exact citations, and explicit coverage limits—never issue an approval or security clearance.

## Embedded evaluations

Use [evals/README.md](evals/README.md) only when maintaining or evaluating this skill, never during an ordinary repository audit.
