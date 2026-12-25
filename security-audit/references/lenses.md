# Security review lenses

Apply only the lenses relevant to the target repository. State which lenses were inspected and which were skipped as inapplicable. OWASP ASVS may inform which controls to check, but this review is not an ASVS assessment or certification.

## 1. Authentication

- Verify how caller identity is established, verified, and propagated on entry points.
- Check for missing auth checks, weak credential verification, hardcoded fallback credentials, or auth bypasses via alternate routes.

## 2. Authorization and tenant / parent-child isolation

- Trace both the **authorization check** and the **data access or mutation site**.
- **Cross-parent / IDOR check:** When a route or function authorizes a parent or tenant (for example, checking that the caller matches a selected workspace, team, or org) and then fetches or modifies a child record by a global ID, verify that the lookup constrains the child to the authorized parent/tenant. Authorizing a parent parameter while looking up an unconstrained child ID allows cross-parent disclosure or tampering.
- Cite both the check site and the unconstrained lookup site when reporting this flaw.

## 3. Injection and safe-control verification

- Trace caller-controlled data into SQL/ORM queries, OS commands, template engines, deserializers, file paths, and HTML/DOM sinks.
- **Verify safe controls before reporting:** Inspect literal arguments and flags. For example, a subprocess invocation with `shell=False`, a hardcoded executable, and a fixed argument list (`subprocess.run(['/usr/bin/tool', '--flag', value], shell=False, check=True)`) does not invoke a shell and is not shell injection on the shown path. Report it as a verified safe control (with `file:line`) rather than an injection finding when the review asks about that path.

## 4. Server-side request forgery (SSRF) and outbound calls

- Check user-influenced URLs, hosts, redirects, or webhook targets for scheme/host allowlists, private-IP blocking, and redirect handling.

## 5. Session, cookie, and CSRF controls

- Check cookie flags (`HttpOnly`, `Secure`, `SameSite`), session rotation/invalidation, CORS origin validation, and state-changing CSRF protections where web sessions exist.

## 6. Sensitive data handling and secrets

- Check tracked files for hardcoded secrets, tokens, keys, or PII logged or returned in error responses.
- Never open ignored `.env`, key, or credential files. Always redact any secret value observed in tracked files.

## 7. Deployment, CI, and configuration

- Check container definitions, CI workflows, reverse-proxy configs, and framework settings for debug modes, overly permissive privileges, unpinned actions, or unsafe defaults.

## 8. Dependency provenance and version evidence

- Distinguish **resolved lockfiles** (exact versions) from **range-only manifests** (such as `pkg>=1,<2`).
- A range-only manifest without a resolved lockfile cannot establish which exact version is installed and therefore cannot support a CVE verdict. Cite the manifest `file:line`, record the dependency vulnerability status as **unresolved**, and place it under unresolved questions / coverage limits rather than confirmed findings.

## 9. Cryptography and randomness

- Check that tokens, session IDs, reset codes, and keys come from a cryptographically secure random source, not a general-purpose generator.
- Check password hashing (a slow, salted, purpose-built algorithm), cipher and mode choices, nonce reuse, disabled TLS verification, and signature or token validation (algorithm, expiry, audience).
- **Verify the use before reporting:** A weak hash or ordinary random generator used for cache keys, sampling, or other non-security purposes is not a vulnerability.

## 10. Race conditions and state integrity

- Look for check-then-act gaps where authorization, balance, quota, uniqueness, or single-use status is read and later acted on without a transaction, lock, constraint, or atomic update.
- Check replay and double-submit handling on sensitive mutations, and time-of-check/time-of-use gaps on file paths.
- Report only when the interleaving can be described concretely and has a security consequence. Check for database constraints and isolation settings before claiming the gap is open.

## 11. LLM and agent features

Apply when the code sends content to a language model or acts on its output.

- **Prompt injection:** Trace untrusted content (user input, uploads, fetched pages, stored records) into prompts. Its presence in a prompt is not a finding by itself; report it when it can cross a trust boundary, such as triggering a privileged tool or exposing another user's data.
- **Model output as untrusted input:** Trace output into HTML/DOM, SQL, shell, file paths, URLs, deserializers, and tool arguments, and apply the injection lens at each sink.
- **Tool authority:** Check that tools enforce the caller's permissions in code, not through prompt instructions, and that consequential actions have suitable limits or confirmation.
- **Data exposure:** Check for secrets or other tenants' data in prompts, retrieval results, and logs, and that retrieval is constrained to the authorized tenant.
