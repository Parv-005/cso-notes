#!/usr/bin/env python3
"""SVG figure builders for the Unit 4 notes (I/O organization). Each fN() returns an <svg> string."""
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


# =========================================================== 1. I/O interface
def f1():
    d = D(670, 250, 'Connection of I/O bus to input-output devices')
    d.box(75, 55, 110, 60, 'Processor')
    for y, t in ((40, 'Data'), (55, 'Address'), (70, 'Control')):
        d.ln((130, y), (590, y), arrow=False)
        d.tx(598, y + 4, t, anchor='start', cls='lbl')
    d.tx(360, 28, 'I/O bus', cls='sec')
    devs = ['Keyboard|and display|terminal', 'Printer', 'Magnetic|disk', 'Magnetic|tape']
    for i, t in enumerate(devs):
        cx = 205 + i * 115
        for y in (40, 55, 70):
            d.dot(cx, y)
        d.ln((cx, 40), (cx, 118), both=True)
        d.box(cx, 135, 92, 34, 'Interface')
        d.ln((cx, 152), (cx, 180), both=True)
        d.box(cx, 208, 104, 56, t)
    return d.svg()


def f2():
    d = D(660, 300, 'Example of an I/O interface unit with two ports, control and status registers')
    d.ln((20, 52), (140, 52), both=True)
    d.tx(20, 40, 'Bidirectional data bus', anchor='start', cls='lbl')
    d.rect(140, 30, 90, 44, 'Bus|buffers')
    d.ln((230, 52), (290, 52), both=True)
    d.ln((290, 30), (290, 280), arrow=False)
    d.tx(298, 290, 'Internal bus', anchor='start', cls='lbl')
    d.rect(140, 145, 90, 115, 'Timing|and|control')
    for i, (lab, pin) in enumerate((('Chip select', 'CS'), ('Register select', 'RS1'), ('Register select', 'RS0'),
                                    ('I/O read', 'RD'), ('I/O write', 'WR'))):
        y = 162 + i * 20
        d.ln((20, y), (140, y))
        d.tx(22, y - 4, lab, anchor='start', cls='sm')
        d.tx(110, y - 4, pin, anchor='middle', cls='lbl')
    d.ln((230, 202), (290, 202), both=True)
    regs = [(35, 'Port A register', 'I/O data', 'both'), (90, 'Port B register', 'I/O data', 'both'),
            (160, 'Control register', 'Control', 'out'), (225, 'Status register', 'Status', 'in')]
    for y, t, o, dirn in regs:
        d.ln((290, y + 17), (340, y + 17), both=True)
        d.rect(340, y, 130, 34, t)
        if dirn == 'in':
            d.ln((570, y + 17), (470, y + 17))
        else:
            d.ln((470, y + 17), (570, y + 17), both=(dirn == 'both'))
        d.tx(520, y + 11, o, cls='lbl')
    d.lines(615, 140, 'To I/O|device', cls='lbl')
    d.tx(60, 290, 'To CPU', cls='lbl')
    return d.svg()


def f24():
    d = D(600, 250, 'Address spaces in isolated I/O and memory-mapped I/O')
    d.tx(150, 20, 'Isolated I/O', cls='sec')
    d.tx(450, 20, 'Memory-mapped I/O', cls='sec')
    d.rect(60, 35, 90, 190, 'Memory|address|space', cls='fx fx-acc')
    d.tx(55, 45, '0', anchor='end', cls='lbl')
    d.tx(55, 225, 'max', anchor='end', cls='lbl')
    d.rect(180, 35, 80, 70, 'I/O|address|space', cls='fx fx-good')
    d.tx(220, 122, 'separate space,', cls='lbl')
    d.tx(220, 137, 'own IN/OUT instr.,', cls='lbl')
    d.tx(220, 152, 'I/O RD / I/O WR lines', cls='lbl')
    d.rect(400, 35, 100, 150, 'Memory|words', cls='fx fx-acc')
    d.rect(400, 185, 100, 40, 'Interface|registers', cls='fx fx-good')
    d.tx(395, 45, '0', anchor='end', cls='lbl')
    d.tx(395, 225, 'max', anchor='end', cls='lbl')
    d.tx(510, 200, 'part of the one', anchor='start', cls='lbl')
    d.tx(510, 215, 'address space', anchor='start', cls='lbl')
    d.tx(450, 243, 'same LOAD/STORE, same RD/WR lines', cls='lbl')
    return d.svg()


# =========================================================== 2. asynchronous transfer
def _two_units(d, mid_lines, x0=30):
    d.rect(x0, 18, 110, 70, 'Source|unit')
    d.rect(x0 + 300, 18, 120, 70, 'Destination|unit')
    for y, t, rev in mid_lines:
        if rev:
            d.ln((x0 + 300, y), (x0 + 110, y))
        else:
            d.ln((x0 + 110, y), (x0 + 300, y))
        d.tx(x0 + 205, y - 5, t, cls='lbl')


