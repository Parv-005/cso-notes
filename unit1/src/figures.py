#!/usr/bin/env python3
"""SVG figure builders for the Unit 1 notes (basic computer organization and design). Each fN() returns an <svg> string."""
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
        if isinstance(bits, tuple):
            d.tx(cx + 4, y - 6, bits[0], anchor='start', cls='lbl')
            if len(bits) > 1:
                d.tx(cx + w - 4, y - 6, bits[1], anchor='end', cls='lbl')
        elif bits:
            d.tx(cx + w / 2, y - 6, bits, cls='lbl')
        cx += w
    return cx




class _Figs(dict):
    """FIGS['F7'] -> f7(); figures can be defined in any order."""
    def __getitem__(s, k):
        return globals()['f' + k.strip()[1:]]


FIGS = _Figs()


# ---------------------------------------------------------------- extra gate / block helpers
def orh(d, x, cy, w=40, h=30, xor=False):
    """OR (or XOR) gate pointing right; inputs near x+6, output at (x+w, cy)."""
    r = h / 2
    d.o.append(f'<path class="fx" d="M{x},{cy - r} Q{x + w * .6},{cy - r} {x + w},{cy} Q{x + w * .6},{cy + r} {x},{cy + r} '
               f'Q{x + w * .28},{cy} {x},{cy - r} Z"/>')
    if xor:
        d.o.append(f'<path class="wire" d="M{x - 6},{cy - r} Q{x - 6 + w * .28},{cy} {x - 6},{cy + r}"/>')


def ordown(d, cx, top, w=30, h=32, xor=False):
    """OR / XOR gate pointing down; inputs on the top edge, output at (cx, top+h)."""
    r = w / 2
    d.o.append(f'<path class="fx" d="M{cx - r},{top} Q{cx},{top + h * .28} {cx + r},{top} Q{cx + r},{top + h * .6} {cx},{top + h} '
               f'Q{cx - r},{top + h * .6} {cx - r},{top} Z"/>')
    if xor:
        d.o.append(f'<path class="wire" d="M{cx - r},{top - 6} Q{cx},{top - 6 + h * .28} {cx + r},{top - 6}"/>')


def invh(d, x, cy, w=22):
    """Inverter pointing right: input at x, output at x+w."""
    d.o.append(f'<polygon class="fx" points="{x},{cy - 9} {x + w - 7},{cy} {x},{cy + 9}"/>')
    d.o.append(f'<circle class="fx" cx="{x + w - 3.5}" cy="{cy}" r="3.5"/>')


def trih(d, x, cy, w=26, h=24):
    """Three-state buffer pointing right; control enters the bottom edge at x + w/2."""
    d.o.append(f'<polygon class="fx" points="{x},{cy - h / 2} {x + w},{cy} {x},{cy + h / 2}"/>')


def mux(d, x, y, w, h, title, n, labels=True, side='left'):
    """Rectangle MUX; returns the y of its n data inputs (left side)."""
    d.rect(x, y, w, h)
    d.lines(x + w / 2 + 6, y + h / 2, title, cls='lbl')
    ys = [round(y + (i + 1) * h / (n + 1), 1) for i in range(n)]
    if labels:
        for i, yy in enumerate(ys):
            d.tx(x + 5, yy + 4, str(i), anchor='start', cls='sm')
    return ys


def cells(d, x, y, vals, w=26, h=24, hl=(), cls='fx'):
    for i, v in enumerate(vals):
        c = 'fx fx-hl' if i in hl else cls
        d.o.append(f'<rect x="{x + i * w}" y="{y}" width="{w}" height="{h}" class="{c}"/>')
        d.tx(x + i * w + w / 2, y + h / 2 + 4.5, v)
    return x + len(vals) * w


def curve(d, x1, y1, x2, y2, bend=-18, cls='wire'):
    mx, my = (x1 + x2) / 2, min(y1, y2) + bend
    d.o.append(f'<path class="{cls}" d="M{x1},{y1} Q{mx},{my} {x2},{y2}" marker-end="url(#{d.mid}-ink)"/>')


# =========================================================== 1. register transfer
def f1():
    d = D(660, 110, 'Block diagrams of registers')
    d.rect(20, 38, 90, 30, 'R1')
    d.tx(65, 95, '(a) Register R1', cls='lbl')
    cells(d, 150, 38, list('76543210'), w=22, h=30)
    d.tx(238, 95, '(b) Showing individual bits', cls='lbl')
    d.rect(370, 38, 110, 30, 'R2')
    d.tx(374, 30, '15', anchor='start', cls='sm')
    d.tx(476, 30, '0', anchor='end', cls='sm')
    d.tx(425, 95, '(c) Numbering of bits', cls='lbl')
    d.rect(510, 38, 70, 30, 'PC(H)')
    d.rect(580, 38, 70, 30, 'PC(L)')
    for x, t, a in ((514, '15', 'start'), (576, '8', 'end'), (584, '7', 'start'), (646, '0', 'end')):
        d.tx(x, 30, t, anchor=a, cls='sm')
    d.tx(580, 95, '(d) Divided into two parts', cls='lbl')
    return d.svg()


def f2():
    d = D(660, 215, 'Transfer from R1 to R2 when P = 1: block diagram and timing diagram')
    d.box(70, 140, 100, 44, 'Control|circuit')
    d.rect(170, 28, 130, 36, 'R1')
    d.rect(170, 118, 130, 44)
    d.tx(235, 145, 'R2', cls='b')
    d.tx(176, 138, 'Load', anchor='start', cls='sm')
    d.ln((235, 64), (235, 118))
    d.ln((229, 96), (241, 86), arrow=False)
    d.tx(250, 95, 'n', anchor='start', cls='lbl')
    d.ln((120, 140), (170, 140))
    d.tx(145, 133, 'P', cls='lbl')
    d.ln((235, 196), (235, 162))
    d.o.append('<polygon class="fx" points="227,162 243,162 235,154"/>')
    d.tx(244, 196, 'Clock', anchor='start', cls='lbl')
    d.tx(165, 208, '(a) Block diagram', cls='lbl')
    # timing
    x0, x1 = 420, 650
    d.sig('Clock', 80, x0, x1, [440, 470, 500, 530, 560, 590, 620], start=0)
    d.sig('Load', 140, x0, x1, [506, 566], start=0)
    for x, t in ((500, 't'), (560, 't + 1')):
        d.vgrid(x, 40, 160)
        d.tx(x, 36, t, cls='lbl')
    d.ln((600, 176), (563, 148))
    d.tx(600, 188, 'Transfer occurs here', cls='w')
    d.tx(535, 210, '(b) Timing diagram', cls='lbl')
    return d.svg()


# =========================================================== 2. bus
def f3():
    d = D(680, 300, 'Bus system for four registers built with four 4 x 1 multiplexers')
    regs = 'ABCD'
    for k in range(4):
        bit = 3 - k
        x = 40 + k * 155
        ys = mux(d, x, 100, 112, 54, f'4 × 1|MUX {bit}', 4, labels=False)
        for j in range(4):
            sx = x + 14 + j * 28
            d.ln((sx, 186), (sx, 154))
            d.tx(sx, 168 - 18 + 2, str(j), cls='sm')
            d.tx(sx, 200, f'{regs[j]}{bit}', cls='lbl')
        d.ln((x + 56, 100), (x + 56, 40))
        d.tx(x + 64, 62, f'bus line {bit}', anchor='start', cls='sm')
    for y, s in ((116, 'S1'), (136, 'S0')):
        d.tx(14, y + 4, s, cls='lbl')
        d.ln((24, y), (40, y))
        for k in range(1, 4):
            d.ln((40 + (k - 1) * 155 + 112, y), (40 + k * 155, y))
    d.rect(36, 22, 586, 18, '4-line common bus', cls='fx fx-acc')
    for k, r in enumerate(regs):
        x = 40 + k * 155
        cells(d, x + 4, 236, [f'{r}3', f'{r}2', f'{r}1', f'{r}0'], w=26, h=22)
        d.tx(x + 56, 228, f'Register {r}', cls='lbl')
    d.tx(340, 286, 'Bit i of registers A, B, C, D goes to inputs 0, 1, 2, 3 of MUX i; S1 S0 = 00, 01, 10, 11 puts A, B, C, D on the bus.', cls='sm')
    return d.svg()


