"""new_demo.py <folder> --name slug --title "Product" --base http://127.0.0.1:PORT [--repo path]
Create a demo folder with a small working example to replace."""
import argparse
import json
import os
import re
import sys

SCENES = """// Each take: {url, state?, cursor?, run(r)}. A title or closing card: {card: true, run(r)}.
// A long run captured as stills: {url, paid, start(r), poll(r) -> {label, done}}. See references/scenes.md in the skill.
module.exports = {
  open: { card: true, run: async r => { await r.show('title'); await r.beat('1a', async () => {}, { gap: .6 }); } },
  tour: { url: '/', run: async r => { await r.beat('2a', async () => { await r.wait(.6); await r.point('h1'); }); } },
  close: { card: true, run: async r => {
    await r.show('next'); await r.beat('3a', async () => { await r.wait(.8); await r.show('next', 0); }); await r.wait(.6);
    await r.show('end'); await r.beat('3b', async () => {}, { gap: 1.5 }); } },
};
"""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder")
    p.add_argument("--name", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--base", required=True)
    p.add_argument("--repo", default="", help="the product's checkout, so takes record its revision")
    a = p.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.name):
        sys.exit("--name may use lowercase letters, digits and hyphens")
    if os.path.exists(os.path.join(a.folder, "demo.json")):
        sys.exit(f"{a.folder} already holds a demo")
    config = {
        "name": a.name, "version": 1, "title": a.title, "byline": "", "finePrint": "Example data. Narrated by an AI voice.",
        "base": a.base, "repo": a.repo, "reset": "", "seconds": [60, 480],
        "voice": {"service": "", "voiceId": "", "model": ""},
        "brand": {"ink": "#1d2b33", "muted": "#4f626c", "accent": "#c0392b", "focus": "#1370c1", "from": "#dfe9f0", "to": "#f7fafc", "font": "system-ui, sans-serif", "fontCss": "", "markSvg": ""},
        "chapters": [{"title": "Welcome"}, {"title": "A quick tour", "label": "Tour"}, {"title": "What's next"}],
        "notes": {"short": "Time shortened"},
        "planned": [{"title": "Planned feature", "text": "One sentence on what it will do."}],
    }
    files = {
        "demo.json": json.dumps(config, indent=1, ensure_ascii=False) + "\n",
        "scenes.js": SCENES,
        "edl.json": json.dumps([{"take": "open", "chapter": 1}, {"take": "tour", "chapter": 2}, {"take": "close", "chapter": 3}], indent=1) + "\n",
        "voice/script.json": json.dumps({"1a": f"This is {a.title}.", "2a": "Here is the first screen.", "3a": "And here is what comes next.", "3b": "Thanks for watching."}, indent=1) + "\n",
        ".gitignore": "node_modules/\ntakes/\nout/\nstates/\nvoice/beats/\n*.mp3\n.env\n",
    }
    for name, text in files.items():
        target = os.path.join(a.folder, name)
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        with open(target, "x", encoding="utf-8") as fh:
            fh.write(text)
    print(f"Created {a.folder}: {', '.join(files)}")


if __name__ == "__main__":
    main()
