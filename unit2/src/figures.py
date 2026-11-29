#!/usr/bin/env python3
"""SVG figure builders for the Unit 2 notes (microprogrammed control and CPU). Each fN() returns an <svg> string."""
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


# =========================================================== 1. control memory
def f1():
    d = D(680, 170, 'Microprogrammed control organization')
    xs = [110, 250, 390, 530]
    names = ['Next-address|generator|(sequencer)', 'Control|address|register (CAR)', 'Control|memory|(ROM)', 'Control|data|register']
    for x, n in zip(xs, names):
        d.box(x, 78, 112, 60, n, cls='fx fx-acc' if 'memory' in n else 'fx')
    for a, b in zip(xs, xs[1:]):
        d.ln((a + 56, 78), (b - 56, 78))
    d.ln((110, 18), (110, 48))
    d.tx(118, 26, 'External input', anchor='start', cls='lbl')
    d.ln((586, 78), (660, 78))
    d.tx(624, 70, 'Control word', cls='lbl')
    d.ln((530, 108), (530, 140), (110, 140), (110, 108))
    d.tx(320, 156, 'Next-address information', cls='lbl')
    return d.svg()


def f2():
    d = D(690, 280, 'Hardwired control and microprogrammed control')
    c = 165
    d.box(c, 28, 180, 30, 'Instruction register')
    d.box(c, 88, 160, 34, 'Instruction decoder')
    d.box(c, 170, 230, 56, 'Combinational logic|(gates, flip-flops)', cls='fx fx-acc')
    d.ln((c, 43), (c, 71))
    d.ln((c, 105), (c, 142))
    d.ln((4, 158), (50, 158))
    d.tx(4, 150, 'Timing', anchor='start', cls='sm')
    d.ln((326, 182), (280, 182))
    d.tx(326, 174, 'Flags', anchor='end', cls='sm')
    d.ln((c, 198), (c, 236))
    d.tx(c, 252, 'Control signals', cls='lbl')
    d.tx(c, 272, '(a) Hardwired control', cls='lbl')
    c = 515
    d.box(c, 28, 180, 30, 'Instruction register')
    d.box(c, 84, 140, 32, 'Mapping logic')
    d.box(c, 142, 170, 34, 'Sequencer + CAR')
    d.box(c, 204, 170, 34, 'Control memory', cls='fx fx-acc')
    d.ln((c, 43), (c, 68))
    d.ln((c, 100), (c, 125))
    d.ln((c, 159), (c, 187))
    d.ln((c - 85, 204), (405, 204), (405, 142), (c - 85, 142))
    d.tx(398, 176, 'next address', anchor='end', cls='sm')
    d.ln((676, 142), (c + 85, 142))
    d.tx(676, 134, 'Flags', anchor='end', cls='sm')
    d.ln((c, 221), (c, 240))
    d.tx(c, 254, 'Control word → control signals', cls='lbl')
    d.tx(c, 272, '(b) Microprogrammed control', cls='lbl')
    return d.svg()


