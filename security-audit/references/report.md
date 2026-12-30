# Security audit report contract

Use this structure for every review, including brief or time-pressured requests. Never omit coverage limits or collapse severity and confidence. Never print raw secret values—replace them with `[REDACTED]`.

## Required sections (in order)

### 1. Scope and coverage
- **Inspected paths:** Exact files or directories read.
- **Diff scope (diff mode only):** Base and head compared, whether uncommitted and untracked files were included, and that unchanged code was read only as needed to trace the change.
- **Lenses inspected vs. skipped:** Which categories from `references/lenses.md` applied and which were skipped.
- **Checks run vs. not run:** Commands or optional scanners run, plus every check not performed (for example: scanners unavailable, offline mode / no external advisory queries, no live probing, no lockfile present).
- **Review boundary:** Explicit statement that this is a read-only source review with the listed coverage limits, not a security certification or release sign-off.
- **Already-tracked open gaps:** Real security gaps already covered by an open issue in the project's tracker, listed with their tracker identifiers and current state (and any parent epic vs child status mismatch) so they stay visible without being duplicated in Confirmed findings.

### 2. Confirmed findings
Include only risks verified directly in source. Rank by practical impact. If none were verified in the inspected scope, state "None confirmed in inspected scope."

For each finding, include all of these fields:

#### N. [Concise title]
- **Severity:** `HIGH | MEDIUM | LOW`
- **Confidence:** `High | Medium | Low` (separate from severity; state what was verified in source and what depends on callers or runtime context)
- **Trust boundary:** Which boundary is crossed (for example, authenticated tenant input to another tenant's record).
- **Attacker prerequisites:** What access, input, or position an attacker needs.
- **Observation and impact:** What the code actually does and the concrete security consequence.
- **Evidence:** Exact `file:line` references for every involved site (for cross-parent flaws, cite both the authorization check lines and the unconstrained lookup line).
- **Recommended fix:** The smallest change that closes the flaw, and where it belongs (for example, constrain the lookup to the authorized parent). Describe it only; never apply it. If the right fix depends on an unverified assumption, say so.
- **Verification limits:** What static source review alone did not verify (for example, runtime callers, external gateway checks, or live exploitability).

### 3. Scanner leads and unresolved questions
Place here:
- Unverified scanner alerts (never mixed into confirmed findings).
- Dependency manifests with unresolved version ranges and no lockfile: cite `file:line`, state that exact installed versions and CVE status are unresolved, and do not assert a CVE.
- Missing files, dynamic dispatch, or runtime assumptions that could not be confirmed from source.

### 4. Evaluated safe controls (when applicable)
When the user asks about a specific component or a pattern looks superficially risky but is safe on the shown path (such as a fixed-format `shell=False` subprocess call), cite exact `file:line` and explain briefly why the shown path does not present that vulnerability class.

## Severity scale

- **HIGH:** Source-verified bypass of authentication, authorization, or tenant isolation; direct injection/RCE; or exposed active credential/sensitive data across a trust boundary.
- **MEDIUM:** Concrete security weakness with narrower blast radius, stronger prerequisites, or defense-in-depth failure (for example, weak session/CORS config or unsafe error disclosure).
- **LOW:** Minor hardening gap or low-impact configuration weakness with demonstrated relevance.

## Confidence scale

- **High:** Full control and data flow verified directly in the inspected source.
- **Medium:** Risky path verified in source, but reachability or mitigating controls depend on uninspected callers or deployment configuration.
- **Low:** Partial source signal only; keep in **Scanner leads and unresolved questions** until verified.
