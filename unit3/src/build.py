#!/usr/bin/env python3
"""Builds the CSO Unit 3 notes (single self-contained HTML).

    cd unit3/src && python3 build.py ../index.html

Placeholders inside parts/*.html:
  {{fig:NAME|caption|source}}   figure from figures.py (NAME = F1 ... F17)
  {{bcdtable}}                  BCD adder derivation table (generated)
"""
import re, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import figures
sys.path.insert(0, os.path.dirname(os.path.dirname(BASE)))  # cso-notes/ for units.py
import units
import figrefs

UNIT = 3

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'out.html')


def fig(arg):
    name, cap, src = (arg.split('|') + ['', ''])[:3]
    svg = figures.FIGS[name.strip()]()
    s = f'<span class="src">Source: {src.strip()}</span>' if src.strip() else ''
    return f'<figure class="fig">{svg}<figcaption>{cap.strip()}{s}</figcaption></figure>'


def bcdtable():
    def bits(v, n):
        return list(format(v, f'0{n}b'))
    head = ('<tr><th>K</th><th>Z8</th><th>Z4</th><th>Z2</th><th>Z1</th><th>C</th><th>S8</th><th>S4</th><th>S2</th><th>S1</th>'
            '<th class="l">Decimal</th></tr>')
    rows = []
    for v in range(20):
        c = 1 if v >= 10 else 0
        cells = bits(v, 5) + [str(c)] + bits(v - 10 if c else v, 4)
        cls = ' class="corr"' if c else ''
        rows.append(f'<tr{cls}>' + ''.join(f'<td>{x}</td>' for x in cells) + f'<td class="l">{v}</td></tr>')
    return ('<div class="tbl-wrap"><table class="tbl reg small"><tr><th colspan="5">Binary sum (4-bit adder)</th>'
            '<th colspan="5">Correct BCD sum</th><th></th></tr>' + head + ''.join(rows) + '</table></div>')


def expand(text):
    text = figrefs.inline(text, UNIT)
    text = text.replace('{{bcdtable}}', bcdtable())
    return re.sub(r'\{\{fig:([^}]+)\}\}', lambda m: fig(m.group(1)), text)


def toc(body):
    items = re.findall(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>', body, re.S)
    out = ['<ul class="toc">']
    open_sub = False
    for lvl, hid, txt in items:
        txt = re.sub(r'<span class="beyond-tag">.*?</span>', '', txt)
        txt = re.sub(r'<[^>]+>', '', txt.replace('</span>', ' </span>')).strip()
        if lvl == '2':
            if open_sub:
                out.append('</ul></li>')
                open_sub = False
            elif len(out) > 1:
                out.append('</li>')
            out.append(f'<li><a href="#{hid}" class="t2">{txt}</a>')
        else:
            if not open_sub:
                out.append('<ul>')
                open_sub = True
            out.append(f'<li><a href="#{hid}" class="t3">{txt}</a></li>')
    out.append('</ul></li>' if open_sub else '</li>')
    out.append('</ul>')
    return ''.join(out)


def main():
    parts_dir = os.path.join(BASE, 'parts')
    body = ''
    for fn in sorted(os.listdir(parts_dir)):
        if fn.endswith('.html') and os.environ.get('PARTS', '') in fn:
            body += open(os.path.join(parts_dir, fn), encoding='utf-8').read() + '\n'
    body = expand(body)
    css = open(os.path.join(BASE, 'style.css'), encoding='utf-8').read()
    js = open(os.path.join(BASE, 'app.js'), encoding='utf-8').read()
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CSO Unit 3 Notes</title>
<meta name="description" content="CSO Unit 3 notes: computer arithmetic. Signed-magnitude and 2's complement addition and subtraction, shift-add and Booth multiplication, array multiplier, restoring and non-restoring division, floating-point and decimal (BCD) arithmetic, with every PYQ solved.">
<style>{css}</style>
</head>
<body>
<button class="menu-btn" id="menuBtn" aria-label="Open contents">☰ Contents</button>
<aside class="sidebar" id="sidebar">
  <div class="side-head">
    <a class="side-home" href="../">← All units</a>
    <div class="side-title">CSO · Unit 3</div>
    {units.switcher(UNIT)}
    <div class="side-tools">
      <button id="themeBtn" title="Toggle light / dark">◐ Theme</button>
      <button id="expandBtn" title="Show / hide all answers">▾ Answers</button>
    </div>
  </div>
  <nav>{toc(body)}</nav>
</aside>
<main class="content" id="content">
{body}
{units.pager(UNIT)}
</main>
<script>{js}</script>
</body>
</html>'''
    open(OUT, 'w', encoding='utf-8').write(page)
    left = re.findall(r'\{\{[^}]+\}\}', page)
    print('written', OUT, len(page) // 1024, 'KB', 'unresolved:', left[:5])


if __name__ == '__main__':
    main()
