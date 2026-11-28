#!/usr/bin/env python3
"""Rebuild every written unit page and the home-page cards from units.py.

    python3 build_all.py
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import units

for u in units.UNITS:
    if u['ready']:
        src = os.path.join(ROOT, f'unit{u["n"]}', 'src')
        subprocess.run([sys.executable, 'build.py', '../index.html'], cwd=src, check=True)

home = os.path.join(ROOT, 'index.html')
s = open(home, encoding='utf-8').read()
s, k = re.subn(r'(<div class="grid">\n).*?(\n</div>\n<footer>)', lambda m: m.group(1) + units.home_cards() + m.group(2), s, flags=re.S)
assert k == 1, 'home grid not found'
open(home, 'w', encoding='utf-8').write(s)
print('home cards updated')