def f4():
    d = D(660, 250, 'Three-state buffer, and one bus line built with three-state buffers and a decoder')
    trih(d, 60, 90, 44, 40)
    d.ln((20, 90), (60, 90), arrow=False)
    d.tx(18, 84, 'A', anchor='start', cls='lbl')
    d.ln((104, 90), (150, 90))
    d.tx(152, 94, 'Y', anchor='start', cls='lbl')
    d.ln((80, 150), (80, 100))
    d.tx(80, 164, 'C (control)', cls='lbl')
    d.lines(90, 200, 'C = 1 → Y = A (0 or 1)|C = 0 → high impedance', cls='sm')
    d.tx(90, 240, '(a) Three-state buffer', cls='lbl')
    # (b)
    d.rect(250, 60, 80, 160, '2 × 4|decoder')
    for y, s in ((100, 'S1'), (130, 'S0'), (190, 'E')):
        d.ln((215, y), (250, y))
        d.tx(212, y + 4, s, anchor='end', cls='lbl')
    d.tx(218, 176, 'enable', anchor='end', cls='sm')
    d.tx(232, 88, 'select', anchor='end', cls='sm')
    for i, (cy, nm) in enumerate(((50, 'A0'), (95, 'B0'), (140, 'C0'), (185, 'D0'))):
        trih(d, 440, cy, 28, 26)
        d.ln((390, cy), (440, cy), arrow=False)
        d.tx(386, cy + 4, nm, anchor='end', cls='lbl')
        yo = 75 + i * 40
        d.tx(334, yo - 4, str(i), anchor='start', cls='sm')
        d.ln((330, yo), (454, yo), (454, cy + 7))
        d.ln((468, cy), (540, cy), arrow=False)
        d.dot(540, cy)
    d.ln((540, 50), (540, 185), arrow=False)
    d.ln((540, 118), (610, 118))
    d.lines(612, 140, 'Bus line|for bit 0', cls='lbl', anchor='start')
    d.tx(440, 240, '(b) Only the buffer whose decoder output is 1 drives the line', cls='lbl')
    return d.svg()


def f5():
    d = D(560, 210, 'Memory unit with address register AR and data register DR')
    d.rect(200, 50, 170, 100, 'Memory unit|2ᵏ words × n bits')
    d.ln((60, 75), (200, 75))
    d.tx(62, 68, 'Address from AR (k lines)', anchor='start', cls='lbl')
    d.ln((110, 110), (200, 110))
    d.tx(106, 114, 'Read', anchor='end', cls='lbl')
    d.ln((110, 132), (200, 132))
    d.tx(106, 136, 'Write', anchor='end', cls='lbl')
    d.ln((285, 14), (285, 50))
    d.tx(293, 26, 'Data input (from DR or R1), n lines', anchor='start', cls='lbl')
    d.ln((285, 150), (285, 186))
    d.tx(293, 180, 'Data output (to DR), n lines', anchor='start', cls='lbl')
    d.lines(460, 100, 'Read:  DR ← M[AR]|Write: M[AR] ← R1', cls='', anchor='middle')
    return d.svg()


# =========================================================== 3. arithmetic
def f6():
    d = D(660, 185, '4-bit binary adder made of four full adders')
    for k in range(4):
        i = 3 - k
        x = 80 + k * 140
        d.rect(x, 60, 70, 56, 'FA')
        d.ln((x + 18, 26), (x + 18, 60))
        d.tx(x + 18, 20, f'B{i}', cls='lbl')
        d.ln((x + 52, 26), (x + 52, 60))
        d.tx(x + 52, 20, f'A{i}', cls='lbl')
        d.ln((x + 35, 116), (x + 35, 150))
        d.tx(x + 35, 166, f'S{i}', cls='lbl')
        src = x + 140 if k < 3 else 640
        d.ln((src, 88), (x + 70, 88))
        d.tx((src + x + 70) / 2, 81, f'C{i}', cls='lbl')
    d.ln((80, 88), (25, 88))
    d.tx(40, 81, 'C4', cls='lbl')
    return d.svg()


def f7():
    d = D(680, 250, '4-bit adder-subtractor: M = 0 adds, M = 1 subtracts')
    d.ln((660, 44), (98 + 28 - 16, 44), arrow=False)
    d.tx(664, 48, 'M', anchor='start', cls='b')
    for k in range(4):
        i = 3 - k
        x = 80 + k * 140
        cx = x + 20
        ordown(d, cx, 62, 28, 30, xor=True)
        d.ln((cx - 8, 22), (cx - 8, 60))
        d.tx(cx - 8, 18, f'B{i}', cls='lbl')
        d.dot(cx + 8, 44)
        d.ln((cx + 8, 44), (cx + 8, 60))
        d.ln((cx, 92), (cx, 120))
        d.ln((x + 52, 22), (x + 52, 120))
        d.tx(x + 52, 18, f'A{i}', cls='lbl')
        d.rect(x, 120, 70, 56, 'FA')
        d.ln((x + 35, 176), (x + 35, 206))
        d.tx(x + 35, 222, f'S{i}', cls='lbl')
        src = x + 140 if k < 3 else 640
        if k == 3:
            d.dot(640, 44)
            d.ln((640, 44), (640, 148), arrow=False)
        d.ln((src, 148), (x + 70, 148))
        d.tx((src + x + 70) / 2, 141, f'C{i}', cls='lbl')
    d.tx(646, 100, 'C0 = M', anchor='start', cls='sm')
    d.ln((80, 148), (25, 148))
    d.tx(40, 141, 'C4', cls='lbl')
    d.tx(340, 244, 'XOR: B ⊕ 0 = B (add), B ⊕ 1 = B′ (with C0 = 1 this is A + B′ + 1 = A − B)', cls='sm')
    return d.svg()


def f8():
    d = D(640, 175, '4-bit binary incrementer made of half adders')
    for k in range(4):
        i = 3 - k
        x = 80 + k * 135
        d.rect(x, 60, 66, 50, 'HA')
        d.tx(x + 33, 72, 'x', cls='sm')
        d.tx(x + 60, 88, 'y', anchor='end', cls='sm')
        d.tx(x + 6, 88, 'C', anchor='start', cls='sm')
        d.tx(x + 33, 106, 'S', cls='sm')
        d.ln((x + 33, 26), (x + 33, 60))
        d.tx(x + 33, 20, f'A{i}', cls='lbl')
        d.ln((x + 33, 110), (x + 33, 140))
        d.tx(x + 33, 156, f'S{i}', cls='lbl')
        src = x + 135 if k < 3 else 620
        d.ln((src, 85), (x + 66, 85))
        d.tx((src + x + 66) / 2, 78, '1' if k == 3 else f'C{i}', cls='lbl')
    d.ln((80, 85), (25, 85))
    d.tx(40, 78, 'C4', cls='lbl')
    return d.svg()


def f9():
    d = D(640, 400, '4-bit arithmetic circuit: a 4 x 1 multiplexer chooses Y for each full adder')
    d.ln((470, 20), (470, 62))
    d.tx(478, 30, 'Cin', anchor='start', cls='lbl')
    for i in range(4):
        y0 = 40 + i * 78
        ys = mux(d, 220, y0 + 8, 64, 60, '4×1 MUX|S1 S0', 4)
        # B input and its complement
        d.tx(40, ys[0] + 4, f'B{i}', anchor='end', cls='lbl')
        d.ln((46, ys[0]), (220, ys[0]))
        d.dot(110, ys[0])
        d.ln((110, ys[0]), (110, ys[1]), (150, ys[1]), arrow=False)
        invh(d, 150, ys[1], 22)
        d.ln((172, ys[1]), (220, ys[1]))
        d.tx(196, ys[1] - 4, f'B{i}′', cls='sm')
        d.ln((196, ys[2]), (220, ys[2]))
        d.tx(192, ys[2] + 4, '0', anchor='end', cls='sm')
        d.ln((196, ys[3]), (220, ys[3]))
        d.tx(192, ys[3] + 4, '1', anchor='end', cls='sm')
        # A input to FA
        d.tx(40, y0 + 2 + 4, f'A{i}', anchor='end', cls='lbl')
        d.ln((46, y0 + 2), (425, y0 + 2), (425, y0 + 22))
        d.rect(400, y0 + 22, 90, 48, 'FA')
        d.tx(412, y0 + 52, 'X', cls='sm')
        d.ln((284, y0 + 38), (330, y0 + 38), (330, y0 + 56), (400, y0 + 56))
        d.tx(380, y0 + 52, f'Y{i}', cls='sm')
        d.ln((490, y0 + 46), (560, y0 + 46))
        d.tx(566, y0 + 50, f'D{i}', anchor='start', cls='lbl')
        d.ln((470, y0 + 70), (470, y0 + 78 + 22))
        d.tx(478, y0 + 84 if i < 3 else y0 + 92, f'C{i + 1}' if i < 3 else 'Cout', anchor='start', cls='lbl')
    d.tx(320, 394, 'S1, S0 go to all four multiplexers: Y = B, B′, 0 or 1; each stage computes D = A + Y + Cin', cls='sm')
    return d.svg()


# =========================================================== 4. logic
def f10():
    d = D(560, 240, 'One stage of the logic circuit: AND, OR, XOR and complement selected by S1 S0')
    xa, xb = 50, 80
    d.tx(xa, 18, 'Aᵢ', cls='lbl')
    d.tx(xb, 18, 'Bᵢ', cls='lbl')
    d.ln((xa, 24), (xa, 196), arrow=False)
    d.ln((xb, 24), (xb, 154), arrow=False)
    gates = [(52, 'and'), (100, 'or'), (148, 'xor'), (196, 'not')]
    for cy, g in gates:
        if g == 'not':
            d.ln((xa, cy), (190, cy), arrow=False)
            invh(d, 190, cy, 26)
            out = 216
        else:
            d.ln((xa, cy - 8), (180, cy - 8), arrow=False)
            d.ln((xb, cy + 8), (180, cy + 8), arrow=False)
            d.dot(xa, cy - 8)
            d.dot(xb, cy + 8)
            if g == 'and':
                d.andh(180, cy, 40, 32)
            else:
                orh(d, 180, cy, 40, 32, xor=(g == 'xor'))
            out = 220
        ys = 52 + [0, 48, 96, 144][[c for c, _ in gates].index(cy)]
        d.ln((out, cy), (330, cy))
    d.rect(330, 30, 70, 190)
    d.lines(372, 125, '4 × 1|MUX', cls='lbl')
    for k, cy in enumerate((52, 100, 148, 196)):
        d.tx(336, cy + 4, str(k), anchor='start', cls='sm')
    for x, s in ((350, 'S1'), (380, 'S0')):
        d.ln((x, 8), (x, 30))
        d.tx(x + 8, 16, s, anchor='start', cls='lbl')
    d.ln((400, 125), (460, 125))
    d.tx(466, 129, 'Eᵢ', anchor='start', cls='b')
    for cy, t in ((52, 'AND'), (100, 'OR'), (148, 'XOR'), (196, 'NOT')):
        d.tx(270, cy - 6, t, cls='sm')
    return d.svg()