def f3():
    d = D(470, 230, 'Source-initiated strobe: block diagram and timing diagram')
    _two_units(d, [(38, 'Data bus', False), (70, 'Strobe', False)])
    d.tx(20, 115, '(b) Timing', anchor='start', cls='sec')
    d.bus('Data', 160, 110, 450, 150, 400)
    d.sig('Strobe', 210, 110, 450, [190, 350], nums=[(190, '①'), (350, '②')])
    d.vgrid(190, 130, 215)
    d.vgrid(350, 130, 215)
    return d.svg()


def f4():
    d = D(470, 230, 'Destination-initiated strobe: block diagram and timing diagram')
    _two_units(d, [(38, 'Data bus', False), (70, 'Strobe', True)])
    d.tx(20, 115, '(b) Timing', anchor='start', cls='sec')
    d.bus('Data', 160, 110, 450, 200, 410)
    d.sig('Strobe', 210, 110, 450, [160, 360], nums=[(160, '①'), (360, '②')])
    d.vgrid(160, 130, 215)
    d.vgrid(360, 130, 215)
    return d.svg()


def f5():
    d = D(480, 290, 'Source-initiated transfer using handshaking: block and timing diagrams')
    _two_units(d, [(32, 'Data bus', False), (56, 'Data valid', False), (80, 'Data accepted', True)])
    d.tx(20, 118, '(b) Timing', anchor='start', cls='sec')
    d.bus('Data bus', 160, 130, 460, 160, 340)
    d.sig('Data valid', 215, 130, 460, [180, 320], nums=[(180, '①'), (320, '③')])
    d.sig('Data accepted', 270, 130, 460, [240, 390], nums=[(240, '②'), (390, '④')])
    for x in (180, 240, 320, 390):
        d.vgrid(x, 130, 275)
    return d.svg()


def f6():
    d = D(480, 290, 'Destination-initiated transfer using handshaking: block and timing diagrams')
    _two_units(d, [(32, 'Data bus', False), (56, 'Data valid', False), (80, 'Ready for data', True)])
    d.tx(20, 118, '(b) Timing', anchor='start', cls='sec')
    d.sig('Ready for data', 160, 130, 460, [170, 330], nums=[(170, '①'), (330, '③')])
    d.sig('Data valid', 215, 130, 460, [240, 400], nums=[(240, '②'), (400, '④')])
    d.bus('Data bus', 270, 130, 460, 225, 410)
    for x in (170, 240, 330, 400):
        d.vgrid(x, 130, 275)
    return d.svg()


def f7():
    d = D(640, 150, 'Asynchronous serial transmission of one character: start bit, 8 character bits, stop bits')
    bits = [1, 1, 0, 0, 0, 1, 0, 1]
    w, x0, yh, yl = 44, 80, 50, 80
    lv = [0] + bits + [1, 1]
    pts, cur = [(20, yh)], 1
    for i, v in enumerate(lv):
        x = x0 + i * w
        if v != cur:
            pts += [(x, yh if cur else yl), (x, yh if v else yl)]
            cur = v
    pts.append((x0 + len(lv) * w + 40, yh))
    d.o.append('<polyline class="wave" points="' + ' '.join(f'{a},{b}' for a, b in pts) + '"/>')
    for k in range(len(lv) + 1):
        d.vgrid(x0 + k * w, 35, 92)
    d.tx(50, 40, 'idle = 1', cls='lbl')
    for i, v in enumerate(lv):
        d.tx(x0 + i * w + w / 2, 42, str(v), cls='w')
    d.tx(x0 + len(lv) * w + 22, 40, 'idle', cls='lbl')
    d.tx(x0 + w / 2, 112, 'Start bit', cls='lbl')
    d.tx(x0 + w / 2, 126, '(always 0)', cls='sm')
    d.ln((x0 + w + 3, 104), (x0 + 9 * w - 3, 104), both=True)
    d.tx(x0 + 5 * w, 120, 'Character bits (8)', cls='lbl')
    d.tx(x0 + 10 * w, 112, 'Stop bits', cls='lbl')
    d.tx(x0 + 10 * w, 126, '(1 for at least one bit time)', cls='sm')
    return d.svg()


