"""Check scenario definitions, links and the scaffold. Records nothing and needs no third-party package."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

SKILL = Path(__file__).resolve().parents[1]


def validate():
    cases = json.loads((SKILL / 'evals/cases.json').read_text(encoding='utf-8'))['cases']
    if len({c['id'] for c in cases}) != len(cases) or not all(c['prompt'] and c['must'] and c['must_not'] for c in cases):
        raise ValueError('Every case needs a unique id, a prompt, must and must_not')
    docs = [SKILL / 'SKILL.md', *sorted((SKILL / 'references').glob('*.md'))]
    for doc in docs:
        text = doc.read_text(encoding='utf-8')
        for link in re.findall(r'\]\(([^)#:]+)\)', text):
            if not (doc.parent / link).is_file():
                raise ValueError(f'{doc.name}: broken link {link}')
        for script in re.findall(r'<skill>/(scripts/[\w.]+)', text):
            if not (SKILL / script).is_file():
                raise ValueError(f'{doc.name}: missing {script}')
    with tempfile.TemporaryDirectory(prefix='demo video ') as tmp:
        folder = Path(tmp) / 'demo'
        command = [sys.executable, str(SKILL / 'scripts/new_demo.py'), str(folder), '--name', 'sample', '--title', 'Sample', '--base', 'http://127.0.0.1:1']
        subprocess.run(command, check=True, capture_output=True)
        config, segments, script = (json.loads((folder / f).read_text(encoding='utf-8')) for f in ('demo.json', 'edl.json', 'voice/script.json'))
        scenes = (folder / 'scenes.js').read_text(encoding='utf-8')
        if set(re.findall(r"beat\('(\w+)'", scenes)) != set(script):
            raise ValueError('Scaffold scenes and narration disagree')
        if [s['chapter'] for s in segments] != list(range(1, len(config['chapters']) + 1)) or any(f"  {s['take']}:" not in scenes for s in segments):
            raise ValueError('Scaffold segments, scenes and chapters disagree')
        if subprocess.run(command, capture_output=True).returncode == 0:
            raise ValueError('Scaffold overwrote an existing demo')


if __name__ == '__main__':
    validate()
    print('Demo video scenario definitions and fixture oracles validated')
