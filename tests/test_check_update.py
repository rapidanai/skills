import contextlib
import importlib.util
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'code-quality-analysis/scripts/check_update.py'


def load_checker():
    spec = importlib.util.spec_from_file_location('check_update', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def skill_text(version):
    return f'---\nname: code-quality-analysis\nmetadata:\n  version: "{version}"\n---\n'


class CheckUpdateTests(unittest.TestCase):
    def run_check(self, installed, published):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / 'SKILL.md'
            skill.write_text(skill_text(installed), encoding='utf-8')
            calls = []

            def fetch(url, timeout):
                calls.append((url, timeout))
                return io.BytesIO(skill_text(published).encode())

            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = load_checker().main(skill_path=skill, fetch=fetch)
            self.assertEqual(skill.read_text(encoding='utf-8'), skill_text(installed))
            self.assertEqual(calls, [(load_checker().PUBLISHED_URL, 5)])
            return result, output.getvalue()

    def test_reports_newer_published_version_without_installing(self):
        result, output = self.run_check('1.6.0', '1.7.0')
        self.assertEqual(result, 0)
        self.assertIn('Update available: 1.6.0 → 1.7.0', output)
        self.assertIn('https://github.com/rapidanai/skills', output)

    def test_reports_current_version(self):
        result, output = self.run_check('1.6.0', '1.6.0')
        self.assertEqual(result, 0)
        self.assertIn('Up to date: 1.6.0', output)

    def test_does_not_treat_unpublished_dev_version_as_old(self):
        result, output = self.run_check('1.7.0', '1.6.0')
        self.assertEqual(result, 0)
        self.assertIn('Installed 1.7.0 is newer than published 1.6.0', output)

    def test_network_failure_is_not_reported_as_current(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / 'SKILL.md'
            skill.write_text(skill_text('1.6.0'), encoding='utf-8')

            def fail(url, timeout):
                raise OSError('offline')

            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = load_checker().main(skill_path=skill, fetch=fail)
            self.assertEqual(result, 2)
            self.assertIn('Could not check for updates', output.getvalue())
            self.assertNotIn('Up to date', output.getvalue())

    def test_missing_version_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / 'SKILL.md'
            skill.write_text('---\nname: code-quality-analysis\n---\n', encoding='utf-8')
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = load_checker().main(skill_path=skill, fetch=lambda url, timeout: io.BytesIO(b''))
            self.assertEqual(result, 2)
            self.assertIn('Could not check for updates', output.getvalue())

    def test_cli_accepts_an_older_installed_skill_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / 'SKILL.md'
            skill.write_text('---\nname: code-quality-analysis\n---\n', encoding='utf-8')
            result = subprocess.run([sys.executable, str(SCRIPT), str(skill)],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('no stable metadata.version', result.stdout)


if __name__ == '__main__':
    unittest.main()