# =========================================================== 2. address sequencing
def f3():
    d = D(660, 350, 'Selection of address for control memory')
    d.box(320, 18, 150, 26, 'Instruction code')
    d.box(320, 58, 110, 30, 'Mapping logic')
    d.ln((320, 31), (320, 43))
    d.box(320, 130, 200, 34, 'Multiplexers')
    d.ln((320, 73), (320, 113))
    d.box(120, 130, 80, 34, 'Branch|logic')
    d.ln((20, 130), (80, 130))
    d.tx(22, 122, 'Status bits', anchor='start', cls='sm')
    d.ln((160, 130), (220, 130))
    d.tx(190, 122, 'select', cls='sm')
    d.box(320, 200, 240, 34, 'Control address reg. (CAR)')
    d.ln((320, 147), (320, 183))
    d.ln((160, 200), (200, 200))
    d.tx(156, 204, 'Clock', anchor='end', cls='sm')
    d.box(530, 182, 120, 40, 'Subroutine|reg. (SBR)')
    d.box(520, 252, 100, 30, 'Incrementer')
    d.ln((410, 217), (410, 252), (470, 252))
    d.ln((520, 237), (520, 202))
    d.ln((570, 252), (610, 252), (610, 95), (360, 95), (360, 113))
    d.ln((520, 162), (520, 130), (420, 130))
    d.box(320, 292, 200, 34, 'Control memory', cls='fx fx-acc')
    d.ln((320, 217), (320, 275))
    d.ln((380, 309), (380, 340))
    d.tx(388, 336, 'Microoperations', anchor='start', cls='sm')
    d.ln((420, 296), (636, 296), (636, 84), (290, 84), (290, 113))
    d.tx(632, 280, 'Branch address', anchor='end', cls='sm')
    d.ln((250, 309), (250, 324), (120, 324), (120, 147))
    d.tx(186, 338, 'Select a status bit', cls='sm')
    return d.svg()


def f4():
    d = D(680, 170, 'Mapping from instruction code to microinstruction address')
    d.tx(200, 34, 'Computer instruction:', anchor='end', cls='lbl')
    cells(d, 240, 16, ['1', '0', '1', '1'], w=30, h=26)
    d.rect(360, 16, 180, 26, 'Address')
    d.tx(300, 10, 'Opcode', cls='sm')
    d.tx(200, 89, 'Mapping bits:', anchor='end', cls='lbl')
    cells(d, 210, 71, ['0', 'x', 'x', 'x', 'x', '0', '0'], w=30, h=26)
    d.tx(200, 144, 'Microinstruction address:', anchor='end', cls='lbl')
    cells(d, 210, 126, ['0', '1', '0', '1', '1', '0', '0'], w=30, h=26, hl=(1, 2, 3, 4))
    for k in range(4):
        d.ln((255 + k * 30, 42), (255 + k * 30, 71), cls='wire dash')
    d.lines(580, 110, 'opcode 1011 → address 0 1011 00|= 44: four words (44–47)|for each routine', cls='sm')
    return d.svg()


def f5():
    d = D(680, 480, 'Flowchart of the working of a microprogrammed control unit')
    cx = 200
    d.term(cx, 22, 180, 30, 'Power on / reset')
    d.box(cx, 72, 230, 34, 'CAR ← address of FETCH (64)')
    d.box(cx, 128, 230, 42, 'Read microinstruction|from control memory at CAR')
    d.box(cx, 188, 230, 42, 'Execute microoperations|of F1, F2, F3', cls='fx fx-acc')
    d.ln((cx, 37), (cx, 55))
    d.ln((cx, 89), (cx, 107))
    d.ln((cx, 149), (cx, 167))
    d.ln((cx, 209), (cx, 232))
    d.dia(cx, 258, 120, 50, 'BR field ?')
    d.ln((cx, 283), (cx, 300), arrow=False)
    d.ln((110, 300), (580, 300), arrow=False)
    d.ln((110, 300), (110, 326))
    d.ln((450, 300), (450, 344))
    d.ln((580, 300), (580, 344))
    d.tx(118, 316, '00 JMP / 01 CALL', anchor='start', cls='sm')
    d.tx(458, 316, '10 RET', anchor='start', cls='sm')
    d.tx(588, 316, '11 MAP', anchor='start', cls='sm')
    d.dia(110, 350, 140, 46, 'Status bit|(CD) = 1 ?')
    d.ln((180, 350), (215, 350))
    d.tx(196, 344, 'yes', cls='sm')
    d.box(298, 350, 176, 44, 'CAR ← AD|(CALL: SBR ← CAR + 1)')
    d.ln((110, 373), (110, 402))
    d.tx(118, 392, 'no', anchor='start', cls='sm')
    d.box(110, 418, 130, 30, 'CAR ← CAR + 1')
    d.box(450, 360, 110, 30, 'CAR ← SBR')
    d.box(580, 362, 150, 36, 'CAR ← mapped|opcode address')
    for x, y in ((110, 433), (290, 372), (450, 375), (580, 380)):
        d.ln((x, y), (x, 460), arrow=False)
    d.ln((580, 460), (20, 460), (20, 128), (85, 128))
    d.tx(300, 474, 'next clock pulse: read the microinstruction at the new CAR', cls='sm')
    return d.svg()