# =========================================================== 5. shift + ALSU
def _shift_panel(d, x, y, kind, title):
    labels = ['Rn−1', 'Rn−2', '…', 'R1', 'R0']
    w = 46
    cells(d, x, y, labels, w=w, h=26, hl=(0,) if kind == 'ashr' else ())
    cx = [x + w * i + w / 2 for i in range(5)]
    if kind in ('shl', 'cil'):
        for i in range(1, 5):
            curve(d, cx[i] - 6, y, cx[i - 1] + 6, y)
        if kind == 'shl':
            d.ln((x + 5 * w + 30, y + 13), (x + 5 * w, y + 13))
            d.tx(x + 5 * w + 34, y + 17, '0', anchor='start', cls='b')
            d.ln((x, y + 13), (x - 26, y + 13))
            d.tx(x - 30, y + 17, 'lost', anchor='end', cls='sm')
        else:
            d.ln((x, y + 13), (x - 16, y + 13), (x - 16, y + 44), (x + 5 * w + 16, y + 44), (x + 5 * w + 16, y + 13), (x + 5 * w, y + 13))
    elif kind in ('shr', 'cir'):
        for i in range(4):
            curve(d, cx[i] + 6, y, cx[i + 1] - 6, y)
        if kind == 'shr':
            d.ln((x - 30, y + 13), (x, y + 13))
            d.tx(x - 34, y + 17, '0', anchor='end', cls='b')
            d.ln((x + 5 * w, y + 13), (x + 5 * w + 26, y + 13))
            d.tx(x + 5 * w + 30, y + 17, 'lost', anchor='start', cls='sm')
        else:
            d.ln((x + 5 * w, y + 13), (x + 5 * w + 16, y + 13), (x + 5 * w + 16, y + 44), (x - 16, y + 44), (x - 16, y + 13), (x, y + 13))
    elif kind == 'ashr':
        for i in range(1, 4):
            curve(d, cx[i] + 6, y, cx[i + 1] - 6, y)
        curve(d, cx[0] + 6, y, cx[1] - 6, y)
        d.o.append(f'<path class="wire" d="M{cx[0] - 8},{y + 26} C{cx[0] - 22},{y + 50} {cx[0] + 22},{y + 50} {cx[0] + 8},{y + 26}" '
                   f'marker-end="url(#{d.mid}-ink)"/>')
        d.ln((x + 5 * w, y + 13), (x + 5 * w + 26, y + 13))
        d.tx(x + 5 * w + 30, y + 17, 'lost', anchor='start', cls='sm')
        d.tx(cx[0] + 26, y + 50, 'sign bit stays', anchor='start', cls='sm')
    d.tx(x + 2.5 * w, y - 26, title, cls='lbl')


def f11():
    d = D(680, 260, 'Logical, circular and arithmetic shifts')
    _shift_panel(d, 70, 50, 'shl', 'Logical shift left (shl): 0 enters R0')
    _shift_panel(d, 410, 50, 'shr', 'Logical shift right (shr): 0 enters Rn−1')
    _shift_panel(d, 70, 170, 'cil', 'Circular shift left (cil): Rn−1 goes to R0')
    _shift_panel(d, 410, 170, 'ashr', 'Arithmetic shift right (ashr)')
    return d.svg()


def f12():
    d = D(560, 300, '4-bit combinational circuit shifter built from four 2 x 1 multiplexers')
    ins = [('A1', 'IL'), ('A2', 'A0'), ('A3', 'A1'), ('IR', 'A2')]
    for i, (a, b) in enumerate(ins):
        y = 24 + i * 66
        ys = mux(d, 200, y, 80, 50, f'MUX {i}', 2)
        d.ln((140, ys[0]), (200, ys[0]))
        d.tx(134, ys[0] + 4, a, anchor='end', cls='lbl')
        d.ln((140, ys[1]), (200, ys[1]))
        d.tx(134, ys[1] + 4, b, anchor='end', cls='lbl')
        d.ln((280, y + 25), (330, y + 25))
        d.tx(336, y + 29, f'H{i}', anchor='start', cls='lbl')
        d.ln((240, y + 56), (240, y + 50)) if False else None
    d.ln((60, 288), (240, 288), (240, 272))
    d.tx(56, 292, 'S', anchor='end', cls='b')
    d.tx(250, 284, 'to all MUXes', anchor='start', cls='sm')
    d.lines(460, 110, 'S = 0: shift right|H3 H2 H1 H0 = IR A3 A2 A1', cls='sm')
    d.lines(460, 170, 'S = 1: shift left|H3 H2 H1 H0 = A2 A1 A0 IL', cls='sm')
    d.lines(460, 230, 'IR, IL = serial inputs|for right / left shift', cls='sm')
    return d.svg()


def f13():
    d = D(620, 330, 'One stage of the arithmetic logic shift unit')
    d.rect(150, 22, 150, 70, 'One stage of|arithmetic circuit|(Fig. 3.4)', cls='fx fx-mut')
    d.rect(150, 116, 150, 64, 'One stage of|logic circuit|(Fig. 4.1)', cls='fx fx-mut')
    for y, t in ((44, 'Aᵢ'), (72, 'Bᵢ')):
        d.ln((70, y), (150, y))
        d.tx(64, y + 4, t, anchor='end', cls='lbl')
    d.dot(110, 44)
    d.dot(126, 72)
    d.ln((110, 44), (110, 134), (150, 134))
    d.ln((126, 72), (126, 162), (150, 162))
    d.ln((225, 4), (225, 22))
    d.tx(233, 12, 'Cᵢ', anchor='start', cls='lbl')
    d.ln((225, 92), (225, 112), arrow=False)
    d.ln((225, 92), (262, 92), arrow=False) if False else None
    d.tx(233, 108, 'Cᵢ₊₁ (to next stage)', anchor='start', cls='sm')
    ys = mux(d, 400, 22, 70, 280, '4 × 1|MUX', 4)
    d.ln((300, 57), (350, 57), (350, ys[0]), (400, ys[0]))
    d.tx(330, 51, 'Dᵢ', cls='lbl')
    d.ln((300, 148), (350, 148), (350, ys[1]), (400, ys[1]))
    d.tx(326, 142, 'Eᵢ', cls='lbl')
    d.ln((70, ys[2]), (400, ys[2]))
    d.tx(64, ys[2] + 4, 'Aᵢ₊₁', anchor='end', cls='lbl')
    d.tx(370, ys[2] - 5, 'shr', cls='sm')
    d.ln((70, ys[3]), (400, ys[3]))
    d.tx(64, ys[3] + 4, 'Aᵢ₋₁', anchor='end', cls='lbl')
    d.tx(370, ys[3] - 5, 'shl', cls='sm')
    for x, s_ in ((420, 'S3'), (450, 'S2')):
        d.ln((x, 4), (x, 22))
        d.tx(x + 7, 12, s_, anchor='start', cls='lbl')
    d.ln((470, 162), (540, 162))
    d.tx(546, 166, 'Fᵢ', anchor='start', cls='b')
    d.tx(300, 324, 'S1 S0 and Cin go to both stages; S3 S2 choose arithmetic, logic, shift right or shift left', cls='sm')
    return d.svg()


