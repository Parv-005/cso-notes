#!/usr/bin/env python3
"""Builds the CSO Unit 5 notes (single self-contained HTML).

    cd unit5/src && python3 build.py ../index.html

Placeholders inside parts/*.html:
  {{fig:NAME|caption|source}}   figure from figures.py (NAME = F1 ... Fn)
  {{pr:ALG|reference string|frames}}  page-replacement trace table (ALG = FIFO, LRU, OPT), computed here
  {{lrustack:reference string}}       LRU stack contents after each reference
"""
import re, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import figures
sys.path.insert(0, os.path.dirname(os.path.dirname(BASE)))  # cso-notes/ for units.py
import units
import figrefs

UNIT = 5

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'out.html')


def fig(arg):
    name, cap, src = (arg.split('|') + ['', ''])[:3]
    svg = figures.FIGS[name.strip()]()
    s = f'<span class="src">Source: {src.strip()}</span>' if src.strip() else ''
    return f'<figure class="fig">{svg}<figcaption>{cap.strip()}{s}</figcaption></figure>'


def pr_table(arg):
    alg, refs, nf = [x.strip() for x in arg.split('|')]
    refs, nf = refs.split(), int(nf)
    frames, cols, faults, loaded, last = [], [], 0, {}, {}
    for t, r in enumerate(refs):
        hit = r in frames
        if hit:
            last[r] = t
        else:
            faults += 1
            if len(frames) < nf:
                frames.append(r)
            else:
                if alg == 'FIFO':
                    v = min(frames, key=lambda p: loaded[p])
                elif alg == 'LRU':
                    v = min(frames, key=lambda p: last[p])
                else:  # OPT: page used farthest in the future (or never)
                    def nxt(p):
                        try:
                            return refs.index(p, t + 1)
                        except ValueError:
                            return 10 ** 9
                    v = max(frames, key=nxt)
                frames[frames.index(v)] = r
            loaded[r] = t
            last[r] = t
        cols.append((r, list(frames), hit))
    head = '<tr><th class="l">Reference</th>' + ''.join(f'<th>{r}</th>' for r, _, _ in cols) + '</tr>'
    body = ''
    for i in range(nf):
        body += f'<tr><td class="l">Frame {i + 1}</td>'
        for r, fr, hit in cols:
            v = fr[i] if i < len(fr) else ''
            cls = ' class="new"' if (not hit and v == r) else (' class="dim"' if hit else '')
            body += f'<td{cls}>{v}</td>'
        body += '</tr>'
    body += '<tr><td class="l">Fault?</td>' + ''.join(
        '<td class="hit">–</td>' if hit else '<td class="flt">F</td>' for _, _, hit in cols) + '</tr>'
    return (f'<div class="tbl-wrap"><table class="tbl reg small pr">{head}{body}</table></div>'
            f'<p class="answer-line">{alg}: {faults} page faults for {len(refs)} references ({nf} frames), '
            f'{len(refs) - faults} hits.</p>')


def lru_stack(arg):
    refs = arg.split()
    st, cols = [], []
    for r in refs:
        if r in st:
            st.remove(r)
        st.insert(0, r)
        cols.append(list(st))
    n = max(len(c) for c in cols)
    head = '<tr><th class="l">Reference</th>' + ''.join(f'<th>{r}</th>' for r in refs) + '</tr>'
    body = ''
    for i in range(n):
        lab = 'top' if i == 0 else ('bottom' if i == n - 1 else '')
        body += f'<tr><td class="l">{lab}</td>' + ''.join(f'<td>{c[i] if i < len(c) else ""}</td>' for c in cols) + '</tr>'
    return f'<div class="tbl-wrap"><table class="tbl reg small pr">{head}{body}</table></div>'


def expand(text):
    text = figrefs.inline(text, UNIT)
    text = re.sub(r'\{\{pr:([^}]+)\}\}', lambda m: pr_table(m.group(1)), text)
    text = re.sub(r'\{\{lrustack:([^}]+)\}\}', lambda m: lru_stack(m.group(1)), text)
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
<title>CSO Unit 5 Notes</title>
<meta name="description" content="CSO Unit 5 notes: memory organization. Memory hierarchy, RAM and ROM chips and memory address map, auxiliary memory, associative memory, cache memory and mapping, virtual memory, page tables, page faults and page replacement, with every PYQ solved.">
<style>{css}</style>
</head>
<body>
<button class="menu-btn" id="menuBtn" aria-label="Open contents">☰ Contents</button>
<aside class="sidebar" id="sidebar">
  <div class="side-head">
    <a class="side-home" href="../">← All units</a>
    <div class="side-title">CSO · Unit 5</div>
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