# =========================================================== 3. microprogram example
def f6():
    d = D(660, 345, 'Computer hardware configuration for the microprogram example')
    d.rect(20, 150, 220, 165, cls='fx-dash')
    d.tx(130, 144, 'Control unit', cls='lbl')
    d.rect(40, 170, 80, 28, 'SBR')
    d.rect(140, 170, 80, 28, 'CAR')
    d.tx(44, 166, '6', anchor='start', cls='sm')
    d.tx(116, 166, '0', anchor='end', cls='sm')
    d.tx(144, 166, '6', anchor='start', cls='sm')
    d.tx(216, 166, '0', anchor='end', cls='sm')
    d.rect(50, 230, 170, 60, 'Control memory|128 × 20', cls='fx fx-acc')
    d.ln((180, 198), (180, 230))
    d.rect(300, 18, 100, 24, 'MUX')
    d.tx(296, 34, 'PC, DR →', anchor='end', cls='sm')
    _reg(d, 300, 60, 100, 'AR', 10)
    d.ln((350, 42), (350, 60))
    _reg(d, 300, 112, 100, 'PC', 10)
    d.ln((300, 74), (282, 74), (282, 126), (300, 126))
    d.rect(450, 40, 180, 80, 'Memory|2048 × 16')
    d.ln((400, 74), (450, 74))
    d.tx(425, 68, 'address', cls='sm')
    d.rect(300, 170, 100, 24, 'MUX')
    d.ln((540, 120), (540, 152), (370, 152), (370, 170))
    d.tx(548, 140, 'memory data', anchor='start', cls='sm')
    _reg(d, 300, 212, 100, 'DR', 15)
    d.ln((350, 194), (350, 212))
    d.ln((400, 226), (420, 226), (420, 104), (450, 104))
    d.tx(424, 190, 'write data', anchor='start', cls='sm')
    d.rect(450, 196, 180, 50, 'Arithmetic logic|and shift unit', cls='fx fx-mut')
    d.ln((400, 236), (450, 236))
    _reg(d, 450, 280, 180, 'AC', 15, cls='fx fx-acc')
    d.ln((540, 246), (540, 280))
    d.ln((630, 294), (648, 294), (648, 210), (630, 210))
    d.ln((450, 294), (285, 294), (285, 182), (300, 182))
    d.tx(330, 336, 'AR loads from PC or DR; DR loads from memory, AC or PC; PC loads from AR', cls='sm')
    return d.svg()


def _reg(d, x, y, w, name, hi, h=28, cls='fx'):
    d.rect(x, y, w, h, name, cls=cls)
    d.tx(x + 3, y - 4, str(hi), anchor='start', cls='sm')
    d.tx(x + w - 3, y - 4, '0', anchor='end', cls='sm')


def f7():
    d = D(640, 190, 'Instruction format and 20-bit microinstruction format of the example computer')
    field(d, 40, 34, [('I', 40, '15'), ('Opcode', 120, ('14', '11')), ('Address', 340, ('10', '0'))], h=30)
    d.tx(40, 82, '(a) Computer instruction: 16 bits, 4-bit opcode (16 instructions), 11-bit address (2048 words)', anchor='start', cls='lbl')
    field(d, 40, 118, [('F1', 70, '3'), ('F2', 70, '3'), ('F3', 70, '3'), ('CD', 60, '2'), ('BR', 60, '2'), ('AD', 170, '7')], h=30)
    d.tx(40, 168, '(b) Microinstruction: F1–F3 microoperations, CD condition, BR branch type, AD branch address (128 words)', anchor='start', cls='lbl')
    return d.svg()


