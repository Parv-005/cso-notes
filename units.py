"""Single list of CSO units, shared by every unit's build.py and by build_all.py.

When a new unit is written: set ready=True here, then run  python3 build_all.py
(rebuilds every unit page so all sidebars and next/prev links include it, and regenerates the home-page cards).
"""
import html

UNITS = [
    dict(n=1, title='Basic Computer Organization and Design', ready=False,
         desc='Register transfer and microoperations, arithmetic logic shift unit, instructions, design and programming of the basic computer.'),
    dict(n=2, title='Microprogrammed Control and CPU', ready=False,
         desc='Address sequencing, control unit design, general register and stack organization, addressing modes.'),
    dict(n=3, title='Computer Arithmetic', ready=True,
         desc="Signed-magnitude and 2's complement add/subtract, Booth multiplication, array multiplier, division, floating-point and BCD arithmetic."),
    dict(n=4, title='Input-Output Organization', ready=True,
         desc='I/O interface, asynchronous data transfer, modes of transfer, interrupts, priority interrupt, DMA.'),
    dict(n=5, title='Memory Organization', ready=True,
         desc='Memory hierarchy, RAM/ROM and address maps, auxiliary and associative memory, cache mapping, virtual memory and page replacement.'),
]

E = html.escape


def switcher(cur):
    """Row of unit buttons for the sidebar of unit `cur` (links are relative to unitN/index.html)."""
    out = ['<nav class="unit-nav" aria-label="Units">']
    for u in UNITS:
        n, t = u['n'], E(u['title'])
        if n == cur:
            out.append(f'<span class="u cur" aria-current="page" title="Unit {n}: {t}">{n}</span>')
        elif u['ready']:
            out.append(f'<a class="u" href="../unit{n}/" title="Unit {n}: {t}">{n}</a>')
        else:
            out.append(f'<span class="u off" title="Unit {n}: {t} (not written yet)">{n}</span>')
    out.append('</nav>')
    return ''.join(out)


def pager(cur):
    """Previous / next unit links (only units that are written) for the bottom of unit `cur`."""
    ready = [u for u in UNITS if u['ready']]
    i = next(k for k, u in enumerate(ready) if u['n'] == cur)
    prev = ready[i - 1] if i > 0 else None
    nxt = ready[i + 1] if i + 1 < len(ready) else None

    def link(u, cls, arrow):
        if not u:
            return f'<span class="pg {cls} empty"></span>'
        lab = '← Previous unit' if cls == 'prev' else 'Next unit →'
        return (f'<a class="pg {cls}" href="../unit{u["n"]}/"><span class="pg-l">{lab}</span>'
                f'<span class="pg-t">Unit {u["n"]} · {E(u["title"])}</span></a>')
    return ('<nav class="unit-pager" aria-label="Other units">' + link(prev, 'prev', '←') +
            '<a class="pg home" href="../"><span class="pg-l">All units</span><span class="pg-t">Home</span></a>' +
            link(nxt, 'next', '→') + '</nav>')


def home_cards():
    out = []
    for u in UNITS:
        n, t, d = u['n'], E(u['title']), E(u['desc'])
        if u['ready']:
            out.append(f'  <a class="card" href="unit{n}/"><div class="num">Unit {n}</div><h2>{t}</h2>\n'
                       f'    <p>{d}</p><span class="tag">Open notes →</span></a>')
        else:
            out.append(f'  <div class="card soon"><div class="num">Unit {n}</div><h2>{t}</h2>\n'
                       f'    <p>{d}</p><span class="tag">Not written yet</span></div>')
    return '\n'.join(out)
