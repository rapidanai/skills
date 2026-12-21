---
name: voice-workshop
description: Use when capturing or applying the user's writing voice.
license: MIT
metadata:
  version: "1.1.0"
  author: Jon Deavers
---

# Voice Workshop

## Two modes

- **Capture:** Review an existing page or document with the user. Save the rules their decisions establish.
- **Apply:** Read the profile before drafting new copy. Skip the review loop unless requested.

Ask if the mode is unclear. Edit copy and maintain the profile; publish, deploy, or commit only when asked.

## Runtime adaptation

Use the [guide for Codex, Claude Code, or Hermes](references/runtimes.md). Resolve references from this skill’s directory and content from the user’s project.

## Capture workflow

### 0. Resolve the target and load the profile

Use the page or document named in the request or command. If none is named, ask and wait.

Read `~/.voice-workshop/profile.md` before editing, or `~/.voice-workshop/<name>.md` for a named profile. If absent, create it from [the template](templates/profile.md). Check for a broken symlink first: restore its target from the documented mirror instead of creating a blank profile. On the first write each session, bump `Sessions` and update `Updated:`. See [profile format](references/profile-format.md).

### 1. Read the target and list its sections

Read the full source. List headings or natural blocks in order and wait for the user to confirm where to start, unless they already specified it. If the profile records earlier decisions, start where the user directs (normally the top), show the current text, and confirm what still holds. Reopen a settled decision only at the user’s request.

For a local web build, follow [web pages and previews](references/web-pages.md): read and edit source, then verify the rendered result.

### 2. Review one section at a time

1. Show the current section verbatim. Wait for the user’s reaction before suggesting a rewrite.
2. Apply their exact corrections and show the full revised section.
3. Get explicit approval before advancing. If the user asks to see the whole piece at once, still apply edits one at a time and capture lessons.

Follow [the review loop](references/review-loop.md) for ambiguous edits, proposals, and sign-off. For directional feedback, draft two or three options, apply the strongest, show the revised section in full, and list the alternatives on one line. Record the direction and applied before/after once approved.

### 3. Capture the lesson

After sign-off, save each transferable rule with its concrete before/after. Record the user’s decisions, not your taste or their silence. Replace any superseded rule. Confirm the update in one line.

Capture explicit standing rules immediately under Rules or Avoid. Scan the rest of the document and flag repeats as you reach them; leave unapproved rewrites to the user. A preferred-term rename is different: update all user-facing occurrences and verify them. On web pages this includes mock captions, alt text, and controls. Match the business owner’s terms (e.g. “homepage,” not “first screen”); scale claims to the size of the business.

### 4. Close

Report the edited sections, captured lessons, and profile path. Offer another page or a draft in the same voice. If stopping early, record signed-off sections, remaining work, open decisions, and the source files under Open questions. The note records status; the next session starts where the user directs.

## Applying the profile

Read the profile before writing and apply its Rules, Prefer, Avoid, and Patterns. Capture later corrections using the same lesson format.

When the user asks to apply their voice across future writing, explain [always-on vs. skills-only](references/applying.md) and end by asking which they want, even if their profile is blank. Wait for their answer before configuring anything. Then set up their choice for that host and report what changed.

## Pitfalls

- Keep the profile private: no public commits, quotes in a published skill, or filled templates. A synced mirror is a backup, not distribution. Store machine notes outside the skill or mark them for removal and verify the published copy is clean.
- Stay inside the requested copy. A rejected visual element is a component decision; use the [visual-label workflow](references/web-pages.md#rejected-visual-labels) before touching shared components.

## Verification

- Every edited section was shown and approved; every profile lesson traces to a user decision.
- The profile has the required sections. When asked to preserve it across sessions, verify the backed-up canonical target and writes through the documented path using [profile format](references/profile-format.md#verifying-a-moved-or-symlinked-profile).
- New copy used the profile and later corrections were captured. On local web builds, confirm the rebuilt HTML and screenshot the rendered section.
