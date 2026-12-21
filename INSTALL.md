# Installation instructions for agents

When asked to install skills from `https://github.com/rapidanai/skills.git`, do the installation yourself. Reading this guide does not authorize an install or an audit.

## 1. Get the repository

Clone into a temporary directory or unused path. If using an existing checkout, confirm its origin and preserve local edits. Read this guide and `install.py` before running the installer. You need Git and Python 3; no extra packages. On Windows, `py -3` can replace `python3`.

## 2. Select the skills

Run `python3 install.py --list`. The installer finds top-level directories with `SKILL.md`.

| Request | Action |
| --- | --- |
| One or more names | Pass exactly those names to `--skills NAME [NAME ...]`. |
| All skills | Pass `--all`. |
| No selection, one skill available | Install the sole package. |
| No selection, several available, or an unknown name | Show the available names and ask before writing. |

## 3. Select the destination

Use the requesting agent’s runtime. Use project scope only when requested; do not ask for a host or scope the session already establishes.

| Runtime | Base command from repo root | Default parent directory |
| --- | --- | --- |
| Codex | `python3 install.py --agent codex` | `~/.agents/skills/` |
| Claude Code | `python3 install.py --agent claude` | `~/.claude/skills/` |
| Hermes | `python3 install.py --agent hermes` | `$HERMES_HOME/skills/software-development/` |

Append your selection. The installer creates a subdirectory named for each skill. For Codex or Claude Code project installs, append `--project /absolute/path/to/project`; the target is the user’s existing project, not this checkout. The corresponding parent is `.agents/skills/` or `.claude/skills/` within that project.

### Hermes profile resolution

Use the active profile’s `HERMES_HOME`. If the runtime reports a more authoritative home than the subprocess environment, pass it explicitly:

```sh
python3 install.py --agent hermes --skills code-quality-analysis --hermes-home /absolute/path/to/active/profile
```

Use `~/.hermes` only for the confirmed default profile. Do not infer the active profile from directories on disk. If it cannot be determined, ask for its home. The home must already exist.

## 4. Install and verify

Run the command and check its exit status. It verifies every copied file and reports its destination. Identical copies require no writes. Different content and symlinks are preserved; name any conflict and get authorization before replacing it, unless already granted. Back up local edits and replace only the requested skill directory.

A host’s native installer is also valid. Honor its scan, approval, and destination rules. Give it a package path such as `code-quality-analysis`, not the repository root. For Codex’s bundled GitHub installer, use `--repo rapidanai/skills --path code-quality-analysis`; locate the script through the installed skill. Do not install a second copy.

If Python is unavailable, copy each selected package in full after checking the destination. Include references, scripts, assets, and metadata. Compare the installed files with the source. Never bypass a native installer’s rejection by changing methods.

Check for `SKILL.md` and all bundled files. Use the host’s skill listing, if available, before claiming it found the skill. Report the destination, any blocker, and whether a fresh session is needed. Do not restart a shared Hermes gateway. The install is independent of the checkout; clean up only temporary files you created.
