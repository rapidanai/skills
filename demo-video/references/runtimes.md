# Runtime guidance

Use the host's exposed tool schemas rather than assuming tool names from another runtime.

| Host | Clarification | Explicit invocation |
| --- | --- | --- |
| Codex | Available question tool, or chat | `$demo-video` |
| Claude Code | Available question tool, or chat | `/demo-video` |
| Hermes | `clarify` when exposed, or chat | Ask to use `demo-video` |

`<skill>` in the commands is this skill's own folder. Run scripts from the demo folder, or set `DEMO_DIR`.

## Requirements

- Node 18 or later. In the demo folder: `npm install playwright`, then `npx playwright install chromium`. Ask before installing. If a browser is already present, set `DEMO_BROWSER` to its program file instead.
- Python 3.9 or later with `numpy` and `opencv-python`.
- `ffmpeg` and `ffprobe` with H.264 support.
- For splitting real narration: `faster-whisper`. It can live in a separate Python environment.

## Voice

Any service that returns an audio file works. Prefer a connected tool where the user signs in themselves; never ask for a key in chat. If generation is asynchronous, note its id and fetch the result later instead of sending the text again. With no service, the user can record their own voice: `split` works on any clear recording of the text in order.

## Long steps

A full build takes minutes. Run it in the background and check drafts of single segments first. Record takes one at a time when they share an app instance, and avoid heavy work while recording: a busy computer drops frames.
