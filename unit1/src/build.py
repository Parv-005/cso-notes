#!/usr/bin/env python3
"""Builds the CSO Unit 1 notes (single self-contained HTML).

    cd unit1/src && python3 build.py ../index.html

Placeholders inside parts/*.html:
  {{fig:NAME|caption|source}}   figure from figures.py (NAME = F1 ... Fn)
"""
import re, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import figures
try:
    import memo
except ImportError:
    memo = None
sys.path.insert(0, os.path.dirname(os.path.dirname(BASE)))  # cso-notes/ for units.py
import units
import figrefs

UNIT = 1

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'out.html')


def fig(arg):
    name, cap, src = (arg.split('|') + ['', ''])[:3]
    svg = figures.FIGS[name.strip()]()
    s = f'<span class="src">Source: {src.strip()}</span>' if src.strip() else ''
    out = f'<figure class="fig">{svg}<figcaption>{cap.strip()}{s}</figcaption></figure>'
    m = memo.MEMO.get(name.strip()) if memo else None
    if m:
        rows = f'<div class="memo-row"><span class="memo-k">Shape</span><span>{m["shape"]}</span></div>'
        if m.get('draw'):
            li = ''.join(f'<li>{x}</li>' for x in m['draw'])
            rows += f'<div class="memo-row"><span class="memo-k">Draw in this order</span><ol>{li}</ol></div>'
        rows += f'<div class="memo-row"><span class="memo-k">Remember</span><span>{m["hook"]}</span></div>'
        out += ('<div class="memo"><div class="memo-h"><span>How to remember this diagram</span>'
                '<button type="button" class="memo-btn">Hide diagram (test yourself)</button></div>' + rows + '</div>')
    return out


def expand(text):
    text = figrefs.inline(text, UNIT)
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
<title>CSO Unit 1 Notes</title>
<meta name="description" content="CSO Unit 1 notes: basic computer organization and design. Register transfer language, bus and memory transfers, arithmetic, logic and shift microoperations, ALSU, instruction codes, common bus, instruction cycle, memory-reference and I/O instructions, interrupt, design of the basic computer and accumulator logic, assembly programming and the assembler, with every PYQ solved.">
<style>{css}</style>
</head>
<body>
<button class="menu-btn" id="menuBtn" aria-label="Open contents">☰ Contents</button>
<aside class="sidebar" id="sidebar">
  <div class="side-head">
    <a class="side-home" href="../">← All units</a>
    <div class="side-title">CSO · Unit 1</div>
    {units.switcher(UNIT)}
    <div class="side-tools">
      <button id="themeBtn" title="Toggle light / dark">◐ Theme</button>
      <button id="expandBtn" title="Show / hide all answers">▾ Answers</button>
      <button id="drillBtn" title="Hide every diagram that has a memory aid, to practise drawing them">◧ Drill</button>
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
