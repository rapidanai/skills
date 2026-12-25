"""check.py [--draft] : check the finished file and draw one frame per narration line into out/check-*.png.
To compare the spoken audio with the captions, also run narrate.py listen."""
import json
import os
import re
import subprocess
import sys

import cv2
import numpy as np

import demo
import narrate

failed = []


def report(ok, text):
    print("ok  " if ok else "FAIL", text)
    if not ok:
        failed.append(text)


def main():
    cfg = demo.load("demo.json")
    out = demo.path("out/draft.mp4") if "--draft" in sys.argv else demo.video()
    if not os.path.exists(out):
        sys.exit(f"{out} is missing; run compose.py")
    base, script = out[:-4], demo.load("voice/script.json")
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-show_chapters", "-of", "json", out], capture_output=True, check=True).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    length, (lo, hi) = float(info["format"]["duration"]), cfg.get("seconds", [0, 10 ** 6])
    w, h, fps = demo.frame()
    report((v["codec_name"], v["width"], v["height"], v["r_frame_rate"]) == ("h264", w, h, f"{fps}/1"), f"{v['codec_name']} {v['width']}x{v['height']} at {v['r_frame_rate']}")
    soft = [g["take"] for g in demo.load("edl.json") if "take" in g and cv2.imread(demo.path("takes", g["take"], demo.load("takes", g["take"], "take.json")["frames"][0]["f"])).shape[1] < w]
    report(not soft, f"takes are captured at full size{'; too small: ' + ', '.join(soft) if soft else ''}")
    report(any(s["codec_type"] == "audio" for s in info["streams"]), "has an audio track")
    report(lo <= length <= hi, f"length {length:.1f}s, wanted {lo} to {hi}")
    report(len(info["chapters"]) == len(cfg["chapters"]), f"{len(info['chapters'])} of {len(cfg['chapters'])} chapters embedded")
    timing = json.load(open(base + ".json", encoding="utf-8"))
    beats = timing["beats"]
    used = [b for _, b in beats]
    report(sorted(used) == sorted(script), f"{len(used)} narration lines used; unused: {sorted(set(script) - set(used)) or 'none'}; repeated: {sorted({b for b in used if used.count(b) > 1}) or 'none'}")
    bad = {b: s for b, s in narrate.state(script).items() if s != "ready"}
    report(not bad, f"narration is final and matches the script{': ' + str(bad) if bad else ''}")
    cues = [c.split("\n") for c in open(base + ".srt", encoding="utf-8").read().strip().split("\n\n")]
    shown = " ".join(" ".join(c[2:]) for c in cues).split()
    report(shown == " ".join(script[b] for b in used).split(), f"{len(cues)} captions carry the script's words")
    sec = lambda s: sum(float(x) * m for x, m in zip(s.replace(",", ".").split(":"), (3600, 60, 1)))
    spans = [[sec(x) for x in c[1].split(" --> ")] for c in cues]
    report(all(a[1] <= b[0] for a, b in zip(spans, spans[1:])), "captions do not overlap")
    loud = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    level = json.loads(loud[loud.rindex("{"):loud.rindex("}") + 1])
    report(-19 <= float(level["input_i"]) <= -13 and float(level["input_tp"]) <= -.9, f"loudness {level['input_i']} LUFS, peak {level['input_tp']} dBTP")

    video, ends, frames = cv2.VideoCapture(out), [t for t, _ in beats[1:]] + [timing["total"]], []
    for (t, beat), end in zip(beats, ends):
        at = t + (end - t) * .72
        video.set(cv2.CAP_PROP_POS_MSEC, at * 1000)
        img = cv2.resize(video.read()[1], (640, 360), interpolation=cv2.INTER_AREA)
        cv2.putText(img, f"{beat} {int(at // 60)}:{int(at % 60):02}", (8, 350), 0, .7, (0, 0, 255), 2)
        frames.append(img)
    while len(frames) % 3:
        frames.append(frames[0] * 0)
    for old in os.listdir(demo.path("out")):
        if re.fullmatch(r"check-\d+\.png", old):
            os.remove(demo.path("out", old))
    rows = [np.hstack(frames[i:i + 3]) for i in range(0, len(frames), 3)]
    for i in range(0, len(rows), 5):
        cv2.imwrite(demo.path("out", f"check-{i // 5 + 1}.png"), np.vstack(rows[i:i + 5]))
    print(f"LOOK out/check-*.png: {len(beats)} frames in {(len(rows) + 4) // 5} sheet(s). Open every sheet; this script cannot judge them.")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
