"""Put the actual figure inside solved answers wherever the answer says “Fig. X.Y”.

Called by every unit's build.py before its own {{fig:...}} expansion:

    text = figrefs.inline(text, UNIT)

For each <div class="ans"> block, every figure number mentioned in the text (“Fig. 6.4”, “Figs. 6.1 and 6.3”, “Unit 1, Fig. 8.2”)
is looked up in the figure captions of that unit's parts/*.html and the figure is inserted near the mention:
inside the same list item (before </li>), otherwise right after the top-level paragraph / list / table / box that contains it.
Each figure is inserted at most once per answer, and not at all if the answer already contains it.

Before that, {{inc:KIND:SECTION[:N]}} placeholders (used inside answers so that they are complete on their own) are replaced by a copy of
the N-th (default 1st) element of that kind inside the section with id SECTION of the same unit:
KIND = tbl (<div class="tbl-wrap">), box (<div class="box ...">), pre, ol, ul, p.
"""
import html as _html
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
_maps, _mods = {}, {}

VOID = {'br', 'hr', 'img', 'input', 'meta', 'wbr', 'link', 'col', 'source'}
MENTION = re.compile(r'Figs?\.\s*(\d+\.\d+(?:\s*(?:,|and|&amp;|&|or)\s*\d+\.\d+)*)')
UNIT_BEFORE = re.compile(r'Unit\s*(\d)\W{0,4}$')


def _src(unit):
    return os.path.join(ROOT, f'unit{unit}', 'src')


def figmap(unit):
    """'6.4' -> ('F18', caption, source) from the {{fig:...}} placeholders of the unit."""
    if unit not in _maps:
        m = {}
        pdir = os.path.join(_src(unit), 'parts')
        if os.path.isdir(pdir):
            for fn in sorted(os.listdir(pdir)):
                if not fn.endswith('.html'):
                    continue
                txt = open(os.path.join(pdir, fn), encoding='utf-8').read()
                for arg in re.findall(r'\{\{fig:([^}]+)\}\}', txt):
                    name, cap, src = (arg.split('|') + ['', ''])[:3]
                    num = re.match(r'\s*Fig\.\s*(\d+\.\d+)', cap)
                    if num and num.group(1) not in m:
                        m[num.group(1)] = (name.strip(), cap.strip(), src.strip())
        _maps[unit] = m
    return _maps[unit]


