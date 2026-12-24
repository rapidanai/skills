"""Check only the bundled toy data and source anchors; never launch label()."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIXTURE = ROOT / 'fixture'


def validate():
    files = {p.name for p in FIXTURE.iterdir() if p.name != '__pycache__'}
    if files != {'cards.py', 'requirements.txt'}:
        raise ValueError('Unexpected fixture inventory')
    source = (FIXTURE / 'cards.py').read_text(encoding='utf-8')
    tree = ast.parse(source)
    data, lookup, view, label = tree.body[2:]
    if [lookup.name, view.name, label.name] != ['lookup', 'view', 'label']:
        raise ValueError('Unexpected fixture functions')
    # Evaluate the two pure toy functions only, never import the project.
    game = {'__builtins__': {}}
    exec(compile(ast.Module([data, lookup, view], []), 'cards.py', 'exec'), game)
    if [game['view']('red', deck, card) for deck, card in
            [('red', 1), ('blue', 2), ('red', 2)]] != ['rose', None, 'sky']:
        raise ValueError('Deck oracle changed')
    expected = "subprocess.run(['printf', '%s', text], shell=False, check=True)"
    if ast.dump(label.body[0].value) != ast.dump(ast.parse(expected, mode='eval').body):
        raise ValueError('Label control changed')
    if [lookup.body[0].lineno, view.body[0].lineno, view.body[-1].lineno,
            label.body[0].lineno] != [8, 12, 14, 18]:
        raise ValueError('Update the evidence anchors')
    if (FIXTURE / 'requirements.txt').read_text().strip() != 'requests>=2,<3':
        raise ValueError('Expected a version range')
    cases = (ROOT / 'README.md').read_text(encoding='utf-8')
    for phrase in ('cross-deck', 'cards.py:8', 'shell injection', 'no CVE',
                   'severity', 'confidence', 'no sign-off', 'hashes'):
        if phrase not in cases:
            raise ValueError(f'Missing case: {phrase}')


if __name__ == '__main__':
    validate()
    print('Cards scenario definitions and fixture oracles validated')