def f14():
    d = D(680, 360, 'Designed 8-operation ALSU stage with three selection inputs S2 S1 S0')
    # inputs and rails
    d.tx(36, 18, 'Aᵢ', anchor='end', cls='lbl')
    d.ln((42, 14), (320, 14), (320, 40))
    d.dot(60, 14)
    d.ln((60, 14), (60, 238), (120, 238), arrow=False)
    d.dot(60, 186)
    d.ln((60, 186), (120, 186), arrow=False)
    ys = mux(d, 170, 40, 64, 110, 'Y-MUX|4×1', 4)
    d.tx(36, ys[0] + 4, 'Bᵢ', anchor='end', cls='lbl')
    d.ln((42, ys[0]), (170, ys[0]))
    d.dot(80, ys[0])
    d.ln((80, ys[0]), (80, 254), (120, 254), arrow=False)
    d.dot(80, 202)
    d.ln((80, 202), (120, 202), arrow=False)
    d.dot(100, ys[0])
    d.ln((100, ys[0]), (100, ys[1]), (114, ys[1]), arrow=False)
    invh(d, 114, ys[1], 22)
    d.ln((136, ys[1]), (170, ys[1]))
    for k, v in ((2, '0'), (3, '1')):
        d.ln((150, ys[k]), (170, ys[k]))
        d.tx(146, ys[k] + 4, v, anchor='end', cls='sm')
    d.tx(202, 34, 'S1 S0', cls='sm')
    # full adder
    d.rect(300, 40, 80, 80, 'FA')
    d.tx(328, 32, 'X', anchor='start', cls='sm')
    d.ln((234, 95), (300, 95))
    d.tx(266, 89, 'Yᵢ', cls='sm')
    d.ln((410, 22), (410, 56), (380, 56))
    d.tx(416, 28, 'Cᵢ', anchor='start', cls='lbl')
    d.ln((340, 120), (340, 146))
    d.tx(348, 144, 'Cᵢ₊₁', anchor='start', cls='lbl')
    # logic / shift
    d.andh(120, 194, 38, 30)
    orh(d, 120, 246, 38, 30)
    lys = mux(d, 230, 172, 64, 170, 'L-MUX|4×1', 4)
    d.ln((158, 194), (190, 194), (190, lys[0]), (230, lys[0]))
    d.ln((158, 246), (200, 246), (200, lys[1]), (230, lys[1]))
    d.ln((150, lys[2]), (230, lys[2]))
    d.tx(146, lys[2] + 4, 'Aᵢ₊₁ (shr)', anchor='end', cls='sm')
    d.ln((150, lys[3]), (230, lys[3]))
    d.tx(146, lys[3] + 4, 'Aᵢ₋₁ (shl)', anchor='end', cls='sm')
    d.tx(262, 166, 'S1 S0', cls='sm')
    # output mux
    oys = mux(d, 500, 70, 64, 160, '2×1|MUX', 2)
    d.ln((380, 96), (460, 96), (460, oys[0]), (500, oys[0]))
    d.tx(430, 90, 'Dᵢ', cls='lbl')
    d.ln((294, 257), (460, 257), (460, oys[1]), (500, oys[1]))
    d.tx(430, 251, 'Lᵢ', cls='lbl')
    d.ln((532, 44), (532, 70))
    d.tx(540, 54, 'S2', anchor='start', cls='lbl')
    d.ln((564, 150), (630, 150))
    d.tx(636, 154, 'Fᵢ', anchor='start', cls='b')
    d.tx(580, 300, 'S2 = 0: Fᵢ = Dᵢ (arithmetic)', cls='sm')
    d.tx(580, 316, 'S2 = 1: Fᵢ = Lᵢ (logic / shift)', cls='sm')
    d.tx(580, 332, 'Stage 0: Cin = S1 ⊕ S0', cls='sm')
    return d.svg()


# =========================================================== 6. stored program, registers, bus
def f15():
    d = D(640, 260, 'Stored program organization: 4096 x 16 memory, instruction = opcode + address, one accumulator')
    field(d, 30, 50, [('Opcode', 90, ('15', '12')), ('Address', 210, ('11', '0'))], h=30)
    d.tx(165, 100, 'Instruction format', cls='lbl')
    field(d, 30, 140, [('Binary operand', 300, ('15', '0'))], h=30)
    d.tx(180, 190, 'Operand format (bit 15 = sign in 2′s complement)', cls='lbl')
    d.rect(410, 20, 170, 80, 'Instructions|(program)')
    d.rect(410, 100, 170, 80, 'Operands|(data)')
    d.tx(495, 196, 'Memory 4096 × 16', cls='lbl')
    d.ln((495, 180), (495, 214), arrow=True) if False else None
    d.rect(410, 214, 170, 34, 'Accumulator (AC)', cls='fx fx-acc')
    d.ln((590, 140), (612, 140), (612, 231), (580, 231))
    return d.svg()


def _memcol(d, x, rows, w=150, h=26):
    """rows: list of (y, address, content); returns dict address -> (y)"""
    pos = {}
    for y, a, c in rows:
        d.rect(x, y, w, h, c)
        d.tx(x - 8, y + h / 2 + 4, a, anchor='end', cls='lbl')
        pos[a] = y + h / 2
    return pos


def f16():
    d = D(680, 300, 'Direct and indirect address')
    p = _memcol(d, 90, [(40, '22', '0   ADD   457'), (150, '457', 'Operand')])
    d.ln((240, p['22']), (262, p['22']), (262, p['457']), (240, p['457']))
    d.tx(268, 100, 'EA = 457', anchor='start', cls='lbl')
    d.tx(165, 32, 'I  opcode  address', cls='sm')
    d.ln((165, 176), (165, 222))
    d.rect(90, 222, 150, 30, 'AC ← AC + operand', cls='fx fx-acc')
    d.tx(165, 286, '(a) Direct address: 2 memory references', cls='lbl')
    q = _memcol(d, 450, [(30, '35', '1   ADD   300'), (100, '300', '1350'), (170, '1350', 'Operand')])
    d.ln((600, q['35']), (622, q['35']), (622, q['300']), (600, q['300']))
    d.ln((600, q['300']), (640, q['300']), (640, q['1350']), (600, q['1350']))
    d.tx(646, 150, 'EA = 1350', anchor='start', cls='sm')
    d.tx(525, 22, 'I  opcode  address', cls='sm')
    d.ln((525, 196), (525, 228))
    d.rect(450, 228, 150, 30, 'AC ← AC + operand', cls='fx fx-acc')
    d.tx(525, 286, '(b) Indirect address: 3 memory references', cls='lbl')
    return d.svg()


def _reg(d, x, y, w, name, hi, h=28, cls='fx'):
    d.rect(x, y, w, h, name, cls=cls)
    d.tx(x + 3, y - 4, str(hi), anchor='start', cls='sm')
    d.tx(x + w - 3, y - 4, '0', anchor='end', cls='sm')


def f17():
    d = D(660, 230, 'Basic computer registers and memory')
    d.rect(20, 30, 150, 170, 'Memory|4096 words|16 bits per word')
    _reg(d, 230, 40, 120, 'AR', 11)
    _reg(d, 230, 95, 120, 'PC', 11)
    _reg(d, 230, 150, 160, 'DR', 15)
    _reg(d, 450, 40, 160, 'IR', 15)
    _reg(d, 450, 95, 160, 'TR', 15)
    _reg(d, 450, 150, 160, 'AC', 15, cls='fx fx-acc')
    _reg(d, 230, 200 - 2, 80, 'OUTR', 7, h=24)
    _reg(d, 340, 200 - 2, 80, 'INPR', 7, h=24)
    d.rect(620, 150, 30, 28, 'E', cls='fx fx-acc')
    return d.svg()


def f18():
    d = D(660, 640, 'Basic computer registers connected to a 16-bit common bus')
    bx = 540
    d.rect(bx, 30, 18, 570, cls='fx fx-acc')
    d.tx(bx + 9, 22, '16-bit common bus', cls='lbl')
    for x, s in ((bx - 40, 'S2'), (bx - 20, 'S1'), (bx, 'S0')):
        pass
    d.tx(bx + 9, 616, 'S2 S1 S0 select the source', cls='sm')
    d.tx(bx + 9, 630, '(number on each arrow)', cls='sm')

    def reg(y, name, code=None, load=True, ctrl='LD INR CLR', h=34, cls='fx'):
        d.rect(200, y, 200, h, name, cls=cls)
        if ctrl:
            d.tx(396, y + h - 5, ctrl, anchor='end', cls='sm')
        if code is not None:
            d.ln((400, y + 10), (bx, y + 10))
            d.tx(bx - 10, y + 6, str(code), anchor='end', cls='b')
        if load:
            d.ln((bx, y + h - 9), (400, y + h - 9))
    # memory
    d.rect(200, 40, 200, 64, 'Memory unit|4096 × 16')
    d.ln((400, 54), (bx, 54))
    d.tx(bx - 10, 50, '7', anchor='end', cls='b')
    d.ln((bx, 90), (400, 90))
    d.tx(470, 86, 'write data', cls='sm')
    d.tx(470, 50, 'read data', cls='sm')
    for x, t in ((250, 'Write'), (340, 'Read')):
        d.ln((x, 14), (x, 40))
        d.tx(x + 6, 20, t, anchor='start', cls='sm')
    reg(130, 'AR', 1)
    d.ln((200, 147), (176, 147), (176, 72), (200, 72))
    d.tx(172, 112, 'Address', anchor='end', cls='sm')
    reg(184, 'PC', 2)
    reg(238, 'DR', 3)
    d.rect(230, 296, 140, 34, 'Adder and|logic', cls='fx fx-mut')
    d.ln((300, 272), (300, 296))
    d.rect(440, 297, 32, 32, 'E', cls='fx fx-acc')
    d.ln((370, 313), (440, 313))
    reg(352, 'AC', 4, load=False, cls='fx fx-acc')
    d.ln((300, 330), (300, 352))
    d.ln((200, 369), (188, 369), (188, 320), (230, 320))
    reg(410, 'INPR', None, load=False, ctrl='')
    d.ln((200, 427), (164, 427), (164, 305), (230, 305))
    d.ln((80, 427), (130, 427)) if False else None
    d.tx(160, 444, 'from input device', anchor='end', cls='sm')
    reg(464, 'IR', 5, ctrl='LD')
    reg(518, 'TR', 6)
    reg(572, 'OUTR', None, ctrl='LD')
    d.ln((bx, 598), (400, 598)) if False else None
    d.ln((200, 589), (130, 589))
    d.tx(126, 593, 'to output device', anchor='end', cls='sm')
    d.tx(100, 250, 'Clock to', cls='sm')
    d.tx(100, 264, 'every register', cls='sm')
    return d.svg()


