#!/usr/bin/env python3
"""Keeps analysis/INDEX.md true.

Two checks, both on names only (no file is opened except INDEX.md):
  1. Every entry at the top level of analysis/ (file or folder) is named in INDEX.md.
  2. Every path in INDEX.md that starts with analysis/ exists.

Run from anywhere:   python3 -I analysis/check_index.py
Exit code 0 when both checks pass, 1 otherwise. Standard library only.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
INDEX = os.path.join(HERE, 'INDEX.md')


def main():
    text = open(INDEX, encoding='utf-8').read()
    problems = []

    # 1. coverage of the top level
    top = sorted(n for n in os.listdir(HERE) if not n.startswith('.') and n != '__pycache__')
    for name in top:
        if name == 'INDEX.md':
            continue
        pat = re.compile(r'(?<![A-Za-z0-9_.\-])' + re.escape(name) + r'(?![A-Za-z0-9_\-])')
        if not pat.search(text):
            problems.append('not named in INDEX.md: analysis/%s' % name)

    # 2. every analysis/ path named in the index exists
    seen = set()
    for m in re.finditer(r'analysis/[A-Za-z0-9_.\-/]+', text):
        p = m.group(0).rstrip('.,;:)')
        if p in seen:
            continue
        seen.add(p)
        if not os.path.exists(os.path.join(REPO, p)):
            problems.append('named in INDEX.md but not on disk: %s' % p)

    print('top-level entries of analysis/: %d; analysis/ paths named in INDEX.md: %d' % (len(top), len(seen)))
    if problems:
        print('%d problem(s):' % len(problems))
        for p in problems:
            print('  ' + p)
        return 1
    print('both checks pass')
    return 0


if __name__ == '__main__':
    sys.exit(main())