def _figmod(unit):
    if unit not in _mods:
        path = os.path.join(_src(unit), 'figures.py')
        if _src(unit) not in sys.path:
            sys.path.append(_src(unit))  # for its svglib import (all copies are identical)
        spec = importlib.util.spec_from_file_location(f'figures_unit{unit}', path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _mods[unit] = mod
    return _mods[unit]


def render(unit, num, home):
    name, cap, src = figmap(unit)[num]
    svg = _figmod(unit).FIGS[name]()
    if unit != home:
        cap = f'Unit {unit}, ' + cap
    s = f'<span class="src">Source: {src}</span>' if src else ''
    return f'<figure class="fig fig-rep">{svg}<figcaption>{cap}{s}</figcaption></figure>'


def _answer(body, home, missing):
    # mask placeholders, remembering which figures are already drawn in this answer
    present, ph = set(), []

    def mask(m):
        ph.append(m.group(0))
        mm = re.match(r'\{\{fig:\s*(F\d+)', m.group(0))
        if mm:
            for num, (nm, _, _) in figmap(home).items():
                if nm == mm.group(1):
                    present.add((home, num))
        return f'\x01{len(ph) - 1}\x01'
    body = re.sub(r'\{\{[^}]*\}\}', mask, body)

    toks = re.split(r'(<[^>]*>)', body)
    out, stack = [], []          # stack of [tag, pending figure keys]
    root_pending, recent = [], ''
    done = set(present)

    def flush(keys):
        return ''.join(render(u, n, home) for (u, n) in keys)

    for tok in toks:
        if tok.startswith('<'):
            m = re.match(r'<\s*(/?)\s*([a-zA-Z0-9]+)', tok)
            if not m or tok.startswith('<!'):
                out.append(tok)
                continue
            closing, tag = m.group(1) == '/', m.group(2).lower()
            if tag in VOID or tok.endswith('/>'):
                out.append(tok)
                continue
            if not closing:
                stack.append([tag, []])
                out.append(tok)
                continue
            # closing tag: pop to the matching element
            while stack and stack[-1][0] != tag:
                stack.pop()
            if stack:
                t, pend = stack.pop()
                if t == 'li' and pend:
                    out.append(flush(pend))
                out.append(tok)
                if not stack and root_pending:
                    out.append(flush(root_pending))
                    root_pending = []
            else:
                out.append(tok)
            continue
        # text token
        out.append(tok)
        plain = _html.unescape(re.sub(r'\x01\d+\x01', ' ', tok))
        for mm in MENTION.finditer(tok):
            before = recent + _html.unescape(tok[:mm.start()])
            ub = UNIT_BEFORE.search(before[-20:])
            unit = int(ub.group(1)) if ub else home
            for num in re.findall(r'\d+\.\d+', mm.group(1)):
                key = (unit, num)
                if key in done:
                    continue
                if num not in figmap(unit):
                    missing.append(f'unit{home}: Fig. {num}' + (f' (unit {unit})' if unit != home else ''))
                    continue
                done.add(key)
                li = next((s for s in reversed(stack) if s[0] == 'li'), None)
                if li is not None:
                    li[1].append(key)
                elif stack:
                    root_pending.append(key)
                else:
                    out.append(render(*key, home))
        recent = (recent + plain)[-40:]
    if root_pending:
        out.append(flush(root_pending))
    res = ''.join(out)
    return re.sub(r'\x01(\d+)\x01', lambda m: ph[int(m.group(1))], res)


_START = {'tbl': r'<div class="tbl-wrap"', 'box': r'<div class="box[ "]', 'pre': r'<pre[ >]',
          'ol': r'<ol[ >]', 'ul': r'<ul[ >]', 'p': r'<p[ >]'}


def _element(text, start):
    """The balanced element that starts at text[start] (its tag name is read from there)."""
    tag = re.match(r'<([a-z0-9]+)', text[start:]).group(1)
    depth, pos = 0, start
    for m in re.compile(rf'<(/?){tag}[\s>]').finditer(text, start):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return text[start:text.index('>', m.start()) + 1]
    raise ValueError('unbalanced <%s> at %d' % (tag, start))


def includes(text):
    def one(m):
        kind, sec, n = m.group(1), m.group(2), int(m.group(3) or 1)
        h = re.search(rf'<h([23]) id="{re.escape(sec)}"', text)
        if not h:
            raise SystemExit(f'figrefs: no section {sec} for {m.group(0)}')
        end = re.compile(r'<h[23] id=' if h.group(1) == '3' else r'<h2 id=').search(text, h.end())
        body_end = end.start() if end else len(text)
        starts = [s.start() for s in re.finditer(_START[kind], text[:body_end])
                  if s.start() > h.end()]
        if len(starts) < n:
            raise SystemExit(f'figrefs: {m.group(0)}: section {sec} has only {len(starts)} {kind}')
        return _element(text, starts[n - 1])
    return re.sub(r'\{\{inc:(tbl|box|pre|ol|ul|p):([\w-]+)(?::(\d+))?\}\}', one, text)


def inline(text, home):
    text = includes(text)
    missing = []
    text = re.sub(r'(<div class="ans">)(.*?)(</div></details>)',
                  lambda m: m.group(1) + _answer(m.group(2), home, missing) + m.group(3), text, flags=re.S)
    if missing:
        print('figrefs: no figure for', sorted(set(missing)))
    return text
