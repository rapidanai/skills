"""compose.py [--draft] [--from N --to N] [--force]
Build out/<name>-v<version>.mp4 from edl.json, with captions, chapter list and embedded chapters.
Segment: {"take": name | "stills": name, "dur": s, "chapter": n, "note": key, "in": s, "out": s, "fade": s (.3), "beats": [[id, offset]],
          "notes": [[key, beat id, seconds after it starts, seconds shown]]}
"""
import glob
import json
import multiprocessing
import os
import subprocess
import sys
import wave

import cv2
import numpy as np

import demo

SR, VW, VH, MOVE = 48000, 1280, 720, 1.0
W, H, FPS = demo.frame()
ease = lambda k: 0 if k <= 0 else 1 if k >= 1 else k * k * k * (k * (6 * k - 15) + 10)   # no jolt at either end


def voice(beat):
    with wave.open(demo.path("voice/beats", beat + ".wav")) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1, beat
        return np.frombuffer(w.readframes(w.getnframes()), np.int16)


def overlay(name):
    img = cv2.imread(demo.path("cards", name + ".png"), cv2.IMREAD_UNCHANGED)
    if img is None:
        sys.exit(f"cards/{name}.png is missing; run cards.js")
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA if img.shape[1] > W else cv2.INTER_CUBIC) if img.shape[:2] != (H, W) else img
    ys, xs = np.where(img[..., 3] > 0)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    part = img[y0:y1, x0:x1].astype(np.float32)
    return y0, y1, x0, x1, part[..., :3], part[..., 3:] / 255


def blend(frame, item, alpha):
    y0, y1, x0, x1, colour, mask = item
    k = mask * alpha
    frame[y0:y1, x0:x1] = (frame[y0:y1, x0:x1] * (1 - k) + colour * k).astype(np.uint8)


def window(zoom, cx, cy):
    """The part of the page in view, kept inside it: left, top, width."""
    w, h = VW / zoom, VH / zoom
    return min(max(cx - w / 2, 0), VW - w), min(max(cy - h / 2, 0), VH - h), w