# =========================================================== 4. design of control unit
def f8():
    d = D(680, 310, 'Decoding of microoperation fields')
    for x, nm in ((60, 'F1'), (250, 'F2'), (440, 'F3')):
        d.rect(x, 40, 160, 40, '3 × 8 decoder')
        d.ln((x + 80, 12), (x + 80, 40))
        d.tx(x + 88, 22, nm, anchor='start', cls='b')
        for k in range(8):
            px = x + 10 + k * 20
            d.ln((px, 80), (px, 86), arrow=False)
            d.tx(px, 77, str(7 - k), cls='sm')
    # F1 pins: 6 -> 90, 5 -> 110, 4 -> 130, 1 -> 190 ; F2 pin 3 -> 340
    d.ln((90, 86), (90, 120), arrow=False)
    d.ln((110, 86), (110, 120), arrow=False)
    ordown(d, 100, 120, 24, 26)
    d.ln((100, 146), (100, 160), (30, 160), (30, 269), (60, 269))
    d.tx(36, 210, 'Load AR', anchor='start', cls='sm')
    d.dot(110, 112)
    d.ln((110, 112), (165, 112), (165, 200))
    d.tx(170, 150, 'select', anchor='start', cls='sm')
    d.rect(60, 200, 120, 28, 'MUX')
    d.ln((80, 182), (80, 200))
    d.tx(80, 178, 'PC', cls='sm')
    d.ln((125, 182), (125, 200))
    d.tx(125, 178, 'DR(0–10)', cls='sm')
    d.ln((120, 228), (120, 255))
    d.rect(60, 255, 120, 28, 'AR')
    d.tx(186, 273, 'clock', anchor='start', cls='sm')
    d.tx(86, 104, '6, 5', anchor='end', cls='sm')
    d.ln((130, 86), (130, 104), (420, 104), (420, 200))
    d.ln((190, 86), (190, 92), (500, 92), (500, 200))
    d.ln((340, 86), (340, 180), (580, 180), (580, 200))
    d.rect(390, 200, 250, 46, 'Arithmetic logic|shift unit', cls='fx fx-mut')
    for x, t in ((420, 'DRTAC'), (500, 'ADD'), (580, 'AND')):
        d.tx(x + 4, 192, t, anchor='start', cls='sm')
    d.rect(425, 276, 180, 26, 'AC', cls='fx fx-acc')
    d.ln((515, 246), (515, 276))
    return d.svg()