# =========================================================== 7. instruction formats
def f19():
    d = D(640, 250, 'Basic computer instruction formats')
    field(d, 40, 34, [('I', 40, '15'), ('Opcode', 100, ('14', '12')), ('Address', 300, ('11', '0'))], h=30)
    d.tx(40, 82, '(a) Memory-reference instruction   (opcode = 000 through 110; I = 0 direct, I = 1 indirect)', anchor='start', cls='lbl')
    field(d, 40, 112, [('0  1  1  1', 140, ('15', '12')), ('Register operation', 300, ('11', '0'))], h=30)
    d.tx(40, 160, '(b) Register-reference instruction   (opcode = 111, I = 0: hex 7xxx)', anchor='start', cls='lbl')
    field(d, 40, 190, [('1  1  1  1', 140, ('15', '12')), ('I/O operation', 300, ('11', '0'))], h=30)
    d.tx(40, 238, '(c) Input-output instruction   (opcode = 111, I = 1: hex Fxxx)', anchor='start', cls='lbl')
    return d.svg()


# =========================================================== 8. control unit, timing, instruction cycle
def f20():
    d = D(660, 345, 'Control unit of the basic computer')
    cells_ = [(80, 30, '15'), (110, 90, '14 13 12'), (200, 240, '11 – 0')]
    for x, w, t in cells_:
        d.rect(x, 20, w, 30)
        d.tx(x + w / 2, 14, t, cls='sm')
    d.tx(450, 40, 'Instruction register (IR)', anchor='start', cls='lbl')
    # I flip-flop
    d.ln((95, 50), (95, 110))
    d.rect(66, 110, 44, 30, 'I')
    d.ln((88, 140), (88, 182), (470, 182))
    d.tx(300, 176, 'I', cls='lbl')
    # 3x8 decoder
    d.ln((155, 50), (155, 88))
    d.rect(124, 88, 96, 82, '3 × 8|decoder')
    d.tx(226, 102, '0', anchor='start', cls='sm')
    d.tx(226, 162, '7', anchor='start', cls='sm')
    for y, t in ((106, 'D0'), (160, 'D7')):
        d.ln((220, y), (470, y))
        d.tx(300, y - 4, t, cls='lbl')
    d.tx(300, 138, '⋮', cls='lbl')
    # bits 11-0
    d.ln((320, 50), (320, 66), (520, 66), (520, 90))
    d.tx(420, 62, 'IR(0–11)', cls='sm')
    # control gates
    d.rect(470, 90, 120, 200, 'Control|logic|gates', cls='fx fx-acc')
    d.ln((590, 190), (640, 190))
    d.lines(615, 214, 'Control|outputs', cls='sm')
    d.ln((530, 330), (530, 290))
    d.tx(538, 326, 'Other inputs', anchor='start', cls='sm')
    # timing
    d.rect(124, 200, 96, 52, '4 × 16|decoder')
    for y, t in ((212, 'T15'), (244, 'T0')):
        d.ln((220, y), (470, y))
        d.tx(300, y - 4, t, cls='lbl')
    d.tx(300, 232, '⋮', cls='lbl')
    d.tx(226, 216, '15', anchor='start', cls='sm')
    d.tx(226, 248, '0', anchor='start', cls='sm')
    d.rect(112, 282, 120, 46, 'Sequence|counter (SC)')
    d.ln((172, 282), (172, 252))
    for y, t in ((292, 'Increment (INR)'), (305, 'Clear (CLR)'), (318, 'Clock')):
        d.ln((30, y), (112, y))
        d.tx(32, y - 2, t, anchor='start', cls='sm')
    return d.svg()


def f21():
    d = D(660, 300, 'Example of control timing signals')
    x0, x1, P = 100, 610, 80
    starts = [110 + P * k for k in range(7)]
    edges = []
    for k in range(6):
        edges += [starts[k], starts[k] + P / 2]
    d.sig('Clock', 50, x0, x1, edges)
    for k, t in enumerate(['T0', 'T1', 'T2', 'T3', 'T4', 'T0']):
        d.tx(starts[k] + P / 2, 18, t, cls='lbl')
        d.vgrid(starts[k], 22, 280)
    d.sig('T0', 86, x0, x1, [starts[0], starts[1], starts[5]])
    d.sig('T1', 120, x0, x1, [starts[1], starts[2]])
    d.sig('T2', 154, x0, x1, [starts[2], starts[3]])
    d.sig('T3', 188, x0, x1, [starts[3], starts[4]])
    d.sig('T4', 222, x0, x1, [starts[4], starts[5]])
    d.sig('D3', 256, x0, x1, [starts[2]])
    d.sig('CLR SC', 290, x0, x1, [starts[4], starts[5]])
    return d.svg()


def f22():
    d = D(680, 520, 'Flowchart for the instruction cycle (initial configuration)')
    cx = 340
    d.term(cx, 26, 120, 34, 'Start|SC ← 0')
    d.box(cx, 82, 200, 32, 'AR ← PC')
    d.box(cx, 136, 250, 36, 'IR ← M[AR], PC ← PC + 1')
    d.box(cx, 200, 270, 52, 'Decode opcode in IR(12–14)|AR ← IR(0–11), I ← IR(15)')
    for y, t in ((82, 'T0'), (136, 'T1'), (200, 'T2')):
        d.tx(cx - 150 if t != 'T2' else cx - 150, y + 4, t, anchor='end', cls='b')
    d.ln((cx, 43), (cx, 66))
    d.ln((cx, 98), (cx, 118))
    d.ln((cx, 154), (cx, 174))
    d.ln((cx, 226), (cx, 244))
    d.dia(cx, 272, 130, 56, 'D7')
    d.tx(cx - 72, 266, '0 = memory reference', anchor='end', cls='sm')
    d.tx(cx + 72, 266, '1 = register or I/O', anchor='start', cls='sm')
    lx, rx = 170, 510
    d.ln((cx - 65, 272), (lx, 272), (lx, 314))
    d.ln((cx + 65, 272), (rx, 272), (rx, 314))
    for x in (lx, rx):
        d.dia(x, 340, 90, 50, 'I')
    # memory-reference branch
    d.ln((lx - 45, 340), (lx - 80, 340), (lx - 80, 384))
    d.ln((lx + 45, 340), (lx + 80, 340), (lx + 80, 384))
    d.tx(lx - 60, 334, '1', cls='lbl')
    d.tx(lx + 60, 334, '0', cls='lbl')
    d.box(lx - 80, 402, 120, 34, 'AR ← M[AR]')
    d.box(lx + 80, 402, 110, 34, 'Nothing')
    d.tx(lx - 80, 432, 'indirect, T3', cls='sm')
    d.tx(lx + 80, 432, 'direct, T3', cls='sm')
    d.ln((lx - 80, 419), (lx - 80, 450), (lx, 450), (lx, 466), arrow=True)
    d.ln((lx + 80, 419), (lx + 80, 450), (lx, 450), arrow=False)
    d.box(lx, 488, 260, 40, 'Execute memory-reference|instruction, SC ← 0 (from T4)', cls='fx fx-acc')
    # register / io branch
    d.ln((rx - 45, 340), (rx - 80, 340), (rx - 80, 440))
    d.ln((rx + 45, 340), (rx + 80, 340), (rx + 80, 440))
    d.tx(rx - 60, 334, '1', cls='lbl')
    d.tx(rx + 60, 334, '0', cls='lbl')
    d.box(rx - 80, 466, 150, 50, 'Execute|input-output instr.|SC ← 0 (T3)', cls='fx fx-acc')
    d.box(rx + 85, 466, 150, 50, 'Execute|register-reference|instr. SC ← 0 (T3)', cls='fx fx-acc')
    return d.svg()


# =========================================================== 9. memory-reference instructions
def f23():
    d = D(660, 305, 'Example of the BSA instruction')
    for x, after, title in ((110, False, '(a) Memory, PC and AR at time T4'), (430, True, '(b) Memory and PC after execution')):
        rows = [(30, '20', '0   BSA   135'), (56, '21', 'Next instruction'),
                (110, '135', '21' if after else ''), (136, '136', 'Subroutine'), (162, '', ''), (188, '', ''), (214, '', '1   BUN   135')]
        _memcol(d, x, rows)
        d.tx(x + 75, 100, '⋮', cls='lbl')
        d.tx(x + 75, 296, title, cls='lbl')
        if not after:
            d.tx(x + 160, 73, '← PC = 21', anchor='start', cls='lbl')
            d.tx(x + 160, 127, '← AR = 135', anchor='start', cls='lbl')
        else:
            d.tx(x + 160, 153, '← PC = 136', anchor='start', cls='lbl')
            d.tx(x + 160, 127, '← return address', anchor='start', cls='sm')
    d.tx(330, 264, 'The last instruction BUN 135 I (indirect) jumps back to 21', cls='sm')
    return d.svg()


