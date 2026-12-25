# App states and scenes

## The demo folder

| File | Holds |
| --- | --- |
| `demo.json` | Name, version, title, byline, chapters, notes, planned features, brand, base address, reset command, allowed length in `seconds`, voice settings |
| `scenes.js` | One entry per take |
| `voice/script.json` | Narration text by beat id |
| `edl.json` | Segment order |
| `takes/`, `cards/`, `voice/beats/`, `out/` | Generated files |

Keep `takes/` and the saved states: they make the next update cheap. Back them up; the scaffold's `.gitignore` leaves them out of git.

## Starting states

A scene must start from the same data every time. Many scenes change that data, so each names a `state`, and `demo.json` holds a `reset` command where `{state}` is replaced, such as `./reset.sh {state}`. It runs from the demo folder before each take and must:

1. Copy the saved state into the recording instance's own database. For SQLite, use its backup command, not a file copy of a live database.
2. Upgrade that copy to the product's current schema. Leave the saved state unchanged.
3. Start the app if it is not running, and return only when it answers.
4. Fail with a non-zero exit code if any step fails.

Run the recording instance with its background worker off so a click cannot start paid work. Point `DEMO_BASE` at a second instance with the worker on for real runs. Never point either one at the user's everyday data.

## Scenes

```js
module.exports = {
  review: {
    url: '/course#review', state: 'rejected', cursor: { x: 560, y: 420 },
    run: async r => {
      await r.beat('6a', async () => {              // holds until line 6a has been spoken
        await r.wait(1);
        await r.point('.score-card >> visible=true');
        await r.zoom('.score-card', { max: 1.3 });
      });
      await r.beat('6b', async () => { await r.zoom(null); await r.click('button:has-text("Refine")'); });
    },
  },
  run1: {                                            // long real run, recorded as stills
    url: '/course', state: 'brief', maxMinutes: 25,  // paid: false if it is free
    start: r => r.click('button:has-text("Generate")'),
    poll: async r => { const x = await (await r.ctx.request.get(r.base + '/api/run')).json(); return { label: x.stage, done: x.status !== 'running' }; },
  },
  title: { card: true, run: async r => { await r.show('title'); await r.beat('1a', async () => {}); } },
};
```

| Method | Does |
| --- | --- |
| `beat(id, fn, {gap})` | Runs `fn`, then waits for the narration to finish |
| `point`, `click`, `type` | Moves the visible cursor, scrolling first when needed |
| `scrollTo(x, {at})`, `scrollBy(px, ms)`, `top()` | Smooth scrolling; `at` is the height in the frame, 0 to 1 |
| `zoom(x, {max})`, `zoom(null)` | Zooms on an element, then back out |
| `wait(seconds)` | Pauses; shortened in rehearsal |
| `show('title')`, `show('next', i)`, `show('end')` | Card scenes; `next` reveals planned feature `i` |
| `r.p`, `r.ctx`, `r.dry` | The Playwright page and context, and whether this is a rehearsal |

If a scene waits on real time or downloads a file, use Playwright's own waits, not `wait`, so rehearsal does not cut it short.

## Segments

`edl.json` lists segments in order. Narration follows a take's own beats. Stills need theirs listed.

```json
[
  {"take": "title", "chapter": 1},
  {"take": "review", "chapter": 2, "in": 0, "out": 14.5},
  {"stills": "run1", "dur": 12, "note": "short", "beats": [["5a", 0.3]]}
]
```

`chapter` starts a chapter and shows its label (from the second one on). `note` shows a corner label from `demo.json`; use one on every segment with cut time.

For a look the settings cannot reach, copy the skill's `assets/cards.html` to `cards/cards.html` in the demo folder and edit it there.