def f9():
    d = D(660, 370, 'Microprogram sequencer for a control memory')
    d.rect(220, 92, 230, 34, 'MUX 1')
    for x, k in ((250, '3'), (300, '2'), (360, '1'), (420, '0')):
        d.tx(x, 104, k, cls='sm')
    d.ln((250, 16), (250, 92))
    d.tx(258, 22, 'External (MAP)', anchor='start', cls='sm')
    d.rect(270, 30, 60, 26, 'SBR')
    d.ln((300, 56), (300, 92))
    d.rect(220, 162, 230, 30, 'CAR')
    d.ln((335, 126), (335, 162))
    d.ln((180, 177), (220, 177))
    d.tx(176, 181, 'Clock', anchor='end', cls='sm')
    d.rect(490, 162, 110, 30, 'Incrementer')
    d.ln((450, 177), (490, 177))
    d.ln((545, 162), (545, 74), (420, 74), (420, 92))
    d.dot(470, 74)
    d.ln((470, 74), (470, 43), (330, 43))
    d.rect(220, 230, 230, 34, 'Control memory', cls='fx fx-acc')
    d.ln((335, 192), (335, 230))
    field(d, 200, 264, [('Micro-ops', 110, ''), ('CD', 50, ''), ('BR', 50, ''), ('AD', 70, '')], h=26)
    d.ln((255, 290), (255, 314))
    d.tx(250, 314, 'to processor', anchor='end', cls='sm')
    d.ln((445, 290), (445, 304), (636, 304), (636, 64), (360, 64), (360, 92))
    d.tx(630, 290, 'AD (branch address)', anchor='end', cls='sm')
    d.rect(60, 80, 100, 60, 'Input|logic')
    d.ln((160, 100), (220, 100))
    d.tx(190, 96, 'S1', cls='sm')
    d.ln((160, 116), (220, 116))
    d.tx(190, 112 + 16, 'S0', cls='sm')
    d.ln((110, 80), (110, 43), (270, 43))
    d.tx(116, 56, 'L (load SBR)', anchor='start', cls='sm')
    d.rect(60, 220, 80, 70, 'MUX 2|(test)')
    for i, t in enumerate(('1', 'I', 'S', 'Z')):
        y = 232 + i * 15
        d.ln((30, y), (60, y))
        d.tx(26, y + 4, t, anchor='end', cls='sm')
    d.ln((100, 220), (100, 140))
    d.tx(106, 186, 'T', anchor='start', cls='lbl')
    d.ln((335, 290), (335, 330), (110, 330), (110, 290))
    d.tx(220, 324, 'CD selects a status bit', cls='sm')
    d.ln((385, 290), (385, 350), (40, 350), (40, 104), (60, 104))
    d.tx(44, 120, 'I1 I0', anchor='start', cls='sm')
    d.tx(220, 364, 'BR field = I1 I0', cls='sm')
    return d.svg()


# =========================================================== 5. CPU and general registers
def f10():
    d = D(680, 345, 'Register set with common ALU, and the 14-bit control word')
    xs = [60 + k * 82 for k in range(7)]
    d.ln((20, 30), (634, 30), arrow=False)
    for k, x in enumerate(xs):
        d.rect(x, 50, 70, 30, f'R{k + 1}')
        d.ln((x + 35, 30), (x + 35, 50))
        d.ln((x + 35 + 20, 80), (x + 35 + 20, 100), arrow=False)
    d.ln((75, 100), (642, 100), arrow=False)
    d.ln((672, 100), (642, 100))
    d.tx(664, 104, 'Input', anchor='start', cls='sm') if False else None
    d.ln((270, 100), (270, 140))
    d.ln((450, 100), (450, 140))
    d.rect(220, 140, 100, 36, 'MUX A')
    d.rect(400, 140, 100, 36, 'MUX B')
    d.ln((176, 158), (220, 158))
    d.tx(198, 150, 'SELA', cls='lbl')
    d.ln((544, 158), (500, 158))
    d.tx(548, 162, 'SELB', anchor='start', cls='lbl')
    d.ln((270, 176), (270, 220))
    d.tx(276, 202, 'A bus', anchor='start', cls='sm')
    d.ln((450, 176), (450, 220))
    d.tx(456, 202, 'B bus', anchor='start', cls='sm')
    d.rect(230, 220, 260, 40, 'Arithmetic logic unit (ALU)', cls='fx fx-mut')
    d.ln((544, 240), (490, 240))
    d.tx(548, 244, 'OPR', anchor='start', cls='lbl')
    d.ln((360, 260), (360, 290), (20, 290), (20, 30), arrow=False)
    d.ln((20, 30), (40, 30))
    d.ln((360, 290), (360, 322))
    d.tx(368, 318, 'Output', anchor='start', cls='sm')
    d.rect(40, 150, 110, 50, '3 × 8|decoder')
    d.ln((95, 232), (95, 200))
    d.tx(103, 228, 'SELD', anchor='start', cls='lbl')
    d.ln((75, 150), (75, 84))
    d.tx(80, 128, 'Load (7 lines)', anchor='start', cls='sm')
    d.tx(560, 26, 'Clock to every register', anchor='start', cls='sm') if False else None
    d.tx(650, 92, 'Input', cls='sm')
    field(d, 420, 300, [('SELA', 55, '3'), ('SELB', 55, '3'), ('SELD', 55, '3'), ('OPR', 80, '5')], h=26)
    return d.svg()


