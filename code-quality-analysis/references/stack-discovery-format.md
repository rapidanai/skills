# Stack Discovery Format

Discover the project's shape from actual files. Use the current [freshness rules](#freshness-rules) before rereading manifests or commands. Keep discovery findings in working context; write `docs/code-quality/stack-discovery.md` only when authorized.

## What to discover

### Language & framework
Detect from: `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `pom.xml`, `*.csproj`, `build.gradle`, `requirements.txt`, `Gemfile`.
Record: primary language(s), framework(s), version(s) where visible.

### Source layout
- **Backend root**: directory containing server-side entry points and modules (look for `src/`, `app/`, `server/`, `api/`, or a framework-specific convention).
- **Frontend root**: directory containing client-side source files, if present (look for `src/`, `client/`, `web/`, `frontend/`).
- **Test root(s)**: directories containing test files (look for `tests/`, `test/`, `__tests__/`, `spec/`).
- **Asset directories**: static files, public assets (look for `public/`, `static/`, `assets/`).
- **Migration directories**: database migration files, if present.

### Test commands
Detect from: `package.json` scripts, `Makefile`, `pyproject.toml` `[tool.pytest]`, `Dockerfile`, `docker-compose.yml` / `compose.yml`, CI config (`.github/workflows/`, `.gitlab-ci.yml`, `.circleci/`).
List all candidate commands. Flag any that are ambiguous (multiple test runners, no obvious default).

### Code style & lint
Detect from: `phpcs.xml` / `phpcs.xml.dist`, `phpstan.neon`, `.eslintrc*` / `eslint.config.*`, `ruff.toml`, `pyproject.toml` `[tool.ruff]`, `clippy.toml`, `.pre-commit-config.yaml`, and framework checkers (e.g. Moodle `local_codechecker`).
Record the exact command to run a style check (e.g. `phpcs`, `vendor/bin/phpcs`, `ruff check .`, `eslint .`, or the framework's admin UI code-checker).

### API client convention
Where frontend-to-backend calls are defined: look for `api/`, `services/`, `lib/api`, `hooks/use*Query`, tRPC routers, OpenAPI generated clients, etc.
Record the directory path and the pattern used (fetch wrapper, axios, RTK Query, SWR, tRPC, GraphQL client, etc.).

### Key config files
List files that define the project's shape and expectations for agents:
`AGENTS.md`, `README.md`, `docker-compose.yml`, `.env.example`, `.tool-versions`, `.nvmrc`.

## Output file format

Use this structure in working context or, when authorized, in `docs/code-quality/stack-discovery.md`:

```markdown
# Stack Discovery

## Language & framework
- Language(s): ...
- Framework(s): ...

## Source layout
- Backend root: `path/to/backend`
- Frontend root: `path/to/frontend` (or "not present")
- Test root(s): `path/to/tests`
- Asset directories: `path/to/assets` (or "not present")
- Migration directories: `path/to/migrations` (or "not present")

## Test commands
- Backend: `<command>`
- Frontend: `<command>` (or "not present")
- Ambiguous: <note if unclear>

## Code style & lint
- Command: `<lint command>` (or "not present")

## API client convention
- Path: `path/to/api/client/layer`
- Pattern: <fetch wrapper | axios | RTK Query | SWR | tRPC | GraphQL | other>

## Key config files
- `AGENTS.md` — present / not present
- `README.md` — present / not present
- `docker-compose.yml` — present / not present
- `.env.example` — present / not present

## Discovery baseline
- Revision: `<Git commit verified, or unavailable>`
- Inputs: `<repo-relative paths used to derive roots, conventions, and commands>`

## Last verified
<ISO date, e.g. 2026-06-29>
```

## Freshness rules

1. **Cheap check first.** Verify that relevant recorded roots still exist and that the baseline identifies a valid commit and the input paths for the recorded fields. From the repository root, compare that commit with the current tree (for example, `git diff --name-status --find-renames <revision> --` and `git ls-files --others --exclude-standard`). This sees committed changes since the baseline and current staged, unstaged, and untracked additions. Include both sides of renames.
2. **Invalidate affected fields, not the whole map.** Changes to recorded inputs or newly added manifests, lockfiles, build/test/lint/CI configuration, project instructions, and source, test, or asset layout can invalidate the relevant fields. When a config changed, reread it and what it points to. Modifying implementation inside existing roots does not by itself invalidate stack discovery. If relevant inputs and layout are unchanged, reuse the recorded roots and commands without reopening their sources for discovery. Read current files as needed for findings regardless of cache status.
3. **Fall back to verification.** With no usable cache, missing metadata, an unavailable commit, inputs not covered by the comparison (such as ignored config), or an inconclusive check, verify relevant fields directly. An old verification date is not a substitute for a comparison. Respect strict path scope even when it prevents validating discovery.
4. **Persist only when authorized.** After discovery or a change to the map, record the verified commit and exact input paths only if the relevant on-disk inputs and layout match that commit. Otherwise mark the revision unavailable. Record removed roots as `REMOVED` when useful to explain drift. For a cache hit or a read-only review, leave the file and date unchanged.