def f8():
    d = D(690, 310, 'Block diagram of a typical asynchronous communication interface (UART)')
    d.ln((15, 50), (110, 50), both=True)
    d.tx(15, 20, 'Bidirectional', anchor='start', cls='lbl')
    d.tx(15, 38, 'data bus', anchor='start', cls='lbl')
    d.rect(110, 28, 80, 44, 'Bus|buffers')
    d.ln((190, 50), (230, 50), both=True)
    d.ln((230, 22), (230, 290), arrow=False)
    d.tx(236, 300, 'Internal bus', anchor='start', cls='lbl')
    d.rect(110, 150, 80, 110, 'Timing|and|control')
    for i, (lab, pin) in enumerate((('Chip select', 'CS'), ('Register select', 'RS'), ('I/O read', 'RD'), ('I/O write', 'WR'))):
        y = 172 + i * 22
        d.ln((15, y), (110, y))
        d.tx(17, y - 4, lab, anchor='start', cls='sm')
        d.tx(92, y - 4, pin, cls='sm')
    d.ln((190, 205), (230, 205))
    regs = [(25, 'Transmitter|register', 'both'), (95, 'Control|register', 'in'), (165, 'Status|register', 'out'),
            (235, 'Receiver|register', 'out')]
    for y, t, dirn in regs:
        cy = y + 20
        if dirn == 'out':
            d.ln((270, cy), (230, cy))
        else:
            d.ln((230, cy), (270, cy))
        d.rect(270, y, 110, 40, t)
    d.rect(430, 25, 100, 40, 'Shift|register')
    d.ln((380, 45), (430, 45))
    d.ln((530, 45), (640, 45))
    d.tx(645, 49, 'Transmit', anchor='start', cls='lbl')
    d.tx(645, 63, 'data', anchor='start', cls='lbl')
    d.rect(425, 88, 110, 54, 'Transmitter|control|and clock')
    d.ln((480, 88), (480, 65))
    d.ln((640, 115), (535, 115))
    d.tx(645, 112, 'Transmitter', anchor='start', cls='lbl')
    d.tx(645, 126, 'clock', anchor='start', cls='lbl')
    d.rect(425, 160, 110, 54, 'Receiver|control|and clock')
    d.ln((480, 214), (480, 235))
    d.ln((640, 188), (535, 188))
    d.tx(645, 185, 'Receiver', anchor='start', cls='lbl')
    d.tx(645, 199, 'clock', anchor='start', cls='lbl')
    d.rect(430, 235, 100, 40, 'Shift|register')
    d.ln((430, 255), (380, 255))
    d.ln((640, 255), (530, 255))
    d.tx(645, 252, 'Receive', anchor='start', cls='lbl')
    d.tx(645, 266, 'data', anchor='start', cls='lbl')
    return d.svg()


def f9():
    d = D(820, 395, 'Circuit diagram of a 4 x 4 FIFO buffer')
    cxs = [120, 270, 420, 570]
    # registers + data path
    d.ln((20, 65), (75, 65))
    d.tx(22, 57, 'Data input', anchor='start', cls='lbl')
    for i, cx in enumerate(cxs):
        d.tx(cx, 30, f'R{i + 1}', cls='b')
        d.rect(cx - 45, 40, 90, 50, '4-bit|register')
        if i < 3:
            d.ln((cx + 45, 65), (cxs[i + 1] - 45, 65))
    d.ln((615, 65), (730, 65))
    d.tx(736, 69, 'Data output', anchor='start', cls='lbl')
    for i, cx in enumerate(cxs):
        n = i + 1
        # gate (3 inputs for the last one)
        d.andu(cx, 161, w=40 if n == 4 else 36)
        d.ln((cx, 125), (cx, 90))
        d.tx(cx + 5, 104, 'clock', anchor='start', cls='sm')
        d.dot(cx, 112)
        # flip-flop
        d.ff(cx - 28, 250, 70, 60, f'F{n}', right=(f'F{n}', f"F{n}'"))
        # set wire (and reset of the previous flip-flop)
        bottom = 265 if n == 1 else (328 if n % 2 == 0 else 342)
        d.ln((cx, 112), (cx - 48, 112), (cx - 48, bottom), arrow=False)
        d.ln((cx - 48, 265), (cx - 28, 265))
        if n > 1:
            d.dot(cx - 48, 265)
            px = cxs[i - 1]
            d.ln((cx - 48, bottom), (px - 38, bottom), (px - 38, 295), (px - 28, 295))
        # F(n)' back to its own gate
        mid_in = cx if n == 4 else cx + 8
        d.ln((cx + 42, 295), (cx + 52, 295), (cx + 52, 192), (mid_in, 192), (mid_in, 161))
        # F(n) forward to next gate
        if n < 4:
            nx = cxs[i + 1]
            d.ln((cx + 42, 265), (cx + 64, 265), (cx + 64, 202), (nx - 8 if n < 3 else nx - 12, 202),
                 (nx - 8 if n < 3 else nx - 12, 161))
    # gate 1: insert
    d.ln((20, 180), (cxs[0] - 8, 180), (cxs[0] - 8, 161))
    d.tx(22, 174, 'Insert', anchor='start', cls='lbl')
    # input ready = F1'
    d.ln((cxs[0] + 52, 295), (cxs[0] + 52, 365), (20, 365))
    d.dot(cxs[0] + 52, 295)
    d.tx(22, 359, 'Input ready', anchor='start', cls='lbl')
    # output ready = F4
    d.ln((cxs[3] + 42, 265), (730, 265))
    d.tx(736, 269, 'Output ready', anchor='start', cls='lbl')
    # delete: resets F4, and (inverted) blocks gate 4
    cx4 = cxs[3]
    d.ln((730, 350), (cx4 - 38, 350), (cx4 - 38, 295), (cx4 - 28, 295))
    d.tx(736, 354, 'Delete', anchor='start', cls='lbl')
    d.dot(cx4 + 95, 350)
    d.ln((cx4 + 95, 350), (cx4 + 95, 238), arrow=False)
    d.inv_up(cx4 + 95, 238)
    d.ln((cx4 + 95, 214), (cx4 + 95, 182), (cx4 + 12, 182), (cx4 + 12, 161))
    d.tx(cx4 + 101, 236, "Delete'", anchor='start', cls='sm')
    d.tx(370, 388, 'Master clear (not drawn) resets F1–F4 at the start.', cls='lbl')
    return d.svg()