# =========================================================== 6. stack
def f11():
    d = D(560, 320, 'Block diagram of a 64-word register stack')
    rows = [('63', ''), (None, None), ('4', ''), ('3', 'C'), ('2', 'B'), ('1', 'A'), ('0', '')]
    y = 30
    for a, v in rows:
        if a is None:
            d.tx(260, y + 18, '⋮', cls='lbl')
            y += 30
            continue
        d.rect(200, y, 120, 30, v, cls='fx fx-hl' if v == 'C' else 'fx')
        d.tx(330, y + 19, a, anchor='start', cls='lbl')
        y += 30
    d.tx(370, 20, 'Address', cls='sm')
    d.ln((130, 135), (198, 135))
    d.rect(60, 120, 70, 30, 'SP = 3', cls='fx fx-acc')
    d.rect(420, 40, 60, 26, 'FULL', cls='fx fx-mut')
    d.rect(490, 40, 60, 26, 'EMTY', cls='fx fx-mut')
    d.rect(200, 270, 120, 30, 'DR')
    d.ln((240, 240), (240, 268), both=True)
    d.tx(250, 258, 'data in / out', anchor='start', cls='sm')
    d.lines(470, 160, 'SP has 6 bits (2⁶ = 64)|SP points at the top item|A, B, C pushed in order', cls='sm')
    return d.svg()


def f12():
    d = D(600, 400, 'Computer memory with program, data and stack segments')
    d.rect(230, 20, 160, 70, 'Program|(instructions)')
    d.rect(230, 90, 160, 70, 'Data|(operands)')
    d.rect(230, 160, 160, 60, 'Stack', cls='fx fx-mut')
    for i, (a, v) in enumerate((('3997', ''), ('3998', 'top item'), ('3999', 'item'), ('4000', 'first item'))):
        y = 220 + i * 28
        d.rect(230, y, 160, 28, v, cls='fx fx-hl' if v == 'top item' else 'fx')
        d.tx(400, y + 18, a, anchor='start', cls='lbl')
    d.tx(400, 26, '1000', anchor='start', cls='lbl')
    d.tx(400, 96, '2000', anchor='start', cls='lbl')
    d.tx(400, 166, '3000', anchor='start', cls='lbl')
    d.tx(400, 350, '4001', anchor='start', cls='lbl')
    d.rect(60, 30, 70, 28, 'PC', cls='fx fx-acc')
    d.ln((130, 44), (228, 44))
    d.rect(60, 100, 70, 28, 'AR', cls='fx fx-acc')
    d.ln((130, 114), (228, 114))
    d.rect(60, 248, 70, 28, 'SP', cls='fx fx-acc')
    d.ln((130, 262), (228, 262))
    d.rect(230, 360, 160, 28, 'DR')
    d.ln((310, 332), (310, 358), both=True)
    d.lines(510, 230, 'Stack grows towards|lower addresses:|PUSH: SP ← SP − 1|then M[SP] ← DR', cls='sm')
    d.lines(510, 310, 'POP: DR ← M[SP]|then SP ← SP + 1', cls='sm')
    return d.svg()