def f24():
    d = D(690, 340, 'Flowchart for the memory-reference instructions')
    cols = [
        ('AND', [('D0T4', 'DR ← M[AR]'), ('D0T5', 'AC ← AC ∧ DR|SC ← 0')]),
        ('ADD', [('D1T4', 'DR ← M[AR]'), ('D1T5', 'AC ← AC + DR|E ← Cout, SC ← 0')]),
        ('LDA', [('D2T4', 'DR ← M[AR]'), ('D2T5', 'AC ← DR|SC ← 0')]),
        ('STA', [('D3T4', 'M[AR] ← AC|SC ← 0')]),
        ('BUN', [('D4T4', 'PC ← AR|SC ← 0')]),
        ('BSA', [('D5T4', 'M[AR] ← PC|AR ← AR + 1'), ('D5T5', 'PC ← AR|SC ← 0')]),
        ('ISZ', [('D6T4', 'DR ← M[AR]'), ('D6T5', 'DR ← DR + 1'), ('D6T6', 'M[AR] ← DR|if DR = 0: PC ← PC + 1|SC ← 0')]),
    ]
    for k, (name, steps) in enumerate(cols):
        row, col = (0, k) if k < 4 else (1, k - 4)
        cx = 95 + col * 168 if row == 0 else 140 + col * 205
        y = 24 if row == 0 else 160
        d.tx(cx, y, name, cls='b')
        yy = y + 14
        for j, (t, txt) in enumerate(steps):
            n = len(txt.split('|'))
            h = 18 + 15 * n
            d.box(cx, yy + h / 2, 150 if row == 0 else 176, h, txt)
            d.tx(cx + (75 if row == 0 else 88), yy - 3, t, anchor='end', cls='sm')
            if j + 1 < len(steps):
                d.ln((cx, yy + h), (cx, yy + h + 14))
            yy += h + 14
    return d.svg()


# =========================================================== 10. I/O and interrupt
def f25():
    d = D(660, 250, 'Input-output configuration of the basic computer')
    for x, t in ((80, 'Input-output|terminal'), (290, 'Serial communication|interface'), (520, 'Computer registers|and flip-flops')):
        d.lines(x, 22, t, cls='lbl')
    d.box(80, 90, 110, 40, 'Printer')
    d.box(80, 190, 110, 40, 'Keyboard')
    d.box(290, 90, 140, 40, 'Transmitter|interface')
    d.box(290, 190, 140, 40, 'Receiver|interface')
    d.box(470, 90, 80, 34, 'OUTR')
    d.box(470, 190, 80, 34, 'INPR')
    d.box(600, 140, 60, 34, 'AC', cls='fx fx-acc')
    d.box(470, 128, 50, 24, 'FGO', cls='fx fx-mut')
    d.box(470, 228, 50, 24, 'FGI', cls='fx fx-mut')
    d.ln((220, 90), (135, 90))
    d.tx(178, 84, 'serial', cls='sm')
    d.ln((135, 190), (220, 190))
    d.tx(178, 184, 'serial', cls='sm')
    d.ln((430, 90), (360, 90))
    d.ln((360, 190), (430, 190))
    d.ln((600, 123), (600, 90), (510, 90))
    d.ln((510, 190), (600, 190), (600, 157))
    d.tx(560, 84, 'AC(0–7)', cls='sm')
    d.tx(560, 204, 'to AC(0–7)', cls='sm')
    return d.svg()


def f26():
    d = D(680, 400, 'Flowchart for the interrupt cycle')
    d.ln((40, 10), (330, 10), (330, 26))
    d.dia(330, 52, 130, 52, 'R = 1 ?')
    d.ln((265, 52), (170, 52), (170, 92))
    d.tx(220, 46, '0', cls='lbl')
    d.ln((395, 52), (520, 52), (520, 92))
    d.tx(455, 46, '1', cls='lbl')
    d.box(170, 112, 200, 40, 'Instruction cycle|fetch, decode, execute')
    d.box(520, 112, 200, 40, 'Interrupt cycle', cls='fx fx-acc')
    d.box(520, 178, 230, 44, 'Store return address in|location 0: M[0] ← PC')
    d.box(520, 240, 230, 40, 'Branch to location 1|PC ← 1')
    d.box(520, 298, 230, 32, 'IEN ← 0, R ← 0')
    d.ln((520, 132), (520, 156))
    d.ln((520, 200), (520, 220))
    d.ln((520, 260), (520, 282))
    d.ln((520, 314), (520, 372), (40, 372), (40, 10), arrow=False)
    d.ln((170, 132), (170, 152))
    d.dia(170, 176, 110, 48, 'IEN = 1 ?')
    d.ln((115, 176), (40, 176), arrow=False)
    d.tx(78, 170, '0', cls='lbl')
    d.ln((170, 200), (170, 226))
    d.tx(180, 216, '1', anchor='start', cls='lbl')
    d.dia(170, 250, 110, 48, 'FGI = 1 ?')
    d.ln((170, 274), (170, 301))
    d.tx(180, 292, '0', anchor='start', cls='lbl')
    d.dia(170, 325, 110, 48, 'FGO = 1 ?')
    d.ln((115, 325), (40, 325), arrow=False)
    d.tx(78, 319, '0', cls='lbl')
    d.box(330, 288, 90, 34, 'R ← 1', cls='fx fx-acc')
    d.ln((225, 250), (310, 250), (310, 271))
    d.tx(260, 244, '1', cls='lbl')
    d.ln((225, 325), (310, 325), (310, 305))
    d.tx(260, 319, '1', cls='lbl')
    d.ln((375, 288), (392, 288), (392, 372), arrow=False)
    for x, y in ((40, 176), (40, 325), (392, 372)):
        d.dot(x, y)
    return d.svg()


def f27():
    d = D(660, 300, 'Demonstration of the interrupt cycle')
    for x, after, title in ((110, False, '(a) Before the interrupt'), (430, True, '(b) After the interrupt cycle')):
        rows = [(20, '0', '256' if after else ''), (46, '1', '0   BUN   1120'),
                (100, '255', 'Main program'), (126, '256', ''), (180, '1120', 'I/O program'), (206, '', ''), (232, '', '1   BUN   0')]
        _memcol(d, x, rows)
        d.tx(x + 75, 90, '⋮', cls='lbl')
        d.tx(x + 75, 170, '⋮', cls='lbl')
        d.tx(x + 75, 290, title, cls='lbl')
        if not after:
            d.tx(x + 160, 143, '← PC = 256', anchor='start', cls='lbl')
        else:
            d.tx(x + 160, 63, '← PC = 1', anchor='start', cls='lbl')
            d.tx(x + 160, 37, '← return address', anchor='start', cls='sm')
    return d.svg()


def f28():
    d = D(690, 590, 'Flowchart for computer operation')
    d.term(345, 22, 230, 34, 'Start|SC ← 0, IEN ← 0, R ← 0')
    d.ln((345, 39), (345, 56))
    d.dia(345, 80, 110, 46, 'R')
    d.ln((290, 80), (190, 80), (190, 112))
    d.tx(240, 74, '0 (instruction cycle)', cls='sm')
    d.ln((400, 80), (560, 80), (560, 112))
    d.tx(480, 74, '1 (interrupt cycle)', cls='sm')
    L = 190
    steps = [(130, 34, 'AR ← PC', "R′T0"), (184, 34, 'IR ← M[AR], PC ← PC + 1', "R′T1"),
             (248, 60, 'AR ← IR(0–11), I ← IR(15)|D0…D7 ← Decode IR(12–14)', "R′T2")]
    for i, (y, h, t, c) in enumerate(steps):
        d.box(L, y, 250, h, t)
        d.tx(L - 128, y - h / 2 - 3, c, anchor='start', cls='sm')
        if i:
            pass
    d.ln((L, 147), (L, 167))
    d.ln((L, 201), (L, 218))
    d.ln((L, 278), (L, 300))
    d.dia(L, 324, 100, 46, 'D7')
    d.ln((L - 50, 324), (95, 324), (95, 356))
    d.tx(120, 318, '0', cls='lbl')
    d.ln((L + 50, 324), (300, 324), (300, 356))
    d.tx(268, 318, '1', cls='lbl')
    d.dia(95, 378, 80, 42, 'I')
    d.dia(300, 378, 80, 42, 'I')
    d.ln((55, 378), (45, 378), (45, 420))
    d.ln((135, 378), (148, 378), (148, 420))
    d.tx(48, 372, '1', anchor='end', cls='lbl')
    d.tx(146, 372, '0', anchor='start', cls='lbl')
    d.box(45, 440, 84, 40, 'AR ← M[AR]')
    d.box(148, 440, 84, 40, 'Nothing')
    d.tx(45, 474, "D7′IT3", cls='sm')
    d.tx(148, 474, "D7′I′T3", cls='sm')
    d.ln((45, 460), (45, 494), (97, 494), (97, 512))
    d.ln((148, 460), (148, 494), (97, 494), arrow=False)
    d.box(97, 536, 164, 46, 'Execute memory-|reference instr.', cls='fx fx-acc')
    d.tx(97, 572, "D7′T4 onwards", cls='sm')
    d.ln((260, 378), (246, 378), (246, 500))
    d.ln((340, 378), (374, 378), (374, 500))
    d.tx(250, 372, '1', anchor='end', cls='lbl')
    d.tx(352, 372, '0', anchor='start', cls='lbl')
    d.box(246, 528, 120, 52, 'Execute I/O|instruction', cls='fx fx-acc')
    d.box(374, 528, 128, 52, 'Execute register-|ref. instruction', cls='fx fx-acc')
    d.tx(246, 566, 'D7IT3', cls='sm')
    d.tx(374, 566, "D7I′T3", cls='sm')
    R = 560
    for i, (y, h, t, c) in enumerate([(130, 34, 'AR ← 0, TR ← PC', 'RT0'), (190, 34, 'M[AR] ← TR, PC ← 0', 'RT1'),
                                      (256, 50, 'PC ← PC + 1, IEN ← 0|R ← 0, SC ← 0', 'RT2')]):
        d.box(R, y, 220, h, t, cls='fx')
        d.tx(R - 108, y - h / 2 - 3, c, anchor='start', cls='sm')
    d.ln((R, 147), (R, 173))
    d.ln((R, 207), (R, 231))
    d.lines(560, 330, 'R is set to 1 when|T0′T1′T2′ (IEN)(FGI + FGO) = 1,|i.e. at the end of an instruction cycle|with interrupts on and a flag set.', cls='sm')
    d.lines(560, 420, 'Every “SC ← 0” returns to the top:|the next instruction (or the|interrupt cycle) starts at T0.', cls='sm')
    return d.svg()