# =========================================================== 3. modes of transfer
def f10():
    d = D(640, 200, 'Data transfer from an I/O device to the CPU through an interface (programmed I/O)')
    d.rect(20, 30, 80, 140, 'CPU')
    for i, t in enumerate(('Data bus', 'Address bus', 'I/O read', 'I/O write')):
        y = 50 + i * 32
        d.ln((100, y), (240, y), both=(i == 0))
        d.tx(170, y - 5, t, cls='lbl')
    d.rect(240, 25, 170, 150, cls='fx fx-mut')
    d.tx(325, 42, 'Interface', cls='lbl')
    d.rect(265, 55, 120, 36, 'Data register')
    d.rect(265, 115, 92, 36, 'Status|register')
    d.rect(357, 115, 28, 36, 'F')
    d.tx(325, 168, 'F = flag bit', cls='sm')
    d.ln((540, 73), (385, 73))
    d.tx(462, 67, 'I/O bus (data)', cls='lbl')
    d.ln((540, 112), (410, 112))
    d.tx(475, 106, 'Data valid', cls='lbl')
    d.ln((410, 145), (540, 145))
    d.tx(475, 139, 'Data accepted', cls='lbl')
    d.rect(540, 55, 80, 110, 'I/O|device')
    return d.svg()


def f11():
    d = D(460, 470, 'Flowchart for CPU program to input data by programmed I/O')
    d.box(200, 35, 190, 36, 'Read status register')
    d.ln((200, 53), (200, 78))
    d.box(200, 95, 150, 34, 'Check flag bit')
    d.ln((200, 112), (200, 135))
    d.dia(200, 165, 110, 58, 'Flag')
    d.ln((145, 165), (60, 165), (60, 35), (105, 35))
    d.tx(100, 158, '= 0', cls='lbl')
    d.tx(54, 100, 'busy-wait', anchor='end', cls='sm')
    d.ln((200, 194), (200, 222))
    d.tx(210, 212, '= 1', anchor='start', cls='lbl')
    d.box(200, 240, 190, 36, 'Read data register')
    d.ln((200, 258), (200, 285))
    d.box(200, 303, 210, 36, 'Transfer data to memory')
    d.ln((200, 321), (200, 345))
    d.dia(200, 377, 150, 62, 'Operation|complete?')
    d.ln((275, 377), (400, 377), (400, 35), (295, 35))
    d.tx(290, 370, 'no', anchor='start', cls='lbl')
    d.ln((200, 408), (200, 428))
    d.tx(210, 422, 'yes', anchor='start', cls='lbl')
    d.term(200, 448, 220, 34, 'Continue with program')
    return d.svg()


# =========================================================== 4. interrupts
def f12():
    d = D(560, 375, 'Instruction cycle with interrupt check and interrupt cycle')
    d.term(160, 30, 160, 34, 'Start / next instr.')
    d.ln((160, 47), (160, 75))
    d.box(160, 95, 200, 40, 'Fetch and decode|instruction')
    d.ln((160, 115), (160, 140))
    d.box(160, 158, 200, 36, 'Execute instruction')
    d.ln((160, 176), (160, 205))
    d.dia(160, 245, 200, 78, 'IEN = 1 and|interrupt (IST) = 1?')
    d.ln((60, 245), (25, 245), (25, 95), (60, 95))
    d.tx(48, 238, 'no', cls='lbl')
    d.ln((260, 245), (320, 245))
    d.tx(283, 238, 'yes', cls='lbl')
    d.rect(320, 175, 225, 140, cls='fx fx-acc')
    d.tx(432, 194, 'Interrupt cycle (hardware)', cls='sec')
    for i, t in enumerate(('SP ← SP − 1', 'M[SP] ← PC', 'INTACK ← 1', 'PC ← VAD', 'IEN ← 0')):
        d.tx(345, 218 + i * 19, t, anchor='start')
    for i, t in enumerate(('push return address', '', 'device puts VAD on bus', 'jump to ISR', 'no nested interrupt yet')):
        if t:
            d.tx(460, 218 + i * 19, t, anchor='start', cls='sm')
    d.ln((432, 315), (432, 345), (300, 345), (300, 95), (260, 95))
    d.tx(366, 362, 'then fetch the first instruction of the service routine', cls='sm')
    return d.svg()


