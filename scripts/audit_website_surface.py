"""Inventory declared routes/components, without claiming they were exercised."""
import argparse
import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERACTIVE_TAGS = ('button', 'form', 'input', 'select', 'textarea', 'summary', 'a', 'nav')


def inventory() -> dict:
    routes = []
    for path in sorted((ROOT / 'backend').glob('*.py')):
        tree = ast.parse(path.read_text(encoding='utf-8-sig'))
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for decorator in node.decorator_list:
                if not (isinstance(decorator, ast.Call)
                        and isinstance(decorator.func, ast.Attribute)
                        and decorator.func.attr in {'get', 'post', 'put', 'patch', 'delete'}):
                    continue
                route = decorator.args[0] if decorator.args else None
                if isinstance(route, ast.Constant) and isinstance(route.value, str):
                    routes.append({'file': path.relative_to(ROOT).as_posix(), 'line': node.lineno,
                                   'function': node.name, 'method': decorator.func.attr.upper(),
                                   'declared_path': route.value})
    components = []
    for path in sorted((ROOT / 'frontend-react/src').glob('*.jsx')):
        text = path.read_text(encoding='utf8')
        declarations = []
        for match in re.finditer(r'<(' + '|'.join(INTERACTIVE_TAGS) + r')\b', text):
            declarations.append({
                'tag': match.group(1),
                'line': text.count('\n', 0, match.start()) + 1,
            })
        components.append({'file': path.relative_to(ROOT).as_posix(),
                           'button_declarations': len(re.findall(r'<button\b', text)),
                           'form_declarations': len(re.findall(r'<form\b', text)),
                           'interactive_declarations': declarations})
    return {'scope': ('Static inventory only: router prefixes, dynamic buttons and permissions '
                      'require runtime checks. JSX tag locations are lexical declarations, '
                      'not unique business features or proof that each element was clicked.'),
            'interactive_tags': list(INTERACTIVE_TAGS),
            'routes': routes, 'components': components}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result = inventory()
    args.output.write_text(json.dumps(result, indent=2), encoding='utf8')
    print(json.dumps({'routes': len(result['routes']), 'components': len(result['components'])}))


if __name__ == '__main__':
    main()
