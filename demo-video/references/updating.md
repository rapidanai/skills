# Update an existing demo

Re-record what changed and keep the rest.

1. **Read the demo folder:** `demo.json`, `scenes.js`, `voice/script.json`, and the product's changes since the takes were made. Each `takes/<name>/take.json` ends with the product `revision` it was recorded from, when known.
2. **Raise `version`** in `demo.json`, unless `out/` has no file for the current version. Approved files stay.
3. **Rehearse everything:** `record.js --all --dry`.
   - `FAILED`: a step no longer works. Open the `-error.png` screenshot, then fix the selector or rewrite the scene.
   - A high percentage: the last screen looks different. Compare `takes/<name>/end.png` with `takes/.rehearsal/<name>.png`. Cards and timestamps always differ a little.
   - 0%: the last screen matches. Earlier moments are not compared, so also review scenes that pass through anything the product change touched.
4. **Check the story.** Does each narration line still hold? Has a planned feature shipped? Do shown results still represent the product? If the change affects generated results, the old run is no longer honest evidence: do a new real run, within an agreed limit.
5. **Tell the user the plan:** scenes to re-record, lines to re-voice, new scenes, cost. Get agreement.
6. **Do it:** edit the script and scenes, regenerate changed lines, record only the affected takes, redraw cards if `demo.json` changed, and compose.
7. **Run every check** in SKILL.md on the whole video, not only the new parts.

A changed look across the whole product (new header, colours or font) means re-recording every take. Mixed versions of the interface in one video look like a mistake.

To undo a recording, move `takes/.previous/<name>` back to `takes/<name>`. Only one earlier copy of each take is kept.