def f13():
    d = D(640, 225, 'Daisy-chain priority interrupt with three devices')
    d.ln((20, 25), (620, 25), arrow=False)
    d.tx(620, 17, 'Processor data bus', anchor='end', cls='lbl')
    xs = [40, 190, 340]
    for i, x in enumerate(xs):
        d.ln((x + 60, 70), (x + 60, 25))
        d.tx(x + 66, 50, f'VAD {i + 1}', anchor='start', cls='lbl')
        d.rect(x, 70, 120, 60)
        d.tx(x + 60, 95, f'Device {i + 1}')
        d.tx(x + 16, 124, 'PI', cls='lbl')
        d.tx(x + 104, 124, 'PO', cls='lbl')
        d.dot(x + 60, 165)
        d.ln((x + 60, 130), (x + 60, 165), arrow=False)
        nxt = xs[i + 1] + 16 if i < 2 else None
        if nxt:
            d.ln((x + 104, 130), (x + 104, 148), (nxt, 148), (nxt, 130))
        else:
            d.ln((x + 104, 130), (x + 104, 148), (478, 148))
            d.tx(480, 140, 'to next device', anchor='start', cls='sm')
    d.ln((100, 165), (520, 165))
    d.tx(300, 160, 'Interrupt request (common line)', cls='lbl')
    d.rect(520, 150, 100, 60)
    d.tx(570, 175, 'CPU')
    d.tx(526, 169, 'INT', anchor='start', cls='sm')
    d.tx(526, 199, 'INTACK', anchor='start', cls='sm')
    d.ln((520, 195), (56, 195), (56, 130))
    d.tx(300, 190, 'Interrupt acknowledge', cls='lbl')
    return d.svg()


def f14():
    d = D(600, 320, 'One stage of the daisy-chain priority arrangement')
    d.ln((20, 40), (290, 40), (290, 142), (320, 142))
    d.tx(22, 33, 'PI (priority in)', anchor='start', cls='lbl')
    d.dot(290, 62)
    d.ln((290, 62), (320, 62))
    d.ff(150, 95, 70, 80, 'RF')
    d.ln((20, 115), (150, 115))
    d.tx(22, 100, 'Interrupt request', anchor='start', cls='lbl')
    d.tx(22, 112, 'from device', anchor='start', cls='sm')
    # Q -> gate A and inverter
    d.ln((220, 115), (260, 115), (260, 78), (320, 78))
    d.dot(240, 115)
    d.ln((220, 155), (320, 155))
    d.andh(320, 70)
    d.andh(320, 148)
    # enable -> VAD
    d.ln((356, 70), (440, 70))
    d.tx(400, 64, 'Enable', cls='lbl')
    d.rect(440, 48, 110, 44, 'Vector|address')
    d.ln((495, 48), (495, 15))
    d.tx(502, 22, 'VAD to data bus', anchor='start', cls='sm')
    d.ln((356, 148), (560, 148))
    d.tx(460, 142, 'PO (priority out)', cls='lbl')
    # delay resets RF
    d.dot(410, 70)
    d.ln((410, 70), (410, 220), (380, 220))
    d.rect(310, 205, 70, 30, 'Delay')
    d.ln((310, 220), (125, 220), (125, 155), (150, 155))
    # open-collector inverter
    d.ln((240, 115), (240, 248), arrow=False)
    d.inv_down(240, 248)
    d.ln((240, 272), (240, 300))
    d.tx(250, 290, 'Interrupt request to CPU (open-collector inverter)', anchor='start', cls='lbl')
    return d.svg()