def _rpn(tokens):
    st, out = [], []
    for t in tokens:
        if t in '+-*/':
            b, a = st.pop(), st.pop()
            st.append({'+': a + b, '-': a - b, '*': a * b, '/': a // b}[t])
        else:
            st.append(int(t))
        out.append(list(st))
    return out


def rpn_fig(tokens, aria):
    states = _rpn(tokens)
    depth = max(len(s) for s in states)
    W, cw, ch = 62, 46, 26
    w = 40 + W * len(tokens)
    top = 20
    h = top + depth * ch + 70
    d = D(w, h, aria)
    base = top + depth * ch
    for i, (t, s) in enumerate(zip(tokens, states)):
        x = 30 + i * W
        for j, v in enumerate(s):
            y = base - (j + 1) * ch
            d.o.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" class="{"fx fx-hl" if j == len(s) - 1 else "fx"}"/>')
            d.tx(x + cw / 2, y + ch / 2 + 4.5, str(v))
        d.ln((x - 2, base), (x + cw + 2, base), arrow=False)
        op = t in '+-*/'
        d.tx(x + cw / 2, base + 22, {'*': '×'}.get(t, t), cls='b' if op else '')
        d.tx(x + cw / 2, base + 40, 'operate' if op else 'push', cls='sm')
    return d.svg()


def f13():
    return rpn_fig(['3', '4', '*', '5', '6', '*', '+'], 'Stack operations to evaluate 3*4 + 5*6')


def f14():
    return rpn_fig(['3', '5', '*', '4', '2', '*', '+'], 'Stack operations to evaluate (3*5) + (4*2)')


def f15():
    return rpn_fig(['3', '4', '+', '2', '6', '+', '10', '*', '8', '+', '*'], 'Stack operations to evaluate (3+4)[10(2+6)+8]')


# =========================================================== 8. addressing modes
def f16():
    d = D(660, 330, 'Instruction format with mode field, and the numerical example for addressing modes')
    field(d, 30, 30, [('Opcode', 90, ''), ('Mode', 70, ''), ('Address', 150, '')], h=30)
    d.tx(175, 80, '(a) Instruction format with mode field', cls='lbl')
    regs = [('PC = 200', 120), ('R1 = 400', 165), ('XR = 100', 210), ('AC', 255)]
    for t, y in regs:
        d.rect(60, y, 110, 28, t, cls='fx fx-acc')
    mem = [('200', 'Load to AC, mode'), ('201', 'Address = 500'), ('202', 'Next instruction'), (None, None),
           ('399', '450'), ('400', '700'), (None, None), ('500', '800'), (None, None), ('600', '900'), (None, None),
           ('702', '325'), (None, None), ('800', '300')]
    y = 20
    for a, v in mem:
        if a is None:
            y += 8
            continue
        d.rect(420, y, 170, 21, v, cls='fx fx-mut' if a in ('200', '201') else 'fx')
        d.tx(412, y + 15, a, anchor='end', cls='lbl')
        y += 21
    d.tx(505, 14, 'Memory', cls='lbl')
    d.tx(175, 312, '(b) Numerical example (memory on the right)', cls='lbl')
    return d.svg()


# =========================================================== 9. program control
def f17():
    d = D(600, 230, 'Status register bits from an 8-bit ALU')
    d.rect(150, 40, 300, 50, '8-bit ALU', cls='fx fx-mut')
    d.ln((230, 10), (230, 40))
    d.tx(238, 20, 'A', anchor='start', cls='lbl')
    d.ln((370, 10), (370, 40))
    d.tx(378, 20, 'B', anchor='start', cls='lbl')
    d.ln((300, 90), (300, 200))
    d.tx(308, 196, 'Output F (F7…F0)', anchor='start', cls='sm')
    for x, t, s in ((90, 'C', 'C = C8 (carry out)'), (210, 'S', 'S = F7 (sign)'), (390, 'Z', 'Z = 1 if F = 0'), (510, 'V', 'V = C7 ⊕ C8')):
        d.rect(x - 20, 130, 40, 30, t, cls='fx fx-acc')
        d.tx(x, 178, s, cls='sm')
    d.ln((160, 90), (160, 112), (90, 112), (90, 130))
    d.ln((260, 90), (260, 112), (210, 112), (210, 130))
    d.ln((340, 90), (340, 112), (390, 112), (390, 130))
    d.ln((440, 90), (440, 112), (510, 112), (510, 130))
    return d.svg()
