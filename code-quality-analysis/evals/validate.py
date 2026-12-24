"""Validate eval definitions and fixture oracles; does not grade an AI response."""
import ast
import json
from pathlib import Path
import runpy


def main():
    root = Path(__file__).resolve().parent
    suite = json.loads((root / 'cases.json').read_text())
    assert suite['schema_version'] == 1
    fixture = (root / suite['fixture']).resolve()
    assert fixture.is_relative_to(root)
    seen = set()
    for case in suite['cases']:
        assert case['id'] not in seen
        seen.add(case['id'])
        assert case['prompt'].strip()
        assert case['must'] and all(isinstance(item, str) and item.strip() for item in case['must'])
    setup_by_case = {case['id']: case['setup'] for case in suite['cases'] if 'setup' in case}
    assert setup_by_case == {
        'discovery-cache-hit': 'warm-discovery',
        'discovery-cache-miss': 'dirty-discovery',
    }, 'discovery cases need distinct cache states'
    assert {'routine-review', 'focused-review', 'test-suite-lens'} <= seen
    orders = runpy.run_path(str(fixture / 'orders.py'))
    assert orders['preview_total'](100, True) == 90
    assert orders['checkout_total'](100, True) == 95
    assert orders['preview_total'](100, False) == orders['checkout_total'](100, False) == 100
    for name in ('README.md', 'ui.py', 'loader.py', 'plugins/receipt.py'):
        assert (fixture / name).is_file(), name
    tests_dir = fixture / 'tests'
    assert tests_dir.is_dir(), 'tests/'
    pricing_files = ('test_orders_preview.py', 'test_orders_checkout.py', 'test_compat.py')
    for name in (*pricing_files, 'test_ui.py'):
        assert (tests_dir / name).is_file(), name
    for name in pricing_files:
        tree = ast.parse((tests_dir / name).read_text())
        assert any(isinstance(node, ast.ImportFrom) and node.module == 'orders'
                   for node in tree.body), f'{name} no longer covers order pricing'
        assert sum(isinstance(node, ast.FunctionDef) and node.name.startswith('test_')
                   for node in tree.body) == 1, f'{name} no longer represents a one-test pricing split'
    compat = (tests_dir / 'test_compat.py').read_text()
    assert 'round(' in compat and '95' in compat, 'compat oracle drifted'
    print(f'PASS: {len(seen)} scenario definitions and fixture oracles validated.')
    print('This does not execute or score assistant behavior or evaluate code-quality measurement behavior.')


if __name__ == '__main__':
    main()