def prio_hw(names, aria):
    n = len(names)
    ch = 34
    top = 30
    mtop = top + n * ch + 50
    H = max(mtop + n * ch + 50, top + 300)
    d = D(700, H, aria)
    d.tx(125, top - 10, 'Interrupt register', cls='lbl')
    for i, t in enumerate(names):
        y = top + i * ch
        d.rect(110, y, 30, ch, str(i))
        d.tx(102, y + ch / 2 + 4, t, anchor='end')
    d.tx(125, mtop + n * ch + 18, 'Mask register', cls='lbl')
    for i in range(n):
        d.rect(110, mtop + i * ch, 30, ch, str(i))
    gx = 240
    for i in range(n):
        c = top + i * ch + ch / 2
        m = mtop + i * ch + ch / 2
        vx = 160 + 15 * i
        d.ln((140, c - 6), (gx, c - 6), arrow=False)
        d.ln((140, m), (vx, m), (vx, c + 6), (gx, c + 6), arrow=False)
        d.andh(gx, c, w=32, h=26)
        d.ln((gx + 32, c), (300, c), arrow=False)
        d.tx(306, c + 4, f'I{i}', anchor='start', cls='lbl')
    ey0, ey1 = top - 5, top + n * ch + 5
    d.rect(300, ey0, 80, ey1 - ey0)
    d.lines(350, (ey0 + ey1) / 2, 'Priority|encoder', cls='lbl')
    # outputs x, y to bus buffer
    bx = 450
    d.rect(bx, top - 5, 36, 8 * 20 + 10, cls='fx')
    labels = ['y', 'x'] + ['0'] * 6
    for i, t in enumerate(labels):
        d.tx(bx + 18, top + 14 + i * 20, t, cls='')
    d.ln((380, top + 10), (bx, top + 10))
    d.tx(415, top + 4, 'y', cls='lbl')
    d.ln((380, top + 30), (bx, top + 30))
    d.tx(415, top + 24, 'x', cls='lbl')
    d.tx(bx + 18, top - 12, 'Bus buffer', cls='lbl')
    d.ln((bx + 36, top + 80), (560, top + 80))
    d.tx(565, top + 76, 'VAD', anchor='start', cls='lbl')
    d.tx(565, top + 90, 'to CPU', anchor='start', cls='lbl')
    by = top + 165
    d.ln((680, by + 22), (bx + 18, by + 22), (bx + 18, by + 5))
    d.tx(680, by + 16, 'INTACK from CPU', anchor='end', cls='lbl')
    d.tx(bx + 24, by + 16, 'enable', anchor='start', cls='sm')
    # IST / IEN
    iy = max(ey1 + 45, by + 50)
    d.ln((340, ey1), (340, iy))
    d.tx(346, ey1 + 18, 'IST output', anchor='start', cls='sm')
    d.rect(320, iy, 50, 30, 'IST')
    d.rect(240, iy, 50, 30, 'IEN')
    gy = iy + 15
    d.andh(420, gy + 4, w=34, h=28)
    d.ln((370, gy - 3), (420, gy - 3), arrow=False)
    d.ln((265, iy + 30), (265, iy + 45), (405, iy + 45), (405, gy + 11), (420, gy + 11), arrow=False)
    d.ln((454, gy + 4), (560, gy + 4))
    d.tx(565, gy + 8, 'Interrupt to CPU', anchor='start', cls='lbl')
    return d.svg()


def f15():
    return prio_hw(['Disk', 'Printer', 'Reader', 'Keyboard'], 'Parallel priority interrupt hardware for four sources')


def f21():
    return prio_hw(['Device 1', 'Device 2', 'Device 3'], 'Priority interrupt design for three devices')


def f16():
    d = D(640, 330, 'Programs stored in memory for servicing interrupts')
    d.tx(230, 22, 'Memory', cls='sec')
    rows = ['JMP DISK', 'JMP PTR', 'JMP RDR', 'JMP KBD']
    ys = [52 + 24 * i for i in range(4)]
    for i, t in enumerate(rows):
        d.rect(170, 40 + i * 24, 120, 24, t)
        d.tx(162, ys[i] + 4, str(i), anchor='end', cls='lbl')
    srv = [('DISK', 'Program to service|magnetic disk'), ('PTR', 'Program to service|line printer'),
           ('RDR', 'Program to service|character reader'), ('KBD', 'Program to service|keyboard')]
    pys = []
    for i, (k, t) in enumerate(srv):
        y = 34 + i * 72
        pys.append(y + 28)
        d.rect(450, y, 170, 56, t)
        d.tx(442, y + 14, k, anchor='end', cls='b')
    d.tx(535, 22, 'I/O service programs', cls='sec')
    for i in range(4):
        vx = 330 + 22 * i
        d.ln((290, ys[i]), (vx, ys[i]), (vx, pys[i]), (450, pys[i]))
    d.ln((20, ys[3]), (150, ys[3]), cls='wire acc')
    d.tx(20, ys[3] - 6, '① KBD, VAD = 3', anchor='start', cls='w')
    d.ln((20, ys[0]), (150, ys[0]), cls='wire acc')
    d.tx(20, ys[0] - 6, '② disk, VAD = 0', anchor='start', cls='w')
    d.rect(170, 150, 120, 90, cls='fx')
    d.tx(230, 166, 'Main program', cls='lbl')
    d.rect(170, 180, 120, 22, 'current instr.')
    d.tx(162, 195, '749', anchor='end', cls='lbl')
    d.tx(162, 218, '750', anchor='end', cls='lbl')
    d.tx(230, 262, 'Stack', cls='lbl')
    d.rect(170, 270, 120, 24, '256')
    d.rect(170, 294, 120, 24, '750')
    d.tx(162, 286, '②', anchor='end', cls='w')
    d.tx(162, 310, '①', anchor='end', cls='w')
    return d.svg()