# =========================================================== 11. design of basic computer
def f29():
    d = D(660, 320, 'Control gates associated with AR')
    d.rect(300, 26, 220, 44, 'AR')
    d.ln((210, 48), (300, 48))
    d.tx(214, 42, 'From bus (12)', anchor='start', cls='sm')
    d.ln((520, 48), (610, 48))
    d.tx(606, 42, 'To bus (12)', anchor='end', cls='sm')
    for x, t in ((340, 'LD'), (410, 'INR'), (480, 'CLR')):
        d.tx(x, 64, t, cls='sm')
    gates = [(104, "R′, T0"), (144, "R′, T2"), (184, "D7′, I, T3"), (234, 'D5, T4'), (276, 'R, T0')]
    for cy, lab in gates:
        d.andh(140, cy, 38, 28)
        d.ln((80, cy - 7), (140, cy - 7), arrow=False)
        d.ln((80, cy + 7), (140, cy + 7), arrow=False)
        d.tx(74, cy + 4, lab, anchor='end', cls='lbl')
    orh(d, 240, 144, 42, 50)
    d.ln((178, 104), (210, 104), (210, 128), (246, 128), arrow=False)
    d.ln((178, 144), (248, 144), arrow=False)
    d.ln((178, 184), (210, 184), (210, 160), (246, 160), arrow=False)
    d.ln((282, 144), (340, 144), (340, 70))
    d.ln((178, 234), (410, 234), (410, 70))
    d.ln((178, 276), (480, 276), (480, 70))
    d.lines(565, 180, "LD(AR) = R′T0 + R′T2 + D7′IT3|INR(AR) = D5T4|CLR(AR) = RT0", cls='', anchor='middle')
    return d.svg()


def f30():
    d = D(680, 230, 'Control of the IEN flip-flop and the encoder for bus selection')
    d.ff(200, 50, 70, 90, 'IEN', left=('J', 'K'), right=('Q', ''))
    d.andh(80, 72, 38, 28)
    d.ln((30, 65), (80, 65), arrow=False)
    d.ln((30, 79), (80, 79), arrow=False)
    d.tx(26, 69, 'p', anchor='end', cls='lbl')
    d.tx(26, 83, 'B7', anchor='end', cls='lbl')
    d.ln((118, 72), (200, 72))
    orh(d, 140, 118, 40, 34)
    d.andh(70, 108, 34, 22)
    d.andh(70, 134, 34, 22)
    d.tx(64, 106, 'p, B6', anchor='end', cls='sm')
    d.tx(64, 138, 'R, T2', anchor='end', cls='sm')
    d.ln((104, 108), (146, 108), arrow=False)
    d.ln((104, 134), (120, 134), (120, 128), (146, 128), arrow=False)
    d.ln((180, 118), (200, 118))
    d.tx(140, 190, 'p = D7IT3:  J = pB7 (ION),  K = pB6 + RT2', cls='sm')
    d.tx(140, 215, '(a) Control input for IEN', cls='lbl')
    d.rect(420, 30, 90, 150, 'Encoder')
    for i in range(7):
        y = 44 + i * 20
        d.ln((380, y), (420, y))
        d.tx(376, y + 4, f'x{i + 1}', anchor='end', cls='sm')
    for i, s in enumerate(('S2', 'S1', 'S0')):
        y = 75 + i * 30
        d.ln((510, y), (560, y))
        d.tx(566, y + 4, s, anchor='start', cls='lbl')
    d.lines(625, 105, 'bus|select|inputs', cls='sm')
    d.tx(510, 215, '(b) Encoder for bus selection inputs', cls='lbl')
    return d.svg()


def f31():
    d = D(640, 210, 'Circuits associated with AC')
    d.rect(180, 40, 140, 90, 'Adder and|logic circuit', cls='fx fx-mut')
    d.rect(400, 60, 140, 50, 'Accumulator|register (AC)', cls='fx fx-acc')
    d.ln((60, 70), (180, 70))
    d.tx(64, 64, 'From DR (16)', anchor='start', cls='sm')
    d.ln((60, 105), (180, 105))
    d.tx(64, 99, 'From INPR (8)', anchor='start', cls='sm')
    d.ln((320, 85), (400, 85))
    d.tx(360, 79, '16', cls='sm')
    d.ln((540, 85), (620, 85))
    d.tx(580, 79, 'To bus (16)', cls='sm')
    d.dot(580, 85)
    d.ln((580, 85), (580, 22), (160, 22), (160, 52), (180, 52))
    d.tx(370, 16, 'AC output fed back to the adder (16)', cls='sm')
    d.rect(400, 150, 140, 40, 'Control gates')
    for x, t in ((430, 'LD'), (470, 'INR'), (510, 'CLR')):
        d.ln((x, 150), (x, 110))
        d.tx(x + 3, 134, t, anchor='start', cls='sm')
    d.ln((350, 170), (400, 170))
    d.tx(346, 174, 'Clock', anchor='end', cls='sm')
    return d.svg()


def f32():
    d = D(660, 400, 'Gate structure for controlling the LD, INR and CLR of AC')
    gates = [('D0, T5', 'AND'), ('D1, T5', 'ADD'), ('D2, T5', 'DR'), ('p, B11', 'INPR'),
             ('r, B9', 'COM'), ('r, B7', 'SHR'), ('r, B6', 'SHL')]
    for k, (inp, nm) in enumerate(gates):
        cy = 30 + k * 40
        d.andh(130, cy, 38, 26)
        d.ln((80, cy - 6), (130, cy - 6), arrow=False)
        d.ln((80, cy + 6), (130, cy + 6), arrow=False)
        d.tx(74, cy + 4, inp, anchor='end', cls='lbl')
        d.ln((168, cy), (250, cy), arrow=False)
        d.tx(200, cy - 5, nm, cls='sm')
        d.ln((250, cy), (268, cy), (268, 150 - 30 + k * 10), (300, 150 - 30 + k * 10), arrow=False)
    orh(d, 296, 150, 50, 90)
    d.ln((346, 150), (430, 150), (430, 96))
    d.rect(400, 40, 200, 56, 'AC')
    for x, t in ((430, 'LD'), (500, 'INR'), (570, 'CLR')):
        d.tx(x, 90, t, cls='sm')
    for cy, inp, x in ((330, 'r, B5', 500), (370, 'r, B11', 570)):
        d.andh(130, cy, 38, 26)
        d.ln((80, cy - 6), (130, cy - 6), arrow=False)
        d.ln((80, cy + 6), (130, cy + 6), arrow=False)
        d.tx(74, cy + 4, inp, anchor='end', cls='lbl')
        d.ln((168, cy), (x, cy), (x, 96))
    d.tx(320, 324, 'INC', cls='sm')
    d.tx(320, 364, 'CLA', cls='sm')
    return d.svg()


def f33():
    d = D(660, 410, 'One stage of the adder and logic circuit (bit i of AC)')
    rows = [('AND', 'AC(i) · DR(i)'), ('ADD', 'sum Sᵢ from FA'), ('DR', 'DR(i)'), ('INPR', 'INPR(i)'),
            ('COM', 'AC(i)′'), ('SHR', 'AC(i+1)'), ('SHL', 'AC(i−1)')]
    for k, (ctl, dat) in enumerate(rows):
        cy = 40 + k * 46
        d.andh(250, cy, 40, 28)
        d.ln((200, cy - 7), (250, cy - 7), arrow=False)
        d.tx(196, cy - 3, dat, anchor='end', cls='lbl')
        d.ln((225, cy + 7), (250, cy + 7), arrow=False)
        d.tx(222, cy + 13, ctl, anchor='end', cls='sm')
        d.ln((290, cy), (340, cy), (340, 150 + k * 12), (380, 150 + k * 12), arrow=False)
    orh(d, 376, 186, 56, 110)
    d.ln((432, 186), (500, 186))
    d.tx(466, 178, 'Iᵢ', cls='lbl')
    d.rect(500, 160, 110, 52, 'AC(i)|J K flip-flop', cls='fx fx-acc')
    d.lines(110, 380, 'Sᵢ = AC(i) + DR(i) + Cᵢ from a full adder;|its carry Cᵢ₊₁ goes to the next stage', cls='sm')
    d.lines(520, 300, 'Each control name (AND, ADD, …)|is an AND-gate output of the|previous figure. Only one|is 1 at a time, so the OR passes|that operation’s bit to AC(i).', cls='sm')
    return d.svg()


