"""Narration files. Text lives in voice/script.json as {beat id: sentence(s)}.

  narrate.py status                      which beats are ready, stand-ins, changed or missing
  narrate.py text 1a,1b,2a               print one chunk to send to the voice service
  narrate.py standin [ids]               silent stand-ins with estimated lengths, to time scenes before paying
  narrate.py split chunk.mp3 1a,1b,2a    cut a generated chunk into one file per beat, with word times
  narrate.py listen [video]              transcribe a finished video and compare it with its captions

split and listen need faster-whisper; the rest need only numpy.
"""
import difflib
import os
import re
import subprocess
import sys
import wave

import numpy as np

import demo

SR = 48000
WORDS_PER_SECOND = 2.6
norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())


def write_wav(beat, samples):
    os.makedirs(demo.path("voice/beats"), exist_ok=True)
    with wave.open(demo.path("voice/beats", beat + ".wav"), "w") as w:
        w.setparams((1, 2, SR, 0, "NONE", ""))
        w.writeframes(samples.astype(np.int16).tobytes())


def record(beats):
    """beats: {id: (samples, word times, is stand-in)}"""
    durations, words = demo.load("voice/durations.json", default={}), demo.load("voice/words.json", default={})
    standins = set(demo.load("voice/standins.json", default=[]) or [])
    for beat, (samples, times, standin) in beats.items():
        write_wav(beat, samples)
        durations[beat], words[beat] = round(len(samples) / SR, 2), times
        (standins.add if standin else standins.discard)(beat)
    demo.save(durations, "voice/durations.json")
    demo.save(words, "voice/words.json")
    demo.save(sorted(standins), "voice/standins.json")
    print({b: durations[b] for b in beats})


def state(script):
    words, standins = demo.load("voice/words.json", default={}), demo.load("voice/standins.json", default=[]) or []
    out = {}
    for beat, text in script.items():
        if beat not in words or not os.path.exists(demo.path("voice/beats", beat + ".wav")):
            out[beat] = "missing"
        elif " ".join(w[0] for w in words[beat]).split() != text.split():
            out[beat] = "changed"
        else:
            out[beat] = "stand-in" if beat in standins else "ready"
    return out


def standin(script, ids):
    made = {}
    for beat in ids:
        t, times = 0.1, []
        for word in script[beat].split():
            length = 1 / WORDS_PER_SECOND * (0.6 + 0.08 * len(word))
            times.append([word, round(t, 2), round(t + length, 2)])
            t += length + (0.3 if word[-1] in ".?!" else 0.12 if word[-1] in ",;:" else 0)
        made[beat] = (np.zeros(int((t + 0.1) * SR), np.int16), times, True)
    record(made)


def speech_model(download):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper is not installed for this Python. Use a virtual environment that has it, plus numpy.")
    try:
        return WhisperModel("small", device="cpu", compute_type="int8", local_files_only=not download)
    except Exception as exc:
        sys.exit(f"The speech model is not on this computer ({type(exc).__name__}). Rerun with --download-model once the user agrees to the download.")


def split(src, script, ids, download):
    model = speech_model(download)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16)
    heard = [w for s in model.transcribe(src, language="en", word_timestamps=True)[0] for w in s.words]
    ref = [(b, w) for b in ids for w in script[b].split() if norm(w)]
    a, b = [norm(w) for _, w in ref], [norm(w.word) for w in heard]
    match = difflib.SequenceMatcher(None, a, b, autojunk=False)
    at = {m.a + k: m.b + k for m in match.get_matching_blocks() for k in range(m.size)}
    print("match", round(len(at) / len(a), 3), "heard differently:", [(" ".join(a[i:j]), " ".join(b[k:l])) for t, i, j, k, l in match.get_opcodes() if t != "equal"])
    if len(at) / len(a) < 0.8:
        sys.exit("The recording does not match this text. Check the beat ids and their order.")
    cuts = [0]
    for beat in ids[1:]:   # cut in the quietest stretch between the last word of one beat and the first of the next
        first = next(i for i, (x_, _) in enumerate(ref) if x_ == beat)
        before = next(at[q] for q in range(first - 1, -1, -1) if q in at)
        after = next(at[q] for q in range(first, len(a)) if q in at)
        lo, hi, hop = int((heard[before].end - .15) * SR), int((heard[after].start + .15) * SR), SR // 50
        level = [(np.abs(x[j:j + hop].astype(float)).mean(), j) for j in range(lo, max(hi, lo + hop + 1), hop)]
        quiet = [j for v, j in level if v <= min(level)[0] * 1.5 + 20]
        cuts.append((quiet[0] + quiet[-1]) // 2 + hop // 2)
    cuts.append(len(x))
    made = {}
    for beat, lo, hi in zip(ids, cuts, cuts[1:]):
        y = x[lo:hi]
        loud = np.where(np.abs(y) > 350)[0]
        s, e = max(0, loud[0] - SR // 12), min(len(y), loud[-1] + SR // 6)
        y, fade, offset = y[s:e].astype(float), SR // 100, (lo + s) / SR
        y[:fade] *= np.linspace(0, 1, fade)
        y[-fade:] *= np.linspace(1, 0, fade)
        times = [[w, round(float(heard[at[i]].start - offset), 2), round(float(heard[at[i]].end - offset), 2)] if i in at else [w, None, None] for i, (b_, w) in enumerate(ref) if b_ == beat]
        made[beat] = (y, times, False)
    record(made)


def listen(video, download):
    with open(video[:-4] + ".srt", encoding="utf-8") as fh:
        said = " ".join(" ".join(c.split("\n")[2:]) for c in fh.read().strip().split("\n\n"))
    segments = speech_model(download).transcribe(video, language="en", vad_filter=True, condition_on_previous_text=False)[0]
    words = lambda t: re.sub(r"[^a-z0-9 ]", "", t.lower()).split()
    a, b = words(said), words(" ".join(s.text for s in segments))
    match = difflib.SequenceMatcher(None, a, b, autojunk=False)
    print(f"spoken audio matches captions {match.ratio():.3f}; read each difference:")
    for t, i, j, k, l in match.get_opcodes():
        if t != "equal":
            print("  caption:", " ".join(a[i:j]) or "-", "| heard:", " ".join(b[k:l]) or "-")
    sys.exit(0 if match.ratio() > 0.93 else 1)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    script = demo.load("voice/script.json")
    command, rest = (args[0], args[1:]) if args else ("status", [])
    ids = rest[-1].split(",") if rest else [b for b, s in state(script).items() if s in ("missing", "changed")]
    if command == "listen":
        return listen(rest[0] if rest else demo.video(), "--download-model" in sys.argv)
    if command != "status" and (unknown := [b for b in ids if b not in script]):
        sys.exit(f"Not in voice/script.json: {', '.join(unknown)}")
    if command == "status":
        for label in ("missing", "changed", "stand-in", "ready"):
            found = [b for b, s in state(script).items() if s == label]
            print(f"{label:9} {len(found):3}  {','.join(found)}")
    elif command == "text":
        print("\n\n".join(script[b] for b in ids))
    elif command == "standin":
        standin(script, ids)
    elif command == "split" and len(rest) == 2:
        split(rest[0], script, ids, "--download-model" in sys.argv)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