# =========================================================== 5. DMA
def f17():
    d = D(560, 175, 'CPU bus signals for DMA transfer')
    d.rect(200, 20, 120, 135, 'CPU')
    d.ln((40, 55), (200, 55))
    d.tx(45, 48, 'Bus request', anchor='start', cls='lbl')
    d.tx(185, 48, 'BR', anchor='end', cls='')
    d.ln((200, 120), (40, 120))
    d.tx(45, 113, 'Bus granted', anchor='start', cls='lbl')
    d.tx(185, 113, 'BG', anchor='end', cls='')
    for i, (p, t) in enumerate((('ABUS', 'Address bus'), ('DBUS', 'Data bus'), ('RD', 'Read'), ('WR', 'Write'))):
        y = 45 + i * 28
        d.ln((320, y), (420, y), both=(i == 1))
        d.tx(326, y - 5, p, anchor='start', cls='sm')
        d.tx(425, y + 4, t, anchor='start', cls='lbl')
    d.ln((488, 38), (498, 38), (498, 137), (488, 137), arrow=False)
    d.lines(530, 88, 'high-|impedance|(disabled)|when BG = 1', cls='sm', lh=12)
    return d.svg()


def f18():
    d = D(690, 330, 'Block diagram of a DMA controller')
    d.ln((20, 20), (670, 20), both=True)
    d.tx(25, 14, 'Address bus', anchor='start', cls='lbl')
    d.ln((20, 40), (230, 40), both=True)
    d.tx(25, 34, 'Data bus', anchor='start', cls='lbl')
    d.rect(150, 58, 100, 40, 'Data bus|buffers')
    d.ln((200, 40), (200, 58), both=True)
    d.rect(470, 58, 130, 40, 'Address bus|buffers')
    d.ln((535, 58), (535, 20))
    d.ln((250, 78), (330, 78), both=True)
    d.ln((330, 70), (330, 262), arrow=False)
    d.tx(336, 120, 'Internal', anchor='start', cls='sm')
    d.tx(336, 131, 'bus', anchor='start', cls='sm')
    for i, t in enumerate(('Address register', 'Word count register', 'Control register')):
        y = 140 + i * 45
        d.ln((330, y + 15), (420, y + 15), both=True)
        d.rect(420, y, 180, 30, t)
    d.ln((535, 140), (535, 98))
    d.rect(150, 140, 100, 170, 'Control|logic')
    pins = [('DMA select', 'DS', 'in'), ('Register select', 'RS', 'in'), ('Read', 'RD', 'both'), ('Write', 'WR', 'both'),
            ('Bus request', 'BR', 'out'), ('Bus grant', 'BG', 'in'), ('Interrupt', 'Interrupt', 'out')]
    for i, (lab, p, dirn) in enumerate(pins):
        y = 158 + i * 21
        if dirn == 'out':
            d.ln((150, y), (20, y))
        else:
            d.ln((20, y), (150, y), both=(dirn == 'both'))
        d.tx(22, y - 4, lab, anchor='start', cls='sm')
        d.tx(140, y - 4, p, anchor='end', cls='sm')
    d.ln((250, 215), (330, 215), both=True)
    d.ln((670, 282), (250, 282))
    d.tx(660, 276, 'DMA request', anchor='end', cls='lbl')
    d.ln((250, 302), (670, 302))
    d.tx(660, 296, 'DMA acknowledge', anchor='end', cls='lbl')
    d.tx(680, 322, 'to / from I/O device', anchor='end', cls='sm')
    return d.svg()


def f19():
    d = D(770, 360, 'DMA transfer in a computer system')
    d.rect(120, 20, 190, 62)
    d.tx(215, 42, 'CPU')
    d.rect(430, 20, 190, 62)
    d.tx(525, 40, 'Random-access memory', cls='')
    d.tx(525, 54, '(RAM)', cls='lbl')
    pins = [('RD', 150, 120), ('WR', 190, 140), ('Addr', 235, 180), ('Data', 280, 160)]
    for p, x, y in pins:
        d.tx(x, 76, p, cls='sm')
        d.ln((x, 82), (x, y), arrow=False)
        d.dot(x, y)
        x2 = x + 310
        d.tx(x2, 76, p, cls='sm')
        d.ln((x2, y), (x2, 82), arrow=False)
        d.dot(x2, y)
    for y, t in ((120, 'Read control'), (140, 'Write control'), (160, 'Data bus'), (180, 'Address bus')):
        d.ln((105, y), (650, y), arrow=False)
        d.tx(656, y + 4, t, anchor='start', cls='lbl')
    # DMA controller
    d.rect(120, 215, 190, 120)
    d.lines(215, 278, 'DMA|controller')
    for p, x, y in pins:
        d.tx(x, 230, p, cls='sm')
        d.ln((x, 215), (x, y), arrow=False)
        d.dot(x, y)
    # CPU <-> DMA control
    d.tx(126, 34, 'Interrupt', anchor='start', cls='sm')
    d.tx(126, 48, 'BG', anchor='start', cls='sm')
    d.tx(126, 62, 'BR', anchor='start', cls='sm')
    d.ln((120, 315), (40, 315), (40, 30), (120, 30))
    d.ln((120, 44), (60, 44), (60, 295), (120, 295))
    d.ln((120, 275), (80, 275), (80, 58), (120, 58))
    d.tx(126, 319, 'Interrupt', anchor='start', cls='sm')
    d.tx(126, 299, 'BG', anchor='start', cls='sm')
    d.tx(126, 279, 'BR', anchor='start', cls='sm')
    # address select
    d.rect(335, 222, 75, 44, 'Address|select')
    d.ln((372, 180), (372, 222))
    d.ln((335, 240), (310, 240))
    d.tx(304, 244, 'DS', anchor='end', cls='sm')
    d.ln((335, 256), (310, 256))
    d.tx(304, 260, 'RS', anchor='end', cls='sm')
    # I/O device
    d.rect(520, 255, 130, 70, 'I/O|peripheral|device')
    d.ln((310, 288), (520, 288))
    d.tx(430, 282, 'DMA acknowledge', cls='lbl')
    d.ln((520, 312), (310, 312))
    d.tx(430, 306, 'DMA request', cls='lbl')
    d.ln((620, 255), (620, 160), both=True)
    d.dot(620, 160)
    return d.svg()


