# Narration

## Write

One beat is one idea, usually one or two sentences and 3 to 12 seconds. Write for the ear: short sentences, plain words, numbers as words. Say what the viewer sees and why it matters. Hyphenated or invented product names may be misread; generate one short test line first.

## Time without paying

`narrate.py standin` makes silent files with estimated lengths. Record and compose with them to settle pacing. `check.py` fails while any stand-in remains, so one cannot ship by accident.

## Generate

1. Show the user the script and get it approved.
2. Group neighbouring beats into chunks of about a minute, usually a chapter. One request per chunk keeps the tone even.
3. `narrate.py text 6a,6b,6c` prints the chunk. Send exactly that text, once, with the voice and model in `demo.json`. Record the settings there so later updates match.
4. Save the result as `voice/<chunk>.mp3` and run `narrate.py split voice/<chunk>.mp3 6a,6b,6c`.
5. Read the match report. Transcribers write numbers as digits and can invent a phrase in a pause; listen to the beat before paying to replace it.

`split` and `listen` need a Python environment with `faster-whisper` and `numpy`, and a speech model on disk. `--download-model` fetches the model; ask the user before using it.

## Replace some lines

`narrate.py status` lists lines whose text changed since their audio was made. Regenerate those with the same voice, model and settings. A single short line can sound different from its neighbours, so generate the whole paragraph around it and split out what you need. Re-record any take whose beats changed length: takes are timed to the audio.
