#!/usr/bin/env python3
"""SVG figure builders for the Unit 5 notes (memory organization). Each fN() returns an <svg> string."""
import html
from svglib import markers, uid

E = html.escape
CLS = {'': 't tm', 'lbl': 'tx', 'sm': 'tx tsm', 'sec': 't tb ts tacc', 'w': 'tw', 'b': 't tm tb'}


class D:
    """Block-diagram / timing canvas. Colours come from CSS classes in style.css (light + dark)."""

    def __init__(s, w, h, aria):
        s.w, s.h, s.aria = w, h, aria
        s.mid = uid()
        s.o = []

    # ---- text ----
    def tx(s, x, y, t, anchor='middle', cls=''):
        s.o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{CLS.get(cls, cls)}">{E(t)}</text>')

    def lines(s, cx, cy, t, cls='', lh=15, anchor='middle'):
        ls = t.split('|')
        y0 = cy - (len(ls) - 1) * lh / 2 + 4
        for i, l in enumerate(ls):
            s.tx(cx, round(y0 + i * lh, 1), l, anchor=anchor, cls=cls)

    # ---- shapes ----
    def box(s, cx, cy, w, h, t='', cls='fx', tcls=''):
        s.o.append(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="4" class="{cls}"/>')
        if t:
            s.lines(cx, cy, t, cls=tcls)

    def rect(s, x, y, w, h, t='', cls='fx', tcls=''):
        s.box(x + w / 2, y + h / 2, w, h, t, cls, tcls)

    def term(s, cx, cy, w, h, t):
        s.o.append(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h / 2}" class="fx fx-term"/>')
        s.lines(cx, cy, t)

    def dia(s, cx, cy, w, h, t):
        p = f'{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}'
        s.o.append(f'<polygon points="{p}" class="fx fx-dec"/>')
        s.lines(cx, cy, t)

    def ln(s, *pts, arrow=True, both=False, cls='wire'):
        p = ' '.join(f'{x},{y}' for x, y in pts)
        m = f' marker-end="url(#{s.mid}-ink)"' if arrow else ''
        if both:
            m += f' marker-start="url(#{s.mid}-ink)"'
        s.o.append(f'<polyline class="{cls}" points="{p}"{m}/>')

    def dot(s, x, y):
        s.o.append(f'<circle class="jn" cx="{x}" cy="{y}" r="2.6"/>')

    def andh(s, x, cy, w=36, h=28):
        """AND gate pointing right; inputs on the left edge x, output at (x+w, cy)."""
        r = h / 2
        s.o.append(f'<path class="fx" d="M{x},{cy - r} H{x + w - r} A{r},{r} 0 0 1 {x + w - r},{cy + r} H{x} Z"/>')

    def andu(s, cx, bottom, w=36, h=36):
        """AND gate pointing up; inputs on the bottom edge, output at (cx, bottom-h)."""
        r = w / 2
        s.o.append(f'<path class="fx" d="M{cx - r},{bottom} V{bottom - h + r} A{r},{r} 0 0 1 {cx + r},{bottom - h + r} '
                   f'V{bottom} Z"/>')

    def inv_down(s, cx, top, h=24):
        s.o.append(f'<polygon class="fx" points="{cx - 10},{top} {cx + 10},{top} {cx},{top + h - 7}"/>')
        s.o.append(f'<circle class="fx" cx="{cx}" cy="{top + h - 3.5}" r="3.5"/>')

    def inv_up(s, cx, bottom, h=24):
        s.o.append(f'<polygon class="fx" points="{cx - 10},{bottom} {cx + 10},{bottom} {cx},{bottom - h + 7}"/>')
        s.o.append(f'<circle class="fx" cx="{cx}" cy="{bottom - h + 3.5}" r="3.5"/>')

    def ff(s, x, y, w, h, name, left=('S', 'R'), right=('Q', "Q'")):
        s.rect(x, y, w, h)
        s.tx(x + w / 2, y + h / 2 + 4, name, cls='lbl')
        s.tx(x + 6, y + h * .25 + 4, left[0], anchor='start', cls='lbl')
        s.tx(x + 6, y + h * .75 + 4, left[1], anchor='start', cls='lbl')
        s.tx(x + w - 6, y + h * .25 + 4, right[0], anchor='end', cls='lbl')
        s.tx(x + w - 6, y + h * .75 + 4, right[1], anchor='end', cls='lbl')

    # ---- timing diagrams ----
    def sig(s, name, y, x0, x1, edges, h=22, start=0, nums=()):
        """Digital signal; y = low level. edges = x positions of transitions. nums = [(x, '1'), ...] event labels."""
        s.tx(x0 - 10, y - h / 2 + 4, name, anchor='end', cls='')
        lv = start
        pts = [(x0, y - h * lv)]
        for e in edges:
            pts.append((e, y - h * lv))
            lv ^= 1
            pts.append((e, y - h * lv))
        pts.append((x1, y - h * lv))
        p = ' '.join(f'{a},{b}' for a, b in pts)
        s.o.append(f'<polyline class="wave" points="{p}"/>')
        for x, t in nums:
            s.tx(x, y - h - 6, t, cls='w')

    def bus(s, name, y, x0, x1, a, b, label='Valid data', h=22):
        s.tx(x0 - 10, y - h / 2 + 4, name, anchor='end', cls='')
        m = y - h / 2
        s.o.append(f'<line class="busi" x1="{x0}" y1="{m}" x2="{a}" y2="{m}"/>')
        s.o.append(f'<line class="busi" x1="{b}" y1="{m}" x2="{x1}" y2="{m}"/>')
        s.o.append(f'<polygon class="busv" points="{a},{m} {a + 6},{y - h} {b - 6},{y - h} {b},{m} {b - 6},{y} {a + 6},{y}"/>')
        s.tx((a + b) / 2, m + 4, label, cls='w')

    def vgrid(s, x, y0, y1):
        s.o.append(f'<line class="grid-l" x1="{x}" y1="{y0}" x2="{x}" y2="{y1}"/>')

    def svg(s):
        return (f'<svg class="fig-svg" viewBox="0 0 {s.w} {s.h}" style="max-width:{s.w}px" role="img" '
                f'aria-label="{E(s.aria)}">' + markers(s.mid) + ''.join(s.o) + '</svg>')



def grid(d, x, y, widths, rows, rh=22, head=None, hl=(), gap=()):
    """Draw a table. rows: list of lists; a row equal to None is drawn as a '…' gap row. hl/gap = row indexes."""
    cy = y
    if head:
        cx = x
        for w, h in zip(widths, head):
            d.tx(cx + w / 2, cy - 7, h, cls='lbl')
            cx += w
    for i, r in enumerate(rows):
        cx = x
        if r is None:
            d.tx(x + sum(widths) / 2, cy + rh / 2 + 4, '⋮', cls='lbl')
            cy += rh
            continue
        for w, v in zip(widths, r):
            cls = 'fx fx-hl' if i in hl else 'fx'
            d.o.append(f'<rect x="{cx}" y="{cy}" width="{w}" height="{rh}" class="{cls}"/>')
            if v != '':
                d.tx(cx + w / 2, cy + rh / 2 + 4.5, v)
            cx += w
        cy += rh
    return cy


def field(d, x, y, parts, h=26, cls='fx'):
    """Address format bar: parts = [(label, width_px, bits_text)]."""
    cx = x
    for lab, w, bits in parts:
        d.rect(cx, y, w, h, lab, cls=cls)
        if bits:
            d.tx(cx + w / 2, y - 6, bits, cls='lbl')
        cx += w
    return cx


# =========================================================== 1. hierarchy
def f1():
    d = D(580, 210, 'Memory hierarchy in a computer system')
    d.rect(15, 22, 160, 170, cls='fx-dash')
    d.tx(95, 16, 'Auxiliary memory', cls='lbl')
    d.box(95, 67, 120, 44, 'Magnetic|tapes')
    d.box(95, 147, 120, 44, 'Magnetic|disks')
    d.ln((155, 67), (190, 67), (190, 147), (155, 147), arrow=False)
    d.ln((190, 107), (230, 107), both=True)
    d.box(290, 107, 120, 44, 'I/O|processor')
    d.box(480, 52, 140, 44, 'Main|memory')
    d.ln((350, 100), (380, 100), (380, 52), (410, 52), both=True)
    d.box(290, 172, 120, 40, 'CPU')
    d.box(480, 172, 140, 40, 'Cache|memory')
    d.ln((350, 172), (410, 172), both=True)
    d.ln((480, 74), (480, 152), both=True)
    return d.svg()


def f2():
    d = D(600, 260, 'Memory hierarchy pyramid: speed and cost increase upward, capacity increases downward')
    names = ['Registers', 'Cache', 'Main memory', 'Magnetic disk', 'Magnetic tape']
    cls = ['fx fx-acc', 'fx fx-acc', 'fx fx-good', 'fx fx-mut', 'fx fx-mut']
    cx, top, lh = 300, 20, 44
    for i, n in enumerate(names):
        w0, w1 = 60 + 70 * i, 60 + 70 * (i + 1)
        y0, y1 = top + i * lh, top + (i + 1) * lh
        d.o.append(f'<polygon class="{cls[i]}" points="{cx - w0 / 2},{y0} {cx + w0 / 2},{y0} {cx + w1 / 2},{y1} {cx - w1 / 2},{y1}"/>')
        d.tx(cx, (y0 + y1) / 2 + 4, n)
    d.ln((70, 235), (70, 25))
    d.lines(40, 130, 'faster|costlier|per bit', cls='lbl')
    d.ln((530, 25), (530, 235))
    d.lines(565, 130, 'larger|slower|cheaper', cls='lbl')
    d.tx(300, 252, 'CPU accesses registers, cache and main memory directly; auxiliary memory only through I/O', cls='sm')
    return d.svg()


# =========================================================== 2. main memory
def _chip(d, x, y, w, h, name, pins, out_both=True, outlbl='8-bit data bus'):
    d.rect(x, y, w, h, name)
    for i, (lab, txt, bubble) in enumerate(pins):
        py = y + (i + 1) * h / (len(pins) + 1)
        end = x - 8 if bubble else x
        d.ln((x - 120, py), (end, py), arrow=not bubble)
        if bubble:
            d.o.append(f'<circle class="fx" cx="{x - 4}" cy="{py}" r="4"/>')
        d.tx(x - 118, py - 5, txt, anchor='start', cls='lbl')
        d.tx(x - 14, py - 5, lab, anchor='end', cls='sm')
    d.ln((x + w, y + h / 2), (x + w + 110, y + h / 2), both=out_both)
    d.tx(x + w + 55, y + h / 2 - 7, outlbl, cls='lbl')


def f3():
    d = D(500, 170, 'Typical 128 x 8 RAM chip')
    _chip(d, 200, 20, 100, 130, '128 × 8|RAM', [('CS1', 'Chip select 1', False), ('CS2', 'Chip select 2', True),
                                                 ('RD', 'Read', False), ('WR', 'Write', False), ('AD7', '7-bit address', False)])
    return d.svg()


def f4():
    d = D(500, 130, 'Typical 512 x 8 ROM chip')
    _chip(d, 200, 15, 100, 100, '512 × 8|ROM', [('CS1', 'Chip select 1', False), ('CS2', 'Chip select 2', True),
                                                 ('AD9', '9-bit address', False)], out_both=False)
    return d.svg()


def f5():
    d = D(660, 560, 'Memory connection to the CPU: four 128 x 8 RAM chips and one 512 x 8 ROM chip')
    d.rect(30, 8, 230, 30, 'CPU')
    # bus lines leaving the CPU
    cols = {'9': 55, '8': 85, '10': 150, 'RD': 170, 'WR': 190, '1–7': 210}
    for lab, x in cols.items():
        d.tx(x, 52, lab, cls='sm')
    d.ln((55, 38), (55, 90))
    d.ln((85, 38), (85, 90))
    for k in ('10', 'RD', 'WR', '1–7'):
        d.ln((cols[k], 38), (cols[k], 520), arrow=False)
    d.ln((235, 38), (235, 510), arrow=False)
    d.tx(242, 52, '8, 9', anchor='start', cls='sm')
    d.dot(235, 60)
    d.ln((85, 60), (235, 60), arrow=False)
    d.dot(85, 60)
    d.ln((55, 66), (225, 66), (225, 70), arrow=False)
    d.dot(55, 66)
    d.ln((225, 70), (235, 70), arrow=False)
    d.dot(235, 70)
    # decoder
    d.rect(30, 90, 70, 100, '2 × 4|decoder')
    # data bus
    d.ln((260, 23), (600, 23), (600, 530), arrow=False)
    d.tx(606, 40, 'Data bus', anchor='start', cls='lbl')
    ys = [80, 175, 270, 365]
    for i, y in enumerate(ys):
        d.rect(290, y, 120, 80, f'128 × 8|RAM {i + 1}')
        pins = [('CS1', None), ('CS2', '10'), ('RD', 'RD'), ('WR', 'WR'), ('AD7', '1–7')]
        for k, (p, src) in enumerate(pins):
            py = y + 12 + k * 14
            d.tx(296, py + 4, p, anchor='start', cls='sm')
            if src is None:
                oy = 105 + i * 25
                d.tx(106, oy - 3, str(i), anchor='start', cls='sm')
                d.ln((100, oy), (130, oy), (130, py), (290, py))
            else:
                bub = p == 'CS2'
                d.ln((cols[src], py), (282 if bub else 290, py), arrow=not bub)
                if bub:
                    d.o.append(f'<circle class="fx" cx="286" cy="{py}" r="4"/>')
                d.dot(cols[src], py)
        d.ln((410, y + 40), (600, y + 40), both=True)
        d.dot(600, y + 40)
    y = 460
    d.rect(290, y, 120, 64, '512 × 8|ROM')
    pins = [('CS1', '10'), ('CS2', 'RD'), ('AD9', '1–7')]
    for k, (p, src) in enumerate(pins):
        py = y + 14 + k * 18
        d.tx(296, py + 4, p, anchor='start', cls='sm')
        bub = p == 'CS2'
        d.ln((cols[src], py), (282 if bub else 290, py), arrow=not bub)
        if bub:
            d.o.append(f'<circle class="fx" cx="286" cy="{py}" r="4"/>')
        d.dot(cols[src], py)
    d.dot(235, 510)
    d.ln((410, y + 32), (600, y + 32))
    d.dot(600, y + 32)
    d.tx(450, 552, 'Lines 8, 9 also feed the ROM address (AD9 = lines 1–9).', cls='sm')
    return d.svg()


# =========================================================== 3. auxiliary
def f6():
    import math
    d = D(520, 250, 'Magnetic disk surface divided into tracks and sectors, with a read/write head')
    cx, cy = 150, 125
    for r in (30, 55, 80, 105):
        d.o.append(f'<circle class="ring" cx="{cx}" cy="{cy}" r="{r}"/>')
    d.o.append(f'<circle class="jn" cx="{cx}" cy="{cy}" r="4"/>')
    for k in range(8):
        a = k * math.pi / 4
        d.o.append(f'<line class="wire" x1="{cx + 30 * math.cos(a):.1f}" y1="{cy + 30 * math.sin(a):.1f}" '
                   f'x2="{cx + 105 * math.cos(a):.1f}" y2="{cy + 105 * math.sin(a):.1f}"/>')
    # highlight one sector of one track
    a0, a1, r0, r1 = -math.pi / 4, 0, 55, 80
    p = (f'M{cx + r0 * math.cos(a0):.1f},{cy + r0 * math.sin(a0):.1f} L{cx + r1 * math.cos(a0):.1f},{cy + r1 * math.sin(a0):.1f} '
         f'A{r1},{r1} 0 0 1 {cx + r1:.1f},{cy} L{cx + r0:.1f},{cy} A{r0},{r0} 0 0 0 {cx + r0 * math.cos(a0):.1f},{cy + r0 * math.sin(a0):.1f} Z')
    d.o.append(f'<path class="fx fx-acc" d="{p}"/>')
    d.ln((330, 60), (cx + 72, cy - 18))
    d.tx(335, 58, 'a sector of a track', anchor='start', cls='lbl')
    d.ln((330, 210), (cx + 20, cy + 98))
    d.tx(335, 214, 'track (concentric circle)', anchor='start', cls='lbl')
    d.rect(330, 112, 150, 18, cls='fx fx-mut')
    d.o.append(f'<polygon class="fx" points="{cx + 92},{cy - 4} {330},{cy - 13} {330},{cy + 5}"/>')
    d.tx(405, 150, 'read/write head on an arm', cls='lbl')
    d.tx(405, 164, '(moves across tracks)', cls='sm')
    return d.svg()


def f7():
    d = D(640, 120, 'Information organization on magnetic tape: records grouped in blocks separated by inter-record gaps')
    x = 20
    d.ln((10, 50), (630, 50), arrow=False)
    d.ln((10, 90), (630, 90), arrow=False)
    blocks = [('block 1', ['R1', 'R2', 'R3']), ('block 2', ['R4', 'R5']), ('block 3', ['R6'])]
    for name, recs in blocks:
        x0 = x
        for r in recs:
            d.rect(x, 52, 44, 36, r, cls='fx fx-acc')
            x += 46
        d.tx((x0 + x) / 2, 40, name, cls='lbl')
        d.rect(x, 52, 50, 36, 'IRG', cls='fx fx-mut')
        x += 52
    d.rect(x, 52, 50, 36, 'EOF', cls='fx fx-hl')
    d.tx(x + 25, 108, 'end of file', cls='sm')
    d.tx(330, 112, 'IRG = inter-record gap (tape can stop and start here)', cls='sm')
    return d.svg()


# =========================================================== 4. associative memory
def f8():
    d = D(560, 260, 'Block diagram of associative memory')
    d.rect(150, 10, 230, 30, 'Argument register (A)')
    d.rect(150, 55, 230, 30, 'Key register (K)')
    d.ln((265, 40), (265, 55), arrow=False)
    d.ln((265, 85), (265, 110))
    d.rect(150, 110, 230, 100, 'Associative memory|array and logic||m words|n bits per word')
    d.rect(430, 110, 40, 100, 'M')
    d.tx(450, 102, 'Match register', cls='lbl')
    d.ln((380, 160), (430, 160))
    for i, t in enumerate(('Input', 'Read', 'Write')):
        y = 130 + i * 30
        d.ln((40, y), (150, y))
        d.tx(45, y - 5, t, anchor='start', cls='lbl')
    d.ln((265, 210), (265, 245))
    d.tx(275, 240, 'Output', anchor='start', cls='lbl')
    return d.svg()


def f9():
    d = D(560, 270, 'Associative memory of m words, n cells per word')
    xs = [130, 260, 390]
    lab = ['1', 'j', 'n']
    for x, l in zip(xs, lab):
        d.rect(x - 30, 10, 60, 26, f'A{l}')
        d.rect(x - 30, 46, 60, 26, f'K{l}')
        d.tx(x, 262, f'Bit {l}', cls='lbl')
    for (y, w) in ((95, '1'), (155, 'i'), (215, 'm')):
        d.tx(60, y + 17, f'Word {w}', anchor='end', cls='lbl')
        for x, l in zip(xs, lab):
            d.rect(x - 30, y, 60, 30, f'C{w}{l}')
        d.rect(480, y, 50, 30, f'M{w}')
        d.ln((420, y + 15), (480, y + 15))
    for x in xs:
        d.ln((x, 72), (x, 95))
    d.tx(195, 113, '…', cls='lbl')
    d.tx(325, 113, '…', cls='lbl')
    d.tx(130, 143, '⋮', cls='lbl')
    d.tx(390, 203, '⋮', cls='lbl')
    return d.svg()


def f10():
    d = D(560, 270, 'One cell of associative memory')
    d.ln((380, 15), (380, 60))
    d.ln((420, 15), (420, 60))
    d.tx(380, 12, 'Aj', cls='lbl')
    d.tx(420, 12, 'Kj', cls='lbl')
    d.rect(350, 60, 100, 50, 'Match|logic')
    d.ln((450, 85), (530, 85))
    d.tx(490, 78, 'to Mi', cls='lbl')
    d.ff(210, 70, 80, 90, 'Fij', right=('Fij', "Fij'"))
    d.andh(100, 92, w=40, h=28)
    d.andh(100, 138, w=40, h=28)
    d.ln((140, 92), (210, 92))
    d.ln((140, 138), (210, 138))
    d.ln((20, 85), (100, 85))
    d.tx(22, 80, 'Input', anchor='start', cls='lbl')
    d.ln((20, 108), (60, 108), (60, 99), (100, 99), arrow=False)
    d.tx(22, 122, 'Write', anchor='start', cls='lbl')
    d.dot(60, 108)
    d.ln((60, 108), (60, 145), (100, 145), arrow=False)
    d.dot(40, 85)
    d.ln((40, 85), (40, 131), (88, 131), arrow=False)
    d.o.append('<circle class="fx" cx="94" cy="131" r="4"/>')
    d.ln((98, 131), (100, 131), arrow=False)
    d.ln((290, 92), (320, 92), (320, 85), (350, 85))
    d.dot(320, 92)
    d.ln((320, 92), (320, 200), (360, 200), arrow=False)
    d.andh(360, 207, w=40, h=28)
    d.ln((20, 214), (360, 214), arrow=False)
    d.tx(22, 209, 'Read', anchor='start', cls='lbl')
    d.ln((400, 207), (400, 250))
    d.tx(408, 245, 'Output', anchor='start', cls='lbl')
    return d.svg()


def f11():
    d = D(720, 270, 'Match logic for one word of associative memory')
    xs = [90, 270, 480]
    lab = ['1', '2', 'n']
    for x, l in zip(xs, lab):
        d.andh(x, 70, w=40, h=26)
        d.andh(x, 120, w=40, h=26)
        d.tx(x - 17, 66, f'A{l}', anchor='end', cls='sm')
        d.tx(x - 17, 80, f'F{l}', anchor='end', cls='sm')
        d.tx(x - 17, 116, f'A{l}′', anchor='end', cls='sm')
        d.tx(x - 17, 130, f'F{l}′', anchor='end', cls='sm')
        for y in (63, 77, 113, 127):
            d.ln((x - 14, y), (x, y), arrow=False)
        # OR gate
        ox, oy = x + 70, 110
        d.o.append(f'<path class="fx" d="M{ox},{oy - 30} Q{ox + 18},{oy} {ox},{oy + 30} Q{ox + 40},{oy + 30} {ox + 58},{oy} '
                   f'Q{ox + 40},{oy - 30} {ox},{oy - 30} Z"/>')
        d.ln((x + 40, 70), (ox + 8, 70), (ox + 8, 98), arrow=False)
        d.ln((x + 40, 120), (ox + 10, 120), arrow=False)
        d.ln((ox - 20, 165), (ox - 20, 132), (ox + 8, 132), arrow=False)
        d.tx(ox - 20, 178, f'K{l}′', cls='sm')
        d.ln((ox + 58, oy), (ox + 70, oy), (ox + 70, 205), arrow=False)
        d.ln((ox + 70, 205), (ox + 70, 215), arrow=False)
    d.tx(425, 100, '…', cls='lbl')
    # big AND
    d.o.append('<path class="fx" d="M210,215 H640 V228 A215,32 0 0 1 210,228 Z"/>')
    for x in xs:
        d.ln((x + 140, 205), (x + 140, 215), arrow=False)
    d.tx(425, 236, 'AND of all terms', cls='lbl')
    d.ln((425, 260), (425, 262), arrow=False)
    d.ln((640, 228), (690, 228))
    d.tx(695, 232, 'Mi', anchor='start', cls='b')
    d.tx(360, 22, 'Each bit: (Aj Fij + Aj′ Fij′ + Kj′)', cls='sec')
    return d.svg()


# =========================================================== 5. cache
def f12():
    d = D(520, 120, 'Example of cache memory: 32K x 12 main memory and 512 x 12 cache')
    d.rect(20, 35, 140, 50, 'Main memory|32K × 12')
    d.rect(200, 35, 140, 50, 'Cache memory|512 × 12', cls='fx fx-acc')
    d.rect(390, 35, 110, 50, 'CPU')
    d.ln((160, 60), (200, 60), both=True)
    d.ln((340, 60), (390, 60), both=True)
    d.ln((90, 35), (90, 15), (445, 15), (445, 35), both=True)
    d.tx(270, 10, 'on a miss the word comes from main memory', cls='sm')
    return d.svg()


def f13():
    d = D(420, 200, 'Associative mapping cache, all numbers in octal')
    d.tx(210, 16, 'CPU address (15 bits)', cls='lbl')
    d.rect(90, 24, 120, 28, 'Argument reg.')
    d.ln((150, 52), (150, 76))
    grid(d, 90, 92, [120, 120], [['01000', '3450'], ['02777', '6710'], ['22345', '1234'], None],
         head=['Address', 'Data'])
    d.tx(340, 120, 'CAM: searched', anchor='start', cls='sm')
    d.tx(340, 134, 'by address', anchor='start', cls='sm')
    return d.svg()


def f14():
    d = D(560, 210, 'Addressing relationships between main and cache memories (direct mapping)')
    field(d, 40, 30, [('Tag', 90, '6 bits'), ('Index', 135, '9 bits')])
    d.rect(40, 90, 200, 100, 'Main memory|32K × 12||address = 15 bits|data = 12 bits')
    d.tx(32, 102, '00 000', anchor='end', cls='sm')
    d.tx(32, 188, '77 777', anchor='end', cls='sm')
    d.rect(330, 110, 180, 70, 'Cache memory|512 × 12||address = 9 bits', cls='fx fx-acc')
    d.tx(322, 122, '000', anchor='end', cls='sm')
    d.tx(322, 178, '777', anchor='end', cls='sm')
    d.ln((197, 56), (197, 70), (420, 70), (420, 110))
    d.tx(430, 90, 'index → cache', anchor='start', cls='lbl')
    d.ln((140, 56), (140, 90))
    d.tx(146, 78, 'tag + index → main memory', anchor='start', cls='sm')
    return d.svg()


def f15():
    d = D(560, 245, 'Direct mapping cache organization: (a) main memory, (b) cache')
    rows = [['00000', '1220'], None, ['00777', '2340'], ['01000', '3450'], None, ['01777', '4560'], ['02000', '5670'], None,
            ['02777', '6710']]
    grid(d, 30, 26, [80, 80], rows, rh=20, head=['Address', 'Data'])
    d.tx(110, 238, '(a) Main memory', cls='lbl')
    grid(d, 320, 46, [60, 50, 80], [['000', '00', '1220'], None, None, ['777', '02', '6710']], rh=24, head=['Index', 'Tag', 'Data'])
    d.tx(415, 170, '(b) Cache memory', cls='lbl')
    return d.svg()


def f16():
    d = D(600, 270, 'Direct mapping cache with block size of 8 words')
    rows = [['000', '01', '3450'], None, ['007', '01', '6578'], ['010', '', ''], None, ['017', '', ''], None, ['770', '02', ''], None,
            ['777', '02', '6710']]
    grid(d, 70, 26, [60, 50, 70], rows, rh=22, head=['Index', 'Tag', 'Data'])
    for (y0, y1, t) in ((26, 92, 'Block 0'), (92, 158, 'Block 1'), (180, 246, 'Block 63')):
        d.ln((62, y0 + 2), (56, y0 + 2), (56, y1 - 2), (62, y1 - 2), arrow=False)
        d.tx(50, (y0 + y1) / 2 + 4, t, anchor='end', cls='sm')
    field(d, 330, 60, [('Tag', 80, '6'), ('Block', 80, '6'), ('Word', 60, '3')])
    d.ln((410, 98), (410, 104), (550, 104), (550, 98), arrow=False)
    d.tx(480, 120, 'Index (9 bits)', cls='lbl')
    d.lines(450, 175, '512 words = 64 blocks × 8 words|one tag per block|a miss loads all 8 words', cls='sm', lh=14)
    return d.svg()


def f17():
    d = D(520, 140, 'Two-way set-associative mapping cache')
    grid(d, 60, 30, [60, 50, 70, 50, 70], [['000', '01', '3450', '02', '5670'], None, ['777', '02', '6710', '00', '2340']],
         rh=26, head=['Index', 'Tag', 'Data', 'Tag', 'Data'])
    d.ln((180, 118), (180, 124), (420, 124), (420, 118), arrow=False)
    d.tx(300, 136, 'one set = 2 (tag, data) pairs under the same index', cls='sm')
    return d.svg()


def f18():
    d = D(600, 230, 'Address formats for the 32K-word memory and 512-word cache')
    d.tx(20, 40, 'Associative', anchor='start', cls='b')
    field(d, 200, 22, [('Address (stored whole in the CAM)', 300, '15 bits')])
    d.tx(20, 95, 'Direct', anchor='start', cls='b')
    field(d, 200, 77, [('Tag', 120, '6'), ('Index', 180, '9')])
    d.tx(20, 150, 'Direct, 8-word blocks', anchor='start', cls='b')
    field(d, 200, 132, [('Tag', 120, '6'), ('Block', 120, '6'), ('Word', 60, '3')])
    d.tx(20, 205, '2-way set-associative', anchor='start', cls='b')
    field(d, 200, 187, [('Tag', 120, '6'), ('Index (set)', 180, '9')])
    return d.svg()


# =========================================================== 6. virtual memory
def f19():
    d = D(560, 260, 'Relation between address space and memory space in a virtual memory system')
    items = ['Program 1', 'Data 1,1', 'Data 1,2', 'Program 2', 'Data 2,1']
    d.tx(110, 18, 'Auxiliary memory', cls='sec')
    for i, t in enumerate(items):
        d.rect(40, 28 + i * 34, 140, 34, t)
    d.tx(110, 214, 'Address space', cls='lbl')
    d.tx(110, 230, 'N = 1024K = 2²⁰', cls='lbl')
    d.tx(420, 18, 'Main memory', cls='sec')
    d.rect(350, 28, 140, 170)
    d.rect(350, 40, 140, 30, 'Program 1', cls='fx fx-acc')
    d.rect(350, 130, 140, 30, 'Data 1,1', cls='fx fx-acc')
    d.tx(420, 214, 'Memory space', cls='lbl')
    d.tx(420, 230, 'M = 32K = 2¹⁵', cls='lbl')
    d.ln((180, 45), (350, 55))
    d.ln((180, 79), (350, 145))
    d.tx(265, 250, 'parts of a program need not be contiguous in main memory', cls='sm')
    return d.svg()


def f20():
    d = D(640, 190, 'Memory table for mapping a virtual address')
    d.rect(20, 40, 110, 50, 'Virtual|address reg.|(20 bits)')
    d.ln((130, 65), (190, 65))
    d.rect(190, 30, 120, 70, 'Memory|mapping|table')
    d.ln((310, 65), (370, 65))
    d.rect(370, 40, 120, 50, 'Main memory|address reg.|(15 bits)')
    d.ln((490, 65), (530, 65))
    d.rect(530, 25, 90, 80, 'Main|memory')
    d.rect(190, 130, 120, 40, 'Memory table|buffer reg.')
    d.ln((250, 100), (250, 130), both=True)
    d.rect(530, 130, 90, 40, 'Main memory|buffer reg.')
    d.ln((575, 105), (575, 130), both=True)
    return d.svg()


def f21():
    d = D(420, 330, 'Address space and memory space split into groups of 1K words')
    for i in range(8):
        d.rect(60, 20 + i * 34, 110, 34, f'Page {i}')
    d.tx(115, 306, 'Address space', cls='lbl')
    d.tx(115, 322, 'N = 8K = 2¹³', cls='lbl')
    for i in range(4):
        d.rect(250, 88 + i * 34, 110, 34, f'Block {i}', cls='fx fx-acc')
    d.tx(305, 250, 'Memory space', cls='lbl')
    d.tx(305, 266, 'M = 4K = 2¹²', cls='lbl')
    return d.svg()


def f22():
    d = D(660, 300, 'Memory page table in a paged system')
    field(d, 30, 30, [('1 0 1', 60, 'Page no.'), ('0 1 0 1 0 1 0 0 1 1', 200, 'Line number')])
    d.tx(300, 48, 'Virtual address', anchor='start', cls='lbl')
    rows = [['000', '', '0'], ['001', '11', '1'], ['010', '00', '1'], ['011', '', '0'], ['100', '', '0'], ['101', '01', '1'],
            ['110', '10', '1'], ['111', '', '0']]
    grid(d, 30, 100, [50, 50, 60], rows, rh=22, head=['Table addr', 'Block', 'Presence'], hl=(5,))
    d.ln((60, 56), (60, 75), (14, 75), (14, 221), (30, 221))
    d.tx(110, 296, 'Memory page table', cls='lbl')
    d.rect(250, 210, 80, 26, '01   1', cls='fx fx-acc')
    d.tx(290, 250, 'Memory table buffer reg.', cls='sm')
    d.ln((190, 221), (250, 221))
    d.rect(380, 120, 160, 26, '01 0101010011', cls='fx fx-acc')
    d.tx(460, 160, 'Main memory address reg.', cls='sm')
    d.ln((290, 210), (290, 133), (380, 133))
    d.ln((260, 56), (260, 90), (480, 90), (480, 120))
    d.tx(370, 84, 'line number copied unchanged', cls='sm')
    for i in range(4):
        d.rect(570, 60 + i * 34, 80, 34, f'Block {i}', cls='fx fx-hl' if i == 1 else 'fx')
    d.ln((540, 133), (570, 111))
    d.tx(610, 52, 'Main memory', cls='lbl')
    return d.svg()


def f23():
    d = D(520, 230, 'An associative memory page table')
    field(d, 60, 30, [('1 0 1', 60, 'Page no.'), ('Line number', 160, '')])
    d.tx(290, 48, 'Argument register', anchor='start', cls='lbl')
    field(d, 60, 70, [('1 1 1', 60, ''), ('0 0', 50, '')])
    d.tx(180, 88, 'Key register', anchor='start', cls='lbl')
    grid(d, 60, 120, [60, 50], [['0 0 1', '1 1'], ['0 1 0', '0 0'], ['1 0 1', '0 1'], ['1 1 0', '1 0']], rh=22, hl=(2,))
    d.tx(90, 222, 'Page no.', cls='lbl')
    d.tx(145, 222, 'Block no.', cls='lbl')
    d.ln((170, 175), (260, 175))
    d.tx(268, 172, 'match → block 01', anchor='start', cls='lbl')
    d.tx(268, 186, 'goes to the memory address register', anchor='start', cls='sm')
    return d.svg()


def f24():
    d = D(600, 290, 'Steps in handling a page fault')
    d.rect(20, 120, 110, 60, 'LOAD M')
    d.tx(75, 196, 'program', cls='sm')
    grid(d, 190, 110, [50, 30], [['', ''], ['', 'i'], ['', ''], ['', '']], rh=20)
    d.tx(230, 206, 'page table', cls='sm')
    d.rect(190, 20, 80, 40, 'OS', cls='fx fx-acc')
    d.rect(400, 20, 160, 50, 'Backing store|(disk)', cls='fx fx-mut')
    d.rect(380, 120, 200, 140)
    d.tx(480, 276, 'main memory', cls='sm')
    d.rect(435, 190, 100, 30, 'free frame', cls='fx fx-hl')
    d.ln((130, 140), (190, 140))
    d.tx(160, 133, '① ref', cls='w')
    d.ln((230, 110), (230, 60))
    d.tx(236, 90, '② trap', anchor='start', cls='w')
    d.ln((270, 40), (400, 45))
    d.tx(335, 34, '③ page is on disk', cls='w')
    d.ln((485, 70), (485, 190))
    d.tx(491, 100, '④ bring in page', anchor='start', cls='w')
    d.ln((435, 205), (270, 145))
    d.tx(300, 200, '⑤ reset page table', cls='w')
    d.ln((190, 170), (130, 170))
    d.tx(160, 230, '⑥ restart instruction', cls='w')
    return d.svg()


FIGS = {f'F{i}': globals()[f'f{i}'] for i in range(1, 25)}