def f20():
    d = D(660, 330, 'Timing sequence of one DMA word transfer (cycle stealing)')
    x0, x1 = 160, 640
    t = {1: 190, 2: 240, 3: 290, 4: 340, 5: 470, 6: 520, 7: 570}
    d.sig('DMA request', 50, x0, x1, [t[1], t[5]], nums=[(t[1], '①')])
    d.sig('BR (bus request)', 100, x0, x1, [t[2], t[6]], nums=[(t[2], '②'), (t[6], '⑥')])
    d.sig('BG (bus grant)', 150, x0, x1, [t[3], t[7]], nums=[(t[3], '③'), (t[7], '⑦')])
    d.bus('Address + RD/WR', 200, x0, x1, t[4], t[6] - 10, label='DMA drives buses')
    d.sig('DMA acknowledge', 250, x0, x1, [t[4], t[5]], nums=[(t[4], '④')])
    d.bus('Data bus', 300, x0, x1, t[4] + 30, t[6] - 10, label='word ⑤')
    for k in t.values():
        d.vgrid(k, 22, 305)
    return d.svg()


# =========================================================== 6. IOP
def f22():
    d = D(600, 210, 'Block diagram of a computer with an input-output processor')
    d.rect(230, 15, 140, 50, 'Central processing|unit (CPU)')
    d.ln((40, 110), (365, 110), arrow=False)
    d.tx(120, 104, 'Memory bus', cls='lbl')
    d.ln((300, 65), (300, 110), both=True)
    d.rect(20, 135, 120, 50, 'Memory|unit')
    d.ln((80, 110), (80, 135), both=True)
    d.rect(240, 135, 120, 50, 'Input–output|processor (IOP)')
    d.ln((300, 110), (300, 135), both=True)
    d.ln((360, 160), (585, 160), arrow=False)
    d.tx(470, 182, 'I/O bus', cls='lbl')
    d.tx(495, 70, 'Peripheral devices', cls='lbl')
    for i in range(4):
        x = 405 + i * 45
        d.rect(x - 18, 80, 36, 30, 'PD')
        d.ln((x, 110), (x, 160), both=True)
    return d.svg()


def f23():
    d = D(600, 470, 'CPU and IOP communication')
    d.tx(150, 20, 'CPU operations', cls='sec')
    d.tx(450, 20, 'IOP operations', cls='sec')
    cpu = [(55, 'Send instruction|to test IOP path'), (155, 'If status OK, send start|I/O instruction to IOP'),
           (240, 'CPU continues with|another program'), (345, 'Request IOP status'), (430, 'Check status word|for correct transfer')]
    iop = [(105, 'Transfer status word|to memory location'), (195, 'Access memory for|IOP program'),
           (265, 'Conduct I/O transfers using|DMA; prepare status report'), (320, 'I/O transfer completed;|interrupt CPU'),
           (395, 'Transfer status word|to memory location')]
    for y, t in cpu:
        d.box(150, y, 210, 44 if '|' in t else 32, t)
    for y, t in iop:
        d.box(450, y, 230, 44 if '|' in t else 36, t, cls='fx fx-acc')
    d.ln((255, 55), (300, 55), (300, 105), (335, 105))
    d.ln((335, 115), (300, 115), (300, 155), (255, 155))
    d.ln((255, 160), (300, 160), (300, 195), (335, 195))
    d.ln((150, 177), (150, 218))
    d.ln((450, 217), (450, 243))
    d.ln((450, 287), (450, 298))
    d.ln((335, 320), (300, 320), (300, 345), (255, 345))
    d.ln((150, 262), (150, 329), arrow=True, cls='wire dash')
    d.ln((255, 350), (300, 350), (300, 395), (335, 395))
    d.ln((335, 405), (300, 405), (300, 430), (255, 430))
    return d.svg()


FIGS = {f'F{i}': globals()[f'f{i}'] for i in range(1, 25)}
