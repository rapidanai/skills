"""Report whether the installed skill is behind the published main branch."""
import argparse
import re
from pathlib import Path
from urllib.request import urlopen


PUBLISHED_URL = ('https://raw.githubusercontent.com/rapidanai/skills/main/'
                 'code-quality-analysis/SKILL.md')
INSTALL_URL = 'https://github.com/rapidanai/skills/blob/main/INSTALL.md'


def version(text):
    parts = text.split('---', 2)
    if len(parts) < 3 or parts[0].strip():
        raise ValueError('SKILL.md has no frontmatter')
    match = re.search(r'(?m)^  version: ["\']?(\d+\.\d+\.\d+)["\']?\s*$', parts[1])
    if not match:
        raise ValueError('SKILL.md has no stable metadata.version')
    return match.group(1)


def main(skill_path=None, fetch=None):
    skill_path = skill_path or Path(__file__).resolve().parents[1] / 'SKILL.md'
    fetch = fetch or urlopen
    try:
        installed = version(skill_path.read_text(encoding='utf-8'))
        with fetch(PUBLISHED_URL, timeout=5) as response:
            published = version(response.read(65536).decode('utf-8'))
    except (OSError, UnicodeError, ValueError) as error:
        print(f'Could not check for updates: {error}')
        return 2

    installed_parts = tuple(map(int, installed.split('.')))
    published_parts = tuple(map(int, published.split('.')))
    if installed_parts < published_parts:
        print(f'Update available: {installed} → {published}')
        print(f'Installation instructions: {INSTALL_URL}')
    elif installed_parts > published_parts:
        print(f'Installed {installed} is newer than published {published}')
    else:
        print(f'Up to date: {installed}')
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('skill_path', nargs='?', type=Path,
                        help='Installed SKILL.md; defaults to the copy beside this script')
    raise SystemExit(main(skill_path=parser.parse_args().skill_path))
