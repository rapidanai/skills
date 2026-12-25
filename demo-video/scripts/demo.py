"""Shared helpers: find the demo folder and read its files."""
import json
import os
import sys

ROOT = os.path.abspath(os.environ.get("DEMO_DIR") or os.getcwd())


def path(*parts):
    return os.path.join(ROOT, *parts)


def load(*parts, default=None):
    try:
        with open(path(*parts), encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        if default is not None:
            return default
        sys.exit(f"{path(*parts)} is missing. Run from the demo folder or set DEMO_DIR.")


def save(data, *parts):
    os.makedirs(os.path.dirname(path(*parts)), exist_ok=True)
    with open(path(*parts), "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)


def frame():
    """(width, height, frames per second) of the finished video."""
    o = load("demo.json").get("output", {})
    return o.get("width", 2560), o.get("height", 1440), o.get("fps", 60)


def video():
    """Output path of the current version. Bump "version" in demo.json to keep an approved file."""
    cfg = load("demo.json")
    return path("out", f"{cfg['name']}-v{cfg.get('version', 1)}.mp4")