def view(img, x, y, w):
    k = img.shape[1] / VW
    if w > VW - .5:
        return img if img.shape[1] == W else cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA if img.shape[1] > W else cv2.INTER_CUBIC)
    s = W / (w * k)
    return cv2.warpAffine(img, np.float32([[s, 0, -x * k * s], [0, s, -y * k * s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


class Take:
    def __init__(self, seg):
        self.dir = demo.path("takes", seg["take"])
        data = demo.load("takes", seg["take"], "take.json")
        self.frames, self.times = data["frames"], np.array([f["t"] - data["t0"] for f in data["frames"]])
        self.start, end = seg.get("in", 0), seg.get("out", data["end"])
        self.len, self.index, self.img, self.key = end - self.start, -1, None, None
        self.zooms = [e for e in data["events"] if e["type"] == "zoom"]
        self.beats = [(e["id"], e["t"] - self.start + .12) for e in data["events"] if e["type"] == "beat" and self.start - .01 <= e["t"] < end]

    def camera(self, t):
        cam = window(1, VW / 2, VH / 2)
        for e in self.zooms:
            if e["t"] > t:
                break
            k = ease((t - e["t"]) / MOVE)
            cam = tuple(p + (q - p) * k for p, q in zip(cam, window(e["z"], e["cx"], e["cy"])))
        return cam

    def at(self, t):
        t += self.start
        i = max(0, int(np.searchsorted(self.times, t, side="right")) - 1)
        if i != self.index:
            self.img, self.index = cv2.imread(os.path.join(self.dir, self.frames[i]["f"])), i
        key = (i, *self.camera(t))
        if key != self.key:
            self.out, self.key = view(self.img, *key[1:]), key
        return self.out


class Stills:
    def __init__(self, seg):
        self.files = sorted(glob.glob(demo.path("takes", seg["stills"], "*.jpg")))
        if not self.files:
            sys.exit(f"takes/{seg['stills']} has no stills")
        self.len, self.beats, self.index, self.img = seg["dur"], [tuple(b) for b in seg.get("beats", [])], -1, None

    def at(self, t):
        i = min(len(self.files) - 1, int(t / self.len * len(self.files)))
        if i != self.index:
            self.img, self.index = view(cv2.imread(self.files[i]), 0, 0, VW), i
        return self.img


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def wrap(text):
    if len(text) <= 42 or " " not in text:
        return text
    mid = min((i for i, c in enumerate(text) if c == " "), key=lambda i: abs(i - len(text) / 2))
    return text[:mid] + "\n" + text[mid + 1:]


def captions(beats):
    words, durations, cues = demo.load("voice/words.json"), demo.load("voice/durations.json"), []
    for start, beat in beats:
        items, prev = [list(w) for w in words[beat]], 0
        for k, w in enumerate(items):   # fill words the transcriber did not match
            w[1] = prev if w[1] is None else w[1]
            w[2] = next((x[1] for x in items[k + 1:] if x[1] is not None), durations[beat]) if w[2] is None else w[2]
            prev = w[2]
        line = []
        for k, w in enumerate(items):
            line.append(w)
            size, rest = len(" ".join(x[0] for x in line)), len(" ".join(x[0] for x in items[k + 1:]))
            if (size > 28 and w[0][-1] in ".?!") or (size > 48 and w[0][-1] in ",:;" and rest > 14) or (size >= 70 and rest > 14) or not rest:
                cues.append([start + line[0][1], start + line[-1][2] + .25, " ".join(x[0] for x in line)])
                line = []
    for a, b in zip(cues, cues[1:]):
        a[1] = min(max(a[1], a[0] + 1), b[0] - .04)
    return cues


def open_segment(g):
    return Stills(g) if "stills" in g else Take(g)


def render(job):
    """Encode one segment on its own; the parts are joined without encoding again."""
    g, before, count, path, quality = job
    s, t_of = open_segment(g), lambda i: i / FPS
    prev, fade = None, g.get("fade", .3)
    if before:
        p = open_segment(before)
        prev = p.at(max(0, p.len - 1 / FPS)).copy()
    chip = overlay(f"chip{g['chapter']}") if g.get("chapter", 0) > 1 else None
    notes = [(overlay(f"note-{g['note']}"), 0, s.len)] if g.get("note") else []
    starts = dict(s.beats)
    notes += [(overlay(f"note-{k}"), starts[b] + d, starts[b] + d + n) for k, b, d, n in g.get("notes", [])]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", *quality,
                           "-threads", "4", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                           "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-video_track_timescale", "90000", path], stdin=subprocess.PIPE)
    for i in range(count):
        t = t_of(i)
        frame = s.at(t)
        live = [(o, ease((t - a) / .3) * ease((b - t) / .3)) for o, a, b in notes if a < t < b]
        if chip and t < 3.4:
            live.append((chip, ease(t / .4) * ease((3.4 - t) / .4)))
        if live:
            frame = frame.copy()
            for o, alpha in live:
                blend(frame, o, alpha)
        if prev is not None and t < fade:
            frame = cv2.addWeighted(frame, ease(t / fade), prev, 1 - ease(t / fade), 0)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError(f"ffmpeg failed on {g}")
    return path


def main():
    argv = sys.argv
    draft = "--draft" in argv
    lo = int(argv[argv.index("--from") + 1]) if "--from" in argv else 0
    hi = int(argv[argv.index("--to") + 1]) if "--to" in argv else 10 ** 6
    cfg, out = demo.load("demo.json"), demo.video()
    if draft:
        out = demo.path("out", "draft.mp4")
    elif lo or hi < 10 ** 6:
        sys.exit("--from and --to are for drafts; add --draft")
    elif os.path.exists(out) and "--force" not in argv:
        sys.exit(f"{os.path.relpath(out, demo.ROOT)} exists. Raise \"version\" in demo.json, or pass --force to replace it.")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    segments = [(g, open_segment(g)) for g in demo.load("edl.json")[lo:hi + 1]]
    total = sum(s.len for _, s in segments)
    audio, t0, chapters, beats = np.zeros(int((total + 1) * SR), np.int32), 0, [], []
    for g, s in segments:
        if g.get("chapter"):
            chapters.append((t0, cfg["chapters"][g["chapter"] - 1]["title"]))
        for beat, offset in s.beats:
            if not os.path.exists(demo.path("voice/beats", beat + ".wav")):
                print("WARNING no narration for", beat)
                continue
            x, p = voice(beat), int((t0 + offset) * SR)
            audio[p:p + len(x)] += x[:max(0, len(audio) - p)]
            beats.append((t0 + offset, beat))
            if offset + len(x) / SR > s.len + .05:
                print(f"WARNING {beat} runs {offset + len(x) / SR - s.len:.1f}s past its segment")
        t0 += s.len
    base = out[:-4]
    tmp_wav, tmp_mp4, meta = base + ".tmp.wav", base + ".tmp.mp4", base + ".meta"
    with wave.open(tmp_wav, "w") as w:
        w.setparams((1, 2, SR, 0, "NONE", ""))
        w.writeframes(np.clip(audio, -32768, 32767).astype(np.int16).tobytes())
    cues = captions(beats)
    with open(base + ".srt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{wrap(t)}\n" for i, (a, b, t) in enumerate(cues, 1)))
    with open(base + "-chapters.txt", "w", encoding="utf-8") as fh:
        fh.writelines(f"{int(t // 60)}:{int(t % 60):02} {name}\n" for t, name in chapters)
    safe = lambda s: "".join("\\" + c if c in "=;#\\" else c for c in s)
    ends = [c[0] for c in chapters[1:]] + [total]
    with open(meta, "w", encoding="utf-8") as fh:
        fh.write(f";FFMETADATA1\ntitle={safe(cfg['title'])}\nartist={safe(cfg.get('byline', ''))}\n")
        fh.writelines(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(t * 1000)}\nEND={int(e * 1000)}\ntitle={safe(n)}\n" for (t, n), e in zip(chapters, ends))
    quality = ["-preset", "ultrafast", "-crf", "30"] if draft else ["-preset", "medium", "-crf", "16"]
    jobs, done, n = [], 0., 0
    for i, (g, s) in enumerate(segments):
        done += s.len
        jobs.append((g, segments[i - 1][0] if i else None, round(done * FPS) - n, f"{base}.part{i:03}.mp4", quality))
        n = round(done * FPS)
    parts, listing = [j[3] for j in jobs], base + ".parts"
    try:
        with multiprocessing.Pool(max(1, min(4, (os.cpu_count() or 2) // 4))) as pool:   # longest first, so no worker is left with it at the end
            pool.map(render, sorted(jobs, key=lambda j: -j[2]), chunksize=1)
        with open(listing, "w", encoding="utf-8") as fh:
            fh.writelines("file '" + p.replace("'", "'\\''") + "'\n" for p in parts)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listing, "-i", tmp_wav, "-i", meta, "-map", "0:v", "-map", "1:a",
                        "-map_metadata", "2", "-map_chapters", "2", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", tmp_mp4], check=True)
    finally:
        for f in (*parts, listing, tmp_wav, meta):
            if os.path.exists(f):
                os.remove(f)
    os.replace(tmp_mp4, out)
    with open(base + ".json", "w", encoding="utf-8") as fh:
        json.dump({"total": total, "chapters": chapters, "beats": beats}, fh)
    print(f"{os.path.relpath(out, demo.ROOT)}: {total:.1f}s, {n} frames, {len(cues)} captions, {len(chapters)} chapters")


if __name__ == "__main__":
    main()
