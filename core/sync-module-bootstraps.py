#!/usr/bin/env python3
"""Synchronize standalone Bash module loaders from their maintained source."""
from __future__ import annotations

import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DECLARATION = re.compile(r'^rtd::bootstrap_library\(\) \{', re.M)


def function_span(source: str) -> tuple[int, int] | None:
    match = DECLARATION.search(source)
    if match is None:
        return None
    # Function-level braces are column zero; all nested bodies use indentation.
    return match.start(), source.index('\n}\n', match.end()) + 3


def synchronize(root: Path, check: bool = False) -> list[Path]:
    template = (root / 'core/rtd-bootstrap-library.sh').read_text()
    span = function_span(template)
    if span is None:
        raise ValueError('Missing canonical bootstrap function')
    function = template[slice(*span)]
    changed = []
    for path in sorted((root / 'modules').rglob('*')):
        if not path.is_file():
            continue
        try:
            source = path.read_text()
        except (OSError, UnicodeError):
            continue
        first = source.splitlines()[0] if source else ''
        if not first.startswith('#!') or 'bash' not in first:
            continue
        span = function_span(source)
        if span is None or source[slice(*span)] == function:
            continue
        changed.append(path)
        if not check:
            path.write_text(source[:span[0]] + function + source[span[1]:])
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Report drift without modifying modules')
    args = parser.parse_args()
    changed = synchronize(ROOT, args.check)
    for path in changed:
        print(path.relative_to(ROOT))
    print(f'{len(changed)} bootstrap(s) {"out of sync" if args.check else "updated"}.')
    return 1 if args.check and changed else 0


if __name__ == '__main__':
    raise SystemExit(main())
