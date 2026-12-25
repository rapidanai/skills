---
name: demo-video
description: Use when asked to make, script, record, narrate, or update a product demo, walkthrough, or feature-tour video of a web app, or to refresh an existing demo after the product changed.
license: MIT
metadata:
  version: "1.1.0"
  author: Jon Deavers
---

# Demo Video

Record a real web app with a scripted browser, time every action to the narration, and rebuild the video from files. The scripts here are shared by every demo. Each video keeps its own settings, scenes and script in a **demo folder**, so it can be updated later by re-recording only what changed.

## Ground rules

- **Show real results.** Every score, finding and draft on screen comes from a real run. Never edit data to look better or worse. Label cut waiting time on screen, and label future features as planned.
- **Estimates are not results.** If a shown cost or time would mislead, show the user the choices: keep it and add a note, or show an estimate in its place. An estimate in the app's own field needs the user's decision, the word "Est." beside it, its basis on a card, and narration that agrees. Never do this to scores, findings or drafts.
- **Write result-dependent narration after the run.** Results vary; the script follows them.
- **Agree on a spending limit** before any paid model run or voice generation. Track the total against it. Never repeat a paid call just to retry; check whether the first one worked.
- **Never handle secrets.** Do not open `.env` files or accept keys in chat. The user signs in to services.
- **Keep private things out of frame:** keys, real email addresses, internal host names, other apps. Use example data. Do not use other companies' logos, unlicensed music, or more than short excerpts of someone else's material.
- **Say that an AI voice narrates**, on the title or closing card.
- **Keep approved versions.** Raise `version` in `demo.json` for a new cut. Do not use `--force` on an approved file.
- **Publishing is the user's step.**

## Choose the path

- `demo.json` exists for this video → [update it](references/updating.md).
- Otherwise → make a new one, below.

Commands and tools differ by host: see [runtimes](references/runtimes.md) for setup and voice services.

## Make a new demo

1. **Read the product, then interview the user.** Ask only what the project cannot answer: audience and where it will be shown, length, title and byline, features and story, example content, planned features to mention, voice, spending limit.
2. **Get the design approved before building.** One page: chapters with target lengths, what each shows, the voice, what runs for real, cost limit, and what is left out.
3. **Prepare an isolated app.** Give it its own database and port. Save a named copy of the data at each point a scene starts from, and write a reset command. See [app states and scenes](references/scenes.md).
4. **Create the demo folder** outside the product's repository: `python3 <skill>/scripts/new_demo.py <folder> --name slug --title "Product" --base http://127.0.0.1:PORT`. Then run every script from inside that folder.
5. **Do the real runs** the story needs and save the state after each. `timelapse.js` records a long run as stills.
6. **Write the script** in `voice/script.json`: one entry per beat, one idea per beat, spoken style, numbers as words. Check each claim against the app or the saved results.
7. **Write the scenes** in `scenes.js`. Run `narrate.py standin` for silent timing, then `record.js --all --dry` until every scene works.
8. **Get the script approved, then generate the voice** and split it. See [narration](references/narration.md).
9. **Record** (`record.js --all`), draw cards (`cards.js`), order the segments in `edl.json`, and build (`compose.py --draft`, then `compose.py`).
10. **Check, then hand over.** All of the checks below, then ask the user to watch it. Give them the video, captions and chapter list, and say what you did not verify.

## Scripts

| Command | Does |
| --- | --- |
| `node <skill>/scripts/record.js --list` | Lists scenes and their starting states |
| `node <skill>/scripts/record.js --all --dry` | Replays every scene fast; reports broken steps and how much each last screen changed. Replaces no take |
| `node <skill>/scripts/record.js <take>` | Records a take; the one it replaces moves to `takes/.previous` |
| `node <skill>/scripts/timelapse.js <take> --spend-approved` | Starts a real run and records its progress |
| `node <skill>/scripts/cards.js` | Draws chapter labels, notes and cards from `demo.json` |
| `python3 <skill>/scripts/narrate.py status` | Shows which lines are missing, changed, stand-in or ready |
| `python3 <skill>/scripts/compose.py --draft --from 3 --to 4` | Builds a quick preview of some segments |
| `python3 <skill>/scripts/compose.py` | Builds the video, captions and chapters |
| `python3 <skill>/scripts/check.py` | Checks the file and draws one frame per narration line |
| `python3 <skill>/scripts/narrate.py listen` | Transcribes the finished audio and compares it with the captions |

## Checks before handing over

- `check.py` passes, and you opened **every** `out/check-*.png`. For each frame: is the thing being described on screen, uncovered and readable?
- `narrate.py listen` shows no wrong words. Number formats and near-homophones are transcription noise.
- Recording and composing printed no warnings about narration running past its scene.
- Every number and claim in the script matches the saved results.

A passing script is not approval. The user decides whether the video is right.

## Common mistakes

| Mistake | Instead |
| --- | --- |
| A text selector matches a hidden or earlier element | Use a precise selector; add `>> visible=true` |
| Typing lands in the wrong field | Check the rehearsal screenshot, not only that the scene finished |
| The camera moves while the line is already being spoken | Put the move in the beat's `lead` |
| Judging sharpness from a small preview | Watch full screen at full size, or crop a frame at 100% |
| Checking only the frames under narration | Also look at a frame every two seconds where nobody is speaking |
| A pulsing element flickers in a time-lapse | Hold it steady in the stills; keep its real position |
| The subject is below the fold | `scrollTo` it, then look at the frame |
| Recording against an app that can start paid work | Turn its background worker off while recording |
| Buying the voice before the scenes work | Time them with `standin` first |
| Calling a scene unchanged because its last screen matches | The number covers the last screen only; look at scenes the product change touched |
