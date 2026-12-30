# Rapidan AI Skills

Reusable skills for Codex, Claude Code, and Hermes.

## Install with your agent

Ask your agent to install a named skill:

```text
Install code-quality-analysis from https://github.com/rapidanai/skills.git
```

The agent follows [INSTALL.md](INSTALL.md), installs for its own runtime, and verifies the files. Name the skills you want or ask for all of them. Existing installs with different content stay in place for review.

## Available skills

| Skill | Purpose |
| --- | --- |
| [code-quality-analysis](code-quality-analysis/SKILL.md) | Review backend and frontend design, tests, ease of finding code, and potentially unused files. |
| [demo-video](demo-video/SKILL.md) | Record, narrate, and update product demo videos of a web app. |
| [security-audit](security-audit/SKILL.md) | Run a read-only repository security review with source-backed findings and explicit coverage limits. |
| [voice-workshop](voice-workshop/SKILL.md) | Record your writing preferences and apply them to new copy. |

## Quick install

Clone with Git and run the command for your assistant. On Windows, use `py -3` if `python3` is unavailable.

```sh
git clone https://github.com/rapidanai/skills.git
cd skills

python3 install.py --agent codex --skills code-quality-analysis
python3 install.py --agent claude --skills code-quality-analysis
python3 install.py --agent hermes --skills code-quality-analysis
```

Codex and Claude Code default to a personal install. Add `--project /path/to/project` to install into one existing checkout. Hermes uses the active `HERMES_HOME`; outside that session, pass `--hermes-home /absolute/path/to/active/profile`. Start a new session after installing.

### Choose skills

Run `python3 install.py --list` to see what is available. Give one or more names to `--skills`, or pass `--all`. The installer copies the entire package, including references and UI metadata, without changing settings or installing dependencies. It checks for conflicts across the requested selection before copying.

### Manual installation

Copy the whole skill directory to the appropriate location in [the install guide](INSTALL.md). The repo root is not a skill. Hosted sessions need the package in their own environment; see [Codex](https://learn.chatgpt.com/docs/build-skills) or [Claude Code](https://code.claude.com/docs/en/skills) for discovery rules.

## Use it

| Assistant | Code quality | Security audit | Voice workshop |
| --- | --- | --- | --- |
| Codex | `$code-quality-analysis Review this repository.` | `$security-audit Review this repository.` | `$voice-workshop docs/home.md` |
| Claude Code | `/code-quality-analysis Review this repository.` | `/security-audit Review this repository.` | `/voice-workshop docs/home.md` |
| Hermes | Ask to use `code-quality-analysis` on the checkout. | Ask to use `security-audit` on the checkout. | `/voice-workshop docs/home.md` |

A clear code review starts read-only and returns findings in Developer mode. Name a path or lens to narrow the scope. Ask for a plan if you want one; plans do not authorize edits. The review verifies citations and explains coverage limits. It is not a comprehensive security, performance, accessibility, or correctness audit.

### Security audit

[security-audit](security-audit/SKILL.md) is the read-only security companion to `code-quality-analysis`. It inspects repository source, configuration, dependencies, and tests, separates verified findings from scanner leads and unresolved questions, and reports explicit coverage limits. It does not probe live services, read ignored credential files, execute untrusted project code, modify the checkout, or issue a security certification. Optional local scanners are leads only and are skipped when unavailable or outside the privacy boundary.

## Choose a presentation mode

- **Developer:** technical findings, citations, confidence, and impact.
- **Plain language:** practical consequences with a compact evidence trail.
- **Learning:** Developer detail plus short explanations.

The evidence standard stays the same. Switch modes during the review or choose **Explain this** when the skill asks a question. After authorized edits, use the [measurement guide](code-quality-analysis/references/code-metrics.md) to compare code and behavior; a line reduction alone does not show improvement.

### Voice workshop

Review one section at a time and record approved lessons in your local voice profile. Ask for new copy to apply the profile instead. Reinstalling the skill leaves your profile alone; this repo ships only the blank template. See [the skill](voice-workshop/SKILL.md).

## Quality and embedded evaluations

Use the [code-quality](code-quality-analysis/evals/README.md), [security-audit](security-audit/evals/README.md), and [voice workshop](voice-workshop/evals/README.md) scenarios to test assistant behavior. These commands validate the definitions and fixtures; they do not run an assistant.

```sh
python3 code-quality-analysis/evals/validate.py
python3 security-audit/evals/validate.py
python3 voice-workshop/evals/validate.py
python3 demo-video/evals/validate.py
```

See the [evaluation record](docs/quality-evaluation-notes.md) for runs, results, and limits.

## Update or uninstall

To check a Codex installation of `code-quality-analysis` against the version published on `main`, run:

```sh
python3 ~/.agents/skills/code-quality-analysis/scripts/check_update.py
```

For Claude Code or Hermes, run the same script from that agent's installed skill directory. The check needs network access, changes no files, and reports when it cannot reach the published version. To receive release announcements, use GitHub's **Watch → Custom → Releases** setting for this repository.

For an older installation without the checker, run the script from a current checkout and pass the older installed `SKILL.md` path: `python3 code-quality-analysis/scripts/check_update.py /path/to/installed/code-quality-analysis/SKILL.md`.

Use `git pull --ff-only` in the source checkout. An identical reinstall leaves files alone. To replace a differing copy, back up local edits, remove **only that skill’s installed directory**, then reinstall and start a new session. To uninstall, remove that same directory. Avoid duplicate personal and project copies unless you intend to maintain both.

## Development

Develop on `dev`; publish by merging `dev` into `main`. Follow the [branch rules](docs/branching.md) and [contributor instructions](AGENTS.md).

```sh
python3 -m unittest discover -s tests -v
```

The tests verify installation, protect existing files, and check for private content in distributed skills.

### Version history

- Repository `1.6.0`: adds the test-suite lens (`code-quality-analysis` `1.5.0`).
- `1.5.0`: adds the private-content check and documents voice-profile storage.
- `1.4.0`: replaces the `1.3.0` token estimate with measured code and behavior changes.
- `1.2.0`: adds audience modes, question explanations, evidence rules, and evaluations.
- `1.1.1`: adds URL-driven installation and Hermes profile selection.
- `1.1.0`: adds runtime-neutral guidance for Codex and Claude Code.
- `1.0.0`: imports the November 7, 2026 Hermes package.

### Unreleased

- `code-quality-analysis` `1.7.0`: adds a read-only update check for installed copies and tightens test-execution safety and review guidance.
- `demo-video` `1.1.0`: records at 2560×1440 and 60 frames per second, moves the camera before a line starts, shows select menus, and adds timed notes, per-segment fades and rules for on-screen estimates.
- `demo-video` `1.0.0`: records a web app with a scripted browser, times it to narration, and updates an existing video by re-recording only what changed.
- `security-audit` `1.1.0`: adds diff mode, a recommended-fix field, and lenses for cryptography, race conditions, and LLM features.
- `security-audit` `1.0.0`: read-only repository security audit companion with source-backed findings, optional local scanner privacy rules, and explicit coverage limits. See the [evaluation record](docs/quality-evaluation-notes.md).
- `code-quality-analysis` `1.6.0` skips setup questions for clear reviews, reuses current stack discovery, reserves delegates for broad audits, and uses separate evidence rules for each test-finding category. See the [smoke checks](docs/quality-evaluation-notes.md).

## License

[MIT](LICENSE), copyright Rapidan Intelligent Automations & Jon Deavers.