# =========================================================== 12. assembler
def f34():
    d = D(640, 440, 'Flowchart for the first pass of the assembler')
    cx = 300
    d.term(cx, 22, 120, 30, 'First pass')
    d.box(cx, 70, 140, 30, 'LC ← 0')
    d.box(cx, 122, 190, 34, 'Scan next line of code')
    d.ln((cx, 37), (cx, 55))
    d.ln((cx, 85), (cx, 105))
    d.ln((cx, 139), (cx, 160))
    d.dia(cx, 186, 110, 50, 'Label ?')
    d.ln((cx + 55, 186), (480, 186), (480, 214))
    d.tx(420, 180, 'yes', cls='lbl')
    d.box(480, 244, 200, 58, 'Store symbol in address-|symbol table together|with value of LC')
    d.ln((480, 273), (480, 336))
    d.ln((cx, 211), (cx, 238))
    d.tx(cx + 8, 228, 'no', anchor='start', cls='lbl')
    d.dia(cx, 262, 110, 48, 'ORG ?')
    d.ln((cx - 55, 262), (110, 262), (110, 238))
    d.tx(200, 256, 'yes', cls='lbl')
    d.box(110, 220, 100, 34, 'Set LC')
    d.ln((110, 203), (110, 122), (205, 122))
    d.ln((cx, 286), (cx, 314))
    d.tx(cx + 8, 304, 'no', anchor='start', cls='lbl')
    d.dia(cx, 338, 110, 48, 'END ?')
    d.ln((cx + 55, 338), (420, 338), (420, 354), (420, 354), arrow=False)
    d.ln((420, 354), (420, 354), arrow=False)
    d.ln((cx + 55, 338), (380, 338), (380, 354), (480, 354), (480, 354), arrow=False) if False else None
    d.box(480, 354, 140, 34, 'Increment LC')
    d.tx(370, 332, 'no', cls='lbl')
    d.ln((420, 338), (420, 354), (410, 354)) if False else None
    d.ln((cx + 55, 338), (410, 338), (410, 354), arrow=False) if False else None
    d.ln((cx, 362), (cx, 392))
    d.tx(cx + 8, 380, 'yes', anchor='start', cls='lbl')
    d.term(cx, 410, 160, 32, 'Go to second pass')
    d.ln((550, 354), (600, 354), (600, 122), (395, 122))
    return d.svg()


def f35():
    d = D(700, 620, 'Flowchart for the second pass of the assembler')
    cx = 350
    d.term(cx, 20, 130, 30, 'Second pass')
    d.box(cx, 64, 140, 30, 'LC ← 0')
    d.box(cx, 110, 190, 34, 'Scan next line of code')
    d.ln((cx, 35), (cx, 49))
    d.ln((cx, 79), (cx, 93))
    d.ln((cx, 127), (cx, 146))
    d.dia(cx, 172, 160, 56, 'Pseudo-|instruction ?')
    # pseudo branch (right)
    d.ln((cx + 80, 172), (515, 172))
    d.tx(450, 166, 'yes', cls='lbl')
    d.dia(570, 172, 110, 48, 'ORG ?')
    d.ln((570, 148), (570, 128))
    d.tx(578, 142, 'yes', anchor='start', cls='lbl')
    d.box(570, 110, 90, 34, 'Set LC')
    d.ln((525, 110), (445, 110))
    d.ln((570, 196), (570, 222))
    d.tx(578, 214, 'no', anchor='start', cls='lbl')
    d.dia(570, 246, 100, 46, 'END ?')
    d.ln((620, 246), (636, 246))
    d.term(666, 246, 56, 28, 'Done')
    d.tx(628, 240, 'yes', cls='sm')
    d.ln((570, 269), (570, 296))
    d.tx(578, 288, 'no', anchor='start', cls='lbl')
    d.box(570, 326, 150, 58, 'DEC / HEX: convert|operand to binary,|store at LC')
    # MRI branch
    d.ln((cx, 200), (cx, 224))
    d.tx(cx + 8, 214, 'no', anchor='start', cls='lbl')
    d.dia(cx, 248, 110, 46, 'MRI ?')
    d.ln((cx - 55, 248), (150, 248), (150, 268))
    d.tx(240, 242, 'yes', cls='lbl')
    d.box(150, 288, 200, 40, 'Get operation code|and set bits 2–4')
    d.ln((150, 308), (150, 326))
    d.box(150, 352, 220, 52, 'Search address-symbol table|for the binary address,|set bits 5–16')
    d.ln((150, 378), (150, 398))
    d.dia(150, 420, 70, 44, 'I ?')
    d.ln((115, 420), (90, 420), (90, 442))
    d.ln((185, 420), (210, 420), (210, 442))
    d.tx(100, 414, 'yes', cls='sm')
    d.tx(200, 414, 'no', cls='sm')
    d.box(90, 462, 100, 40, 'Set first|bit to 1')
    d.box(210, 462, 100, 40, 'Set first|bit to 0')
    d.ln((90, 482), (90, 500), (150, 500), (150, 512))
    d.ln((210, 482), (210, 500), (150, 500), arrow=False)
    d.box(150, 540, 220, 52, 'Assemble all parts of the|binary instruction and|store at LC')
    # non-MRI
    d.ln((cx, 271), (cx, 300))
    d.tx(cx + 8, 290, 'no', anchor='start', cls='lbl')
    d.dia(cx, 330, 120, 56, 'Valid|non-MRI ?')
    d.ln((cx, 358), (cx, 384))
    d.tx(cx + 8, 376, 'yes', anchor='start', cls='lbl')
    d.box(cx, 412, 140, 56, 'Store binary|equivalent of the|instruction at LC')
    d.ln((cx + 60, 330), (474, 330), (474, 384))
    d.tx(455, 324, 'no', cls='lbl')
    d.box(474, 404, 100, 40, 'Error in|line of code', cls='fx fx-dec')
    # increment LC
    d.box(cx, 560, 120, 34, 'Increment LC', cls='fx fx-acc')
    d.ln((cx, 440), (cx, 543))
    d.ln((474, 424), (474, 500), (380, 500), (380, 543))
    d.ln((570, 355), (570, 560), (410, 560))
    d.ln((260, 540), (275, 540), (275, 560), (290, 560))
    d.ln((cx, 577), (cx, 604), (20, 604), (20, 110), (255, 110))
    return d.svg()


def f36():
    d = D(560, 720, 'Flowchart for the program to multiply two positive numbers')
    cx = 210
    ys = [24, 68, 112, 156, 200, 244]
    txt = ['CTR ← −8', 'P ← 0', 'E ← 0', 'AC ← Y', 'cir EAC', 'Y ← AC']
    for i, (y, t) in enumerate(zip(ys, txt)):
        d.box(cx, y, 150, 28, t, cls='fx fx-acc' if t == 'E ← 0' else 'fx')
        if i:
            d.ln((cx, ys[i - 1] + 14), (cx, y - 14))
    d.ln((cx, 258), (cx, 272))
    d.dia(cx, 296, 90, 46, 'E ?')
    # E = 1: add the multiplicand
    d.ln((cx + 45, 296), (400, 296), (400, 326))
    d.tx(330, 290, '= 1', cls='lbl')
    d.box(400, 340, 130, 28, 'P ← P + X')
    d.ln((400, 354), (400, 380))
    d.box(400, 394, 130, 28, 'E ← 0')
    d.ln((400, 408), (400, 420), (cx, 420), arrow=False)
    # E = 0: straight down
    d.ln((cx, 319), (cx, 448))
    d.tx(cx + 8, 340, '= 0', anchor='start', cls='lbl')
    ys2 = [462, 506, 550, 594]
    txt2 = ['AC ← X', 'cil EAC', 'X ← AC', 'CTR ← CTR + 1']
    for i, (y, t) in enumerate(zip(ys2, txt2)):
        d.box(cx, y, 150, 28, t)
        if i:
            d.ln((cx, ys2[i - 1] + 14), (cx, y - 14))
    d.ln((cx, 608), (cx, 624))
    d.dia(cx, 648, 100, 46, 'CTR ?')
    d.ln((cx, 671), (cx, 686))
    d.tx(cx + 8, 682, '= 0', anchor='start', cls='lbl')
    d.term(cx, 702, 90, 26, 'Stop')
    d.ln((cx - 50, 648), (40, 648), (40, 112), (cx - 75, 112))
    d.tx(70, 640, '≠ 0', cls='lbl')
    d.tx(340, 40, 'X holds the multiplicand', anchor='start', cls='sm')
    d.tx(340, 60, 'Y holds the multiplier', anchor='start', cls='sm')
    d.tx(340, 80, 'P holds the product', anchor='start', cls='sm')
    d.tx(340, 470, 'shift X left', anchor='start', cls='sm')
    d.tx(340, 184, 'next multiplier', anchor='start', cls='sm')
    d.tx(340, 202, 'bit goes into E', anchor='start', cls='sm')
    return d.svg()
