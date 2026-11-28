#!/usr/bin/env python3
"""SVG figure builders for the Unit 3 notes. Each fN() returns an <svg> string."""
import html
from svglib import markers, uid

E = html.escape
CLS = {'': 't tm', 'lbl': 'tx', 'sm': 'tx tsm', 'sec': 't tb ts tacc'}


class D:
    """Flowchart / circuit canvas. Colours come from CSS classes in style.css (light + dark)."""

    def __init__(s, w, h, aria, minw=None):
        s.w, s.h, s.aria = w, h, aria
        s.mid = uid()
        s.o = []

    def tx(s, x, y, t, anchor='middle', cls=''):
        s.o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{CLS.get(cls, cls)}">{E(t)}</text>')

    def lines(s, cx, cy, t, cls=''):
        ls = t.split('|')
        lh = 15
        y0 = cy - (len(ls) - 1) * lh / 2 + 4
        for i, l in enumerate(ls):
            s.tx(cx, round(y0 + i * lh, 1), l, cls=cls)

    def box(s, cx, cy, w, h, t, cls='fx'):
        s.o.append(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="4" class="{cls}"/>')
        s.lines(cx, cy, t)

    def rect(s, x, y, w, h, t='', cls='fx'):
        s.box(x + w / 2, y + h / 2, w, h, t, cls)

    def term(s, cx, cy, w, h, t):
        s.o.append(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h / 2}" class="fx fx-term"/>')
        s.lines(cx, cy, t)

    def dia(s, cx, cy, w, h, t):
        p = f'{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}'
        s.o.append(f'<polygon points="{p}" class="fx fx-dec"/>')
        s.lines(cx, cy, t)

    def ln(s, *pts, arrow=True):
        p = ' '.join(f'{x},{y}' for x, y in pts)
        m = f' marker-end="url(#{s.mid}-ink)"' if arrow else ''
        s.o.append(f'<polyline class="wire" points="{p}"{m}/>')

    def dot(s, x, y):
        s.o.append(f'<circle class="jn" cx="{x}" cy="{y}" r="2.6"/>')

    def andv(s, cx, top, w=40, h=40):
        """AND gate pointing down: inputs on top, output at (cx, top+h)."""
        r = w / 2
        s.o.append(f'<path class="fx" d="M{cx - r},{top} H{cx + r} V{top + h - r} '
                   f'A{r},{r} 0 0 1 {cx - r},{top + h - r} Z"/>')

    def raw(s, x):
        s.o.append(x.replace('class="gate"', 'class="fx"'))

    def svg(s):
        return (f'<svg class="fig-svg" viewBox="0 0 {s.w} {s.h}" style="max-width:{s.w}px" role="img" '
                f'aria-label="{E(s.aria)}">' + markers(s.mid) + ''.join(s.o) + '</svg>')


# ---------- Fig 1: hardware for signed-magnitude add/subtract ----------
def f1():
    d = D(540, 285, 'Hardware for signed-magnitude addition and subtraction', 420)
    d.rect(50, 20, 40, 30, 'Bs')
    d.rect(130, 20, 230, 30, 'B register')
    d.ln((245, 50), (245, 88))
    d.rect(50, 88, 40, 30, 'AVF')
    d.rect(130, 88, 230, 30, 'Complementer')
    d.ln((510, 103), (360, 103))
    d.tx(450, 95, 'M (mode control)', cls='lbl')
    d.dot(440, 103)
    d.ln((440, 103), (440, 173), (360, 173))
    d.tx(450, 190, 'input carry', anchor='start', cls='lbl')
    d.ln((245, 118), (245, 158))
    d.rect(130, 158, 230, 30, 'Parallel adder')
    d.rect(30, 158, 36, 30, 'E')
    d.ln((130, 173), (66, 173))
    d.tx(98, 166, 'carry', cls='lbl')
    d.ln((200, 188), (200, 238))
    d.tx(192, 218, 'S', anchor='end', cls='lbl')
    d.ln((300, 238), (300, 188))
    d.rect(130, 238, 230, 30, 'A register')
    d.rect(50, 238, 40, 30, 'As')
    d.ln((480, 253), (360, 253))
    d.tx(420, 245, 'Load sum', cls='lbl')
    return d.svg()


# ---------- Fig 2: flowchart signed-magnitude add/subtract ----------
def f2():
    d = D(600, 565, 'Flowchart for add and subtract operations with signed-magnitude data', 520)
    d.tx(200, 14, 'Subtract operation', cls='lbl')
    d.ln((200, 20), (200, 35))
    d.term(200, 55, 180, 40, 'Minuend in A|Subtrahend in B')
    d.tx(470, 14, 'Add operation', cls='lbl')
    d.ln((470, 20), (470, 35))
    d.term(470, 55, 180, 40, 'Augend in A|Addend in B')
    d.ln((200, 75), (200, 107))
    d.ln((470, 75), (470, 107))
    d.dia(200, 130, 110, 46, 'As ⊕ Bs')
    d.dia(470, 130, 110, 46, 'As ⊕ Bs')
    d.ln((200, 153), (200, 198))
    d.tx(192, 176, '=0', anchor='end', cls='lbl')
    d.ln((255, 130), (300, 130), (300, 175), (430, 175), (430, 198))
    d.tx(262, 123, '=1', anchor='start', cls='lbl')
    d.ln((415, 130), (360, 130), (360, 185), (250, 185), (250, 198))
    d.tx(408, 123, '=1', anchor='end', cls='lbl')
    d.ln((470, 153), (470, 198))
    d.tx(478, 176, '=0', anchor='start', cls='lbl')
    d.box(200, 220, 170, 44, 'EA ← A + B̄ + 1|AVF ← 0')
    d.box(470, 220, 150, 44, 'EA ← A + B')
    d.ln((200, 242), (200, 267))
    d.dia(200, 290, 90, 46, 'E')
    d.ln((155, 290), (90, 290), (90, 344))
    d.tx(122, 283, '=0', cls='lbl')
    d.tx(82, 322, 'A < B', anchor='end', cls='lbl')
    d.ln((245, 290), (320, 290), (320, 338))
    d.tx(278, 283, '=1', cls='lbl')
    d.tx(328, 322, 'A ≥ B', anchor='start', cls='lbl')
    d.box(90, 360, 100, 32, 'A ← Ā')
    d.ln((90, 376), (90, 408))
    d.box(90, 430, 110, 44, 'A ← A + 1|As ← Ās')
    d.dia(320, 360, 90, 44, 'A')
    d.ln((275, 360), (250, 360), (250, 508))
    d.tx(268, 353, '≠0', anchor='end', cls='lbl')
    d.ln((365, 360), (400, 360), (400, 414))
    d.tx(372, 353, '=0', anchor='start', cls='lbl')
    d.box(400, 430, 80, 32, 'As ← 0')
    d.ln((400, 446), (400, 508))
    d.ln((470, 242), (470, 274))
    d.box(470, 290, 110, 32, 'AVF ← E')
    d.ln((470, 306), (470, 530), (450, 530))
    d.ln((90, 452), (90, 530), (150, 530))
    d.term(300, 530, 300, 44, 'END|(result is in A and As)')
    return d.svg()


# ---------- Fig 3: 2's complement hardware + algorithm ----------
def f3():
    d = D(720, 235, "Hardware and flowchart for signed 2's complement addition and subtraction", 600)
    d.rect(40, 30, 200, 30, 'BR register')
    d.ln((140, 60), (140, 95))
    d.rect(40, 95, 200, 44, 'Complementer and|parallel adder')
    d.ln((100, 139), (100, 185))
    d.ln((180, 185), (180, 139))
    d.rect(40, 185, 200, 30, 'AC register')
    d.rect(255, 102, 30, 30, 'V')
    d.tx(270, 150, 'overflow', cls='lbl')
    d.tx(440, 16, 'Subtract', cls='lbl')
    d.ln((440, 22), (440, 38))
    d.term(440, 58, 170, 40, 'Minuend in AC|Subtrahend in BR')
    d.ln((440, 78), (440, 106))
    d.box(440, 128, 170, 44, 'AC ← AC + B̄R̄ + 1|V ← overflow')
    d.ln((440, 150), (440, 186))
    d.term(440, 203, 80, 32, 'END')
    d.tx(625, 16, 'Add', cls='lbl')
    d.ln((625, 22), (625, 38))
    d.term(625, 58, 170, 40, 'Augend in AC|Addend in BR')
    d.ln((625, 78), (625, 106))
    d.box(625, 128, 170, 44, 'AC ← AC + BR|V ← overflow')
    d.ln((625, 150), (625, 186))
    d.term(625, 203, 80, 32, 'END')
    return d.svg()


# ---------- Fig 4: hardware for signed-magnitude multiply (also divide) ----------
def f4():
    d = D(600, 275, 'Hardware for multiplication (and division) of signed-magnitude numbers', 480)
    d.rect(190, 10, 36, 26, 'Bs')
    d.rect(190, 46, 200, 30, 'B register')
    d.rect(420, 46, 160, 30, 'Sequence counter SC')
    d.ln((290, 76), (290, 112))
    d.rect(190, 112, 200, 44, 'Complementer and|parallel adder')
    d.rect(190, 184, 36, 26, 'As')
    d.rect(430, 184, 36, 26, 'Qs')
    d.ln((240, 156), (240, 232))
    d.ln((340, 232), (340, 156))
    d.rect(190, 232, 200, 30, 'A register')
    d.rect(430, 232, 150, 30, 'Q register')
    d.ln((390, 247), (430, 247))
    d.rect(120, 232, 36, 30, 'E')
    d.ln((156, 247), (190, 247))
    d.tx(86, 251, '0')
    d.ln((96, 247), (120, 247))
    d.ln((560, 232), (560, 206))
    d.tx(596, 196, 'Qn (rightmost bit)', anchor='end', cls='lbl')
    return d.svg()


# ---------- Fig 5: flowchart signed-magnitude multiply ----------
def f5():
    d = D(460, 530, 'Flowchart for multiply operation with signed-magnitude data', 400)
    d.term(230, 30, 210, 40, 'Multiplicand in B|Multiplier in Q')
    d.ln((230, 50), (230, 78))
    d.box(230, 113, 170, 70, 'As ← Qs ⊕ Bs|Qs ← Qs ⊕ Bs|A ← 0, E ← 0|SC ← n − 1')
    d.ln((230, 148), (230, 188))
    d.dia(230, 210, 90, 44, 'Qn')
    d.ln((275, 210), (360, 210), (360, 254))
    d.tx(290, 203, '=1', cls='lbl')
    d.box(360, 270, 120, 32, 'EA ← A + B')
    d.ln((360, 286), (360, 340), (310, 340))
    d.ln((230, 232), (230, 318))
    d.tx(222, 262, '=0', anchor='end', cls='lbl')
    d.box(230, 340, 160, 44, 'shr EAQ|SC ← SC − 1')
    d.ln((230, 362), (230, 398))
    d.dia(230, 420, 90, 44, 'SC')
    d.ln((185, 420), (60, 420), (60, 168), (226, 168))
    d.tx(172, 413, '≠0', anchor='end', cls='lbl')
    d.ln((275, 420), (330, 420), (330, 478))
    d.tx(290, 413, '=0', anchor='start', cls='lbl')
    d.term(330, 498, 200, 40, 'END|(product is in AQ)')
    return d.svg()


# ---------- Fig 6: Booth hardware ----------
def f6():
    d = D(600, 225, 'Hardware for Booth algorithm', 480)
    d.rect(60, 20, 200, 30, 'BR register')
    d.rect(320, 20, 170, 30, 'Sequence counter SC')
    d.ln((160, 50), (160, 90))
    d.rect(60, 90, 200, 44, 'Complementer and|parallel adder')
    d.ln((110, 134), (110, 180))
    d.ln((210, 180), (210, 134))
    d.rect(60, 180, 200, 30, 'AC register')
    d.ln((260, 195), (320, 195))
    d.rect(320, 180, 170, 30, 'QR register')
    d.ln((490, 195), (520, 195))
    d.rect(520, 180, 30, 30, '')
    d.ln((475, 180), (475, 156))
    d.tx(475, 148, 'Qn')
    d.ln((535, 180), (535, 156))
    d.tx(538, 148, 'Qn+1')
    return d.svg()


# ---------- Fig 7: Booth flowchart ----------
def f7():
    d = D(560, 510, 'Booth algorithm flowchart for multiplying signed 2s complement numbers', 480)
    d.term(280, 30, 230, 40, 'Multiplicand in BR|Multiplier in QR')
    d.ln((280, 50), (280, 72))
    d.box(280, 100, 130, 56, 'AC ← 0|Qn+1 ← 0|SC ← n')
    d.ln((280, 128), (280, 165))
    d.dia(280, 190, 120, 50, 'Qn Qn+1')
    d.ln((220, 190), (120, 190), (120, 239))
    d.tx(172, 183, '= 10', cls='lbl')
    d.box(120, 255, 170, 32, 'AC ← AC + B̄R̄ + 1')
    d.ln((340, 190), (450, 190), (450, 239))
    d.tx(392, 183, '= 01', cls='lbl')
    d.box(450, 255, 150, 32, 'AC ← AC + BR')
    d.ln((280, 215), (280, 318))
    d.tx(290, 252, '= 00', anchor='start', cls='lbl')
    d.tx(290, 267, '= 11', anchor='start', cls='lbl')
    d.box(280, 340, 170, 44, 'ashr (AC & QR)|SC ← SC − 1')
    d.ln((120, 271), (120, 340), (195, 340))
    d.ln((450, 271), (450, 340), (365, 340))
    d.ln((280, 362), (280, 398))
    d.dia(280, 420, 80, 44, 'SC')
    d.ln((240, 420), (15, 420), (15, 146), (276, 146))
    d.tx(228, 413, '≠0', anchor='end', cls='lbl')
    d.ln((320, 420), (400, 420), (400, 462))
    d.tx(334, 413, '=0', anchor='start', cls='lbl')
    d.term(400, 480, 90, 36, 'END')
    return d.svg()


# ---------- Fig 8: 2-bit by 2-bit array multiplier ----------
def f8():
    d = D(520, 335, '2-bit by 2-bit array multiplier using four AND gates and two half adders', 420)
    d.ln((30, 30), (430, 30), arrow=False)
    d.tx(16, 34, 'a0')
    d.ln((30, 120), (350, 120), arrow=False)
    d.tx(16, 124, 'a1')
    # gates: (cx, top, a-line y, b label)
    for cx, top, ay, b in [(300, 50, 30, 'b1'), (440, 50, 30, 'b0'),
                           (125, 140, 120, 'b1'), (360, 140, 120, 'b0')]:
        d.dot(cx - 10, ay)
        d.ln((cx - 10, ay), (cx - 10, top), arrow=False)
        d.ln((cx + 10, top - 14), (cx + 10, top), arrow=False)
        d.tx(cx + 16, top - 4, b, anchor='start', cls='lbl')
        d.andv(cx, top)
    d.ln((300, 90), (300, 230))
    d.ln((360, 180), (360, 230))
    d.ln((125, 180), (125, 230))
    d.rect(285, 230, 90, 50, '')
    d.tx(330, 252, 'HA')
    d.tx(305, 273, 'C', cls='lbl')
    d.tx(355, 273, 'S', cls='lbl')
    d.rect(105, 230, 90, 50, '')
    d.tx(150, 252, 'HA')
    d.tx(125, 273, 'C', cls='lbl')
    d.tx(175, 273, 'S', cls='lbl')
    d.ln((305, 280), (305, 296), (240, 296), (240, 212), (175, 212), (175, 230))
    d.ln((125, 280), (125, 312))
    d.ln((175, 280), (175, 312))
    d.ln((355, 280), (355, 312))
    d.ln((440, 90), (440, 312))
    for x, t in [(125, 'c3'), (175, 'c2'), (355, 'c1'), (440, 'c0')]:
        d.tx(x, 328, t)
    return d.svg()


# ---------- Fig 9: 4-bit by 3-bit array multiplier ----------
def f9():
    d = D(620, 430, '4-bit by 3-bit array multiplier with 12 AND gates and two 4-bit adders', 540)

    def row(y_line, x_end, label, gates, top):
        d.ln((30, y_line), (x_end, y_line), arrow=False)
        d.tx(16, y_line + 4, label)
        for cx, b in gates:
            d.dot(cx - 6, y_line)
            d.ln((cx - 6, y_line), (cx - 6, top), arrow=False)
            d.ln((cx + 6, top - 10), (cx + 6, top), arrow=False)
            d.tx(cx + 11, top - 2, b, anchor='start', cls='sm')
            d.andv(cx, top, 26, 28)

    row(24, 554, 'a0', [(425, 'b3'), (470, 'b2'), (515, 'b1'), (560, 'b0')], 40)
    row(92, 344, 'a1', [(230, 'b3'), (270, 'b2'), (310, 'b1'), (350, 'b0')], 106)
    row(250, 199, 'a2', [(85, 'b3'), (125, 'b2'), (165, 'b1'), (205, 'b0')], 262)
    # adder 1
    d.rect(200, 170, 340, 50, '')
    d.tx(370, 204, '4-bit adder')
    d.tx(285, 184, 'Addend', cls='lbl')
    d.tx(460, 184, 'Augend', cls='lbl')
    for x in (230, 270, 310, 350):
        d.ln((x, 134), (x, 170))
    d.tx(380, 156, '0')
    d.ln((380, 160), (380, 170))
    for x in (425, 470, 515):
        d.ln((x, 68), (x, 170))
    d.ln((560, 68), (560, 400))
    # adder 1 outputs
    for x in (280, 320, 360, 400):
        d.ln((x, 220), (x, 300))
    d.ln((515, 220), (515, 400))
    # adder 2
    d.rect(60, 300, 360, 50, '')
    d.tx(240, 334, '4-bit adder')
    d.tx(145, 314, 'Addend', cls='lbl')
    d.tx(340, 314, 'Augend', cls='lbl')
    for x in (85, 125, 165, 205):
        d.ln((x, 290), (x, 300))
    for x in (100, 160, 220, 280, 340):
        d.ln((x, 350), (x, 400))
    for x, t in [(100, 'c6'), (160, 'c5'), (220, 'c4'), (280, 'c3'), (340, 'c2'),
                 (515, 'c1'), (560, 'c0')]:
        d.tx(x, 418, t)
    return d.svg()


# ---------- Fig 10: divide flowchart (restoring) ----------
def f10():
    d = D(740, 630, 'Flowchart for divide operation with signed-magnitude data, restoring method', 620)
    d.term(330, 35, 190, 40, 'Dividend in AQ|Divisor in B')
    d.ln((330, 55), (330, 75), (170, 75), (170, 95))
    d.box(170, 115, 150, 40, 'Qs ← As ⊕ Bs|SC ← n − 1')
    d.ln((170, 135), (170, 160))
    d.box(170, 175, 150, 30, 'EA ← A + B̄ + 1')
    d.ln((170, 190), (170, 218))
    d.dia(170, 240, 80, 44, 'E')
    d.ln((130, 240), (80, 240), (80, 290))
    d.tx(110, 233, '=1', cls='lbl')
    d.tx(72, 270, 'A ≥ B', anchor='end', cls='lbl')
    d.box(80, 310, 130, 40, 'EA ← A + B|DVF ← 1')
    d.ln((210, 240), (260, 240), (260, 290))
    d.tx(230, 233, '=0', cls='lbl')
    d.tx(268, 270, 'A < B', anchor='start', cls='lbl')
    d.box(260, 310, 130, 40, 'EA ← A + B|DVF ← 0')
    d.ln((80, 330), (80, 568))
    d.term(80, 590, 140, 44, 'END|(divide overflow)')
    d.ln((260, 330), (260, 365), (345, 365), (345, 68), (515, 68), (515, 85))
    d.tx(630, 56, 'Divide magnitudes', cls='lbl')
    d.box(530, 100, 110, 30, 'shl EAQ')
    d.ln((530, 115), (530, 138))
    d.dia(530, 160, 80, 44, 'E')
    d.ln((490, 160), (440, 160), (440, 205))
    d.tx(478, 153, '=0', anchor='end', cls='lbl')
    d.box(440, 220, 130, 30, 'EA ← A + B̄ + 1')
    d.ln((570, 160), (630, 160), (630, 205))
    d.tx(582, 153, '=1', anchor='start', cls='lbl')
    d.box(630, 220, 130, 30, 'A ← A + B̄ + 1')
    d.ln((440, 235), (440, 265))
    d.dia(440, 285, 70, 40, 'E')
    d.ln((475, 285), (605, 285), (605, 325))
    d.tx(485, 278, '=1', anchor='start', cls='lbl')
    d.ln((630, 235), (630, 325))
    d.tx(640, 302, 'A ≥ B', anchor='start', cls='lbl')
    d.box(630, 340, 100, 30, 'Qn ← 1')
    d.ln((440, 305), (440, 325))
    d.tx(432, 319, 'A < B  =0', anchor='end', cls='lbl')
    d.box(440, 340, 120, 30, 'EA ← A + B')
    d.ln((440, 355), (440, 400), (470, 400))
    d.ln((630, 355), (630, 400), (590, 400))
    d.box(530, 400, 120, 30, 'SC ← SC − 1')
    d.ln((530, 415), (530, 445))
    d.dia(530, 465, 70, 40, 'SC')
    d.ln((565, 465), (715, 465), (715, 68), (545, 68), (545, 85))
    d.tx(585, 458, '≠0', anchor='start', cls='lbl')
    d.ln((530, 485), (530, 563))
    d.tx(538, 525, '=0', anchor='start', cls='lbl')
    d.term(530, 590, 200, 54, 'END|(quotient in Q,|remainder in A)')
    return d.svg()


# ---------- Fig 11: floating-point registers ----------
def f11():
    d = D(600, 245, 'Registers for floating-point arithmetic: mantissa parts on the left, exponent parts on the right', 480)
    d.rect(120, 20, 40, 30, 'Bs')
    d.rect(160, 20, 220, 30, 'B')
    d.rect(420, 20, 120, 30, 'b')
    d.tx(560, 40, 'BR', anchor='start')
    d.rect(160, 80, 220, 40, 'Parallel adder')
    d.rect(420, 80, 120, 40, 'Parallel adder|and comparator')
    d.rect(70, 85, 32, 30, 'E')
    d.ln((160, 100), (102, 100))
    d.rect(120, 150, 40, 30, 'As')
    d.rect(160, 150, 40, 30, 'A1')
    d.rect(200, 150, 180, 30, 'A')
    d.rect(420, 150, 120, 30, 'a')
    d.tx(560, 170, 'AC', anchor='start')
    d.rect(120, 205, 40, 30, 'Qs')
    d.rect(160, 205, 220, 30, 'Q')
    d.rect(420, 205, 120, 30, 'q')
    d.tx(560, 225, 'QR', anchor='start')
    d.ln((270, 50), (270, 80))
    d.ln((240, 120), (240, 150))
    d.ln((330, 150), (330, 120))
    d.ln((480, 50), (480, 80))
    d.ln((460, 120), (460, 150))
    d.ln((500, 150), (500, 120))
    return d.svg()


# ---------- Fig 12: floating-point add/subtract flowchart ----------
def f12():
    d = D(800, 760, 'Flowchart for floating-point addition and subtraction', 680)
    d.tx(150, 14, 'Add or subtract', cls='lbl')
    d.ln((150, 20), (150, 35))
    d.dia(150, 55, 70, 40, 'BR')
    d.ln((115, 55), (40, 55), (40, 713))
    d.tx(100, 48, '=0', anchor='end', cls='lbl')
    d.ln((185, 55), (230, 55))
    d.tx(207, 48, '≠0', cls='lbl')
    d.dia(265, 55, 70, 40, 'AC')
    d.ln((300, 55), (500, 55), (500, 108))
    d.tx(320, 48, '≠0', anchor='start', cls='lbl')
    d.ln((265, 75), (265, 100))
    d.tx(273, 91, '=0', anchor='start', cls='lbl')
    d.box(265, 115, 100, 30, 'AC ← BR')
    d.ln((265, 130), (265, 155))
    d.dia(265, 175, 60, 40, 'op')
    d.ln((235, 175), (40, 175), arrow=False)
    d.dot(40, 175)
    d.tx(222, 168, 'Add', anchor='end', cls='lbl')
    d.ln((265, 195), (265, 215))
    d.tx(273, 209, 'Sub', anchor='start', cls='lbl')
    d.box(265, 230, 90, 30, 'As ← Ās')
    d.ln((265, 245), (265, 262), (40, 262), arrow=False)
    d.dot(40, 262)
    d.tx(160, 310, 'Check for zeros', cls='sec')
    # align
    d.dia(500, 130, 80, 44, 'a : b')
    d.ln((460, 130), (400, 130), (400, 175))
    d.tx(440, 123, 'a < b', cls='lbl')
    d.box(400, 195, 110, 40, 'shr A|a ← a + 1')
    d.ln((400, 215), (400, 232), (335, 232), (335, 92), (496, 92))
    d.ln((540, 130), (610, 130), (610, 175))
    d.tx(570, 123, 'a > b', cls='lbl')
    d.box(610, 195, 110, 40, 'shr B|b ← b + 1')
    d.ln((610, 215), (610, 232), (680, 232), (680, 92), (504, 92))
    d.ln((500, 152), (500, 255))
    d.tx(508, 182, 'a = b', anchor='start', cls='lbl')
    # add / sub mantissas
    d.dia(500, 275, 60, 40, 'op')
    d.ln((470, 275), (400, 275), (400, 305))
    d.tx(450, 268, 'Sub', cls='lbl')
    d.ln((530, 275), (610, 275), (610, 305))
    d.tx(552, 268, 'Add', cls='lbl')
    d.dia(400, 325, 90, 40, 'As ⊕ Bs')
    d.dia(610, 325, 90, 40, 'As ⊕ Bs')
    d.ln((355, 325), (335, 325), (335, 395), (350, 395))
    d.tx(350, 318, '=0', anchor='end', cls='lbl')
    d.ln((400, 345), (400, 362), (585, 362), (585, 380))
    d.tx(392, 358, '=1', anchor='end', cls='lbl')
    d.ln((565, 325), (470, 325), (470, 380))
    d.tx(556, 318, '=1', anchor='end', cls='lbl')
    d.ln((610, 345), (610, 380))
    d.tx(618, 366, '=0', anchor='start', cls='lbl')
    d.box(420, 395, 140, 30, 'EA ← A + B̄ + 1')
    d.box(630, 395, 130, 30, 'EA ← A + B')
    # normalize after subtraction
    d.ln((420, 410), (420, 437))
    d.dia(420, 455, 60, 36, 'E')
    d.ln((390, 455), (330, 455))
    d.tx(380, 448, '=0', anchor='end', cls='lbl')
    d.box(270, 455, 120, 40, 'A ← Ā + 1|As ← Ās')
    d.ln((420, 473), (420, 502))
    d.tx(428, 491, '=1', anchor='start', cls='lbl')
    d.dia(420, 520, 60, 36, 'A')
    d.ln((390, 520), (210, 520), (210, 562))
    d.tx(382, 513, '≠0', anchor='end', cls='lbl')
    d.ln((270, 475), (270, 520), arrow=False)
    d.dot(270, 520)
    d.dia(210, 580, 60, 36, 'A1')
    d.ln((180, 580), (120, 580), (120, 620))
    d.tx(170, 573, '=0', anchor='end', cls='lbl')
    d.box(120, 640, 100, 40, 'shl A|a ← a − 1')
    d.ln((120, 660), (120, 678), (60, 678), (60, 520), (206, 520))
    d.ln((240, 580), (290, 580), (290, 713))
    d.tx(250, 573, '=1', anchor='start', cls='lbl')
    d.ln((450, 520), (500, 520), (500, 545))
    d.tx(460, 513, '=0', anchor='start', cls='lbl')
    d.box(500, 560, 80, 30, 'AC ← 0')
    d.ln((500, 575), (500, 713))
    # normalize after addition
    d.ln((630, 410), (630, 542))
    d.dia(630, 560, 60, 36, 'E')
    d.ln((600, 560), (560, 560), (560, 713))
    d.tx(592, 553, '=0', anchor='end', cls='lbl')
    d.ln((630, 578), (630, 612))
    d.tx(638, 598, '=1', anchor='start', cls='lbl')
    d.box(630, 640, 120, 56, 'shr A|A1 ← E|a ← a + 1')
    d.ln((630, 668), (630, 713))
    d.term(365, 730, 680, 34, 'END')
    # section brackets
    for y1, y2, labels in [(92, 245, ['Align', 'mantissas']),
                           (255, 415, ['Add or', 'subtract', 'mantissas']),
                           (430, 705, ['Normalize'])]:
        d.ln((715, y1), (715, y2), arrow=False)
        mid = (y1 + y2) / 2 - (len(labels) - 1) * 7.5
        for i, t in enumerate(labels):
            d.tx(724, mid + i * 15 + 4, t, anchor='start', cls='sec')
    return d.svg()


# ---------- Fig 13: floating-point multiply ----------
def f13():
    d = D(520, 555, 'Flowchart for floating-point multiplication', 420)
    d.term(300, 30, 220, 40, 'Multiplicand in BR|Multiplier in QR')
    d.ln((300, 50), (300, 67))
    d.dia(300, 85, 60, 36, 'BR')
    d.ln((270, 85), (110, 85), (110, 135))
    d.tx(258, 78, '=0', anchor='end', cls='lbl')
    d.ln((300, 103), (300, 127))
    d.tx(308, 118, '≠0', anchor='start', cls='lbl')
    d.dia(300, 145, 60, 36, 'QR')
    d.ln((270, 145), (155, 145))
    d.tx(258, 138, '=0', anchor='end', cls='lbl')
    d.box(110, 150, 90, 30, 'AC ← 0')
    d.ln((300, 163), (300, 185))
    d.tx(308, 178, '≠0', anchor='start', cls='lbl')
    d.box(300, 200, 110, 30, 'a ← q')
    d.ln((300, 215), (300, 235))
    d.box(300, 250, 110, 30, 'a ← a + b')
    d.ln((300, 265), (300, 285))
    d.box(300, 300, 130, 30, 'a ← a − bias')
    d.ln((300, 315), (300, 335))
    d.box(300, 355, 200, 40, 'Multiply mantissas|(shift-add, §3)')
    d.ln((300, 375), (300, 402))
    d.dia(300, 420, 60, 36, 'A1')
    d.ln((270, 420), (190, 420), (190, 450))
    d.tx(258, 413, '=0', anchor='end', cls='lbl')
    d.box(190, 470, 110, 40, 'shl AQ|a ← a − 1')
    d.ln((190, 490), (190, 507))
    d.ln((300, 438), (300, 507))
    d.tx(308, 472, '=1', anchor='start', cls='lbl')
    d.ln((110, 165), (110, 525), (130, 525))
    d.term(280, 525, 300, 36, 'END|(product is in AC)')
    return d.svg()


# ---------- Fig 14: floating-point divide ----------
def f14():
    d = D(560, 745, 'Flowchart for floating-point division', 440)
    d.term(300, 30, 200, 40, 'Divisor in BR|Dividend in AC')
    d.ln((300, 50), (300, 67))
    d.dia(300, 85, 60, 36, 'BR')
    d.ln((270, 85), (60, 85), (60, 252))
    d.tx(258, 78, '=0', anchor='end', cls='lbl')
    d.term(60, 270, 96, 36, 'Divide|by zero')
    d.ln((300, 103), (300, 127))
    d.dia(300, 145, 60, 36, 'AC')
    d.ln((270, 145), (160, 145), (160, 175))
    d.tx(258, 138, '=0', anchor='end', cls='lbl')
    d.box(160, 190, 80, 30, 'QR ← 0')
    d.ln((160, 205), (160, 695))
    d.ln((300, 163), (300, 188))
    d.box(300, 215, 140, 54, 'Qs ← As ⊕ Bs|Q ← 0|SC ← n − 1')
    d.ln((300, 242), (300, 265))
    d.box(300, 280, 130, 30, 'EA ← A + B̄ + 1')
    d.ln((300, 295), (300, 322))
    d.dia(300, 340, 60, 36, 'E')
    d.ln((270, 340), (230, 340), (230, 380))
    d.tx(262, 333, '=1', anchor='end', cls='lbl')
    d.tx(222, 364, 'A ≥ B', anchor='end', cls='lbl')
    d.box(230, 395, 90, 30, 'A ← A + B')
    d.ln((230, 410), (230, 430))
    d.box(230, 450, 90, 40, 'shr A|a ← a + 1')
    d.ln((230, 470), (230, 490), (300, 490), arrow=False)
    d.ln((330, 340), (400, 340), (400, 380))
    d.tx(338, 333, '=0', anchor='start', cls='lbl')
    d.tx(408, 364, 'A < B', anchor='start', cls='lbl')
    d.box(400, 395, 90, 30, 'A ← A + B')
    d.ln((400, 410), (400, 490), (300, 490), arrow=False)
    d.dot(300, 490)
    d.ln((300, 490), (300, 500))
    d.box(300, 515, 140, 30, 'a ← a + b̄ + 1')
    d.ln((300, 530), (300, 545))
    d.box(300, 560, 130, 30, 'a ← a + bias')
    d.ln((300, 575), (300, 590))
    d.box(300, 605, 90, 30, 'q ← a')
    d.ln((300, 620), (300, 637))
    d.box(300, 655, 220, 36, 'Divide mantissas (§6)')
    d.ln((300, 673), (300, 695))
    d.term(300, 715, 300, 40, 'END|(quotient is in QR)')
    return d.svg()


# ---------- Fig 15: BCD adder ----------
def f15():
    d = D(560, 400, 'BCD adder: a 4-bit binary adder, correction logic C = K + Z8Z4 + Z8Z2, and a second adder that adds 0110', 460)
    d.rect(180, 60, 280, 60, '')
    d.tx(320, 86, '4-bit binary adder')
    for x in (215, 235, 255, 275):
        d.ln((x, 32), (x, 60))
    d.tx(245, 24, 'Addend', cls='lbl')
    for x in (365, 385, 405, 425):
        d.ln((x, 32), (x, 60))
    d.tx(395, 24, 'Augend', cls='lbl')
    d.ln((535, 90), (460, 90))
    d.tx(500, 82, 'Carry in', cls='lbl')
    d.tx(190, 93, 'K', anchor='start')
    for x, t in [(240, 'Z8'), (300, 'Z4'), (360, 'Z2'), (420, 'Z1')]:
        d.tx(x, 113, t, cls='lbl')
        d.ln((x, 120), (x, 290))
    # AND gates pointing left
    d.raw('<path class="gate" d="M210,155 H195 A15,15 0 0 0 195,185 H210 Z"/>')
    d.raw('<path class="gate" d="M210,200 H195 A15,15 0 0 0 195,230 H210 Z"/>')
    d.ln((240, 162), (210, 162), arrow=False); d.dot(240, 162)
    d.ln((300, 178), (210, 178), arrow=False); d.dot(300, 178)
    d.ln((240, 207), (210, 207), arrow=False); d.dot(240, 207)
    d.ln((360, 223), (210, 223), arrow=False); d.dot(360, 223)
    # OR gate pointing left
    d.raw('<path class="gate" d="M130,172 Q118,190 130,208 Q100,208 82,190 Q100,172 130,172 Z"/>')
    d.ln((180, 88), (145, 88), (145, 176), (127, 176), arrow=False)
    d.ln((180, 170), (160, 170), (160, 190), (124, 190), arrow=False)
    d.ln((180, 215), (140, 215), (140, 204), (127, 204), arrow=False)
    d.ln((82, 190), (22, 190))
    d.tx(20, 165, 'Output carry C', anchor='start', cls='lbl')
    d.dot(60, 190)
    d.ln((60, 190), (60, 255), (180, 255), arrow=False)
    d.dot(160, 255)
    d.ln((160, 255), (160, 290))
    d.ln((180, 255), (180, 290))
    d.tx(68, 274, '0', anchor='end')
    d.ln((74, 270), (200, 270), arrow=False)
    d.dot(140, 270)
    d.ln((140, 270), (140, 290))
    d.ln((200, 270), (200, 290))
    d.rect(120, 290, 340, 50, '')
    d.tx(290, 322, '4-bit binary adder')
    for x, t in [(240, 'S8'), (300, 'S4'), (360, 'S2'), (420, 'S1')]:
        d.ln((x, 340), (x, 372))
        d.tx(x, 390, t)
    return d.svg()


# ---------- Fig 16: one stage of decimal arithmetic unit ----------
def f16():
    d = D(580, 290, 'One stage of a decimal arithmetic unit: BCD 9s complementer feeding a BCD adder', 460)
    d.rect(150, 50, 170, 70, 'BCD 9’s|complementer')
    for x, t in [(180, 'B8'), (215, 'B4'), (250, 'B2'), (285, 'B1')]:
        d.tx(x, 14, t, cls='lbl')
        d.ln((x, 20), (x, 50))
    d.ln((80, 85), (150, 85))
    d.tx(72, 89, 'M', anchor='end')
    for x, t in [(180, 'x8'), (215, 'x4'), (250, 'x2'), (285, 'x1')]:
        d.tx(x, 113, t, cls='lbl')
        d.ln((x, 120), (x, 170))
    for x, t in [(380, 'A8'), (415, 'A4'), (450, 'A2'), (485, 'A1')]:
        d.tx(x, 134, t, cls='lbl')
        d.ln((x, 140), (x, 170))
    d.rect(140, 170, 380, 60, 'BCD adder (§8.1)')
    d.ln((565, 200), (520, 200))
    d.tx(548, 192, 'Ci', cls='lbl')
    d.ln((140, 200), (80, 200))
    d.tx(72, 204, 'Ci+1', anchor='end')
    for x, t in [(250, 'S8'), (310, 'S4'), (370, 'S2'), (430, 'S1')]:
        d.ln((x, 230), (x, 262))
        d.tx(x, 280, t)
    return d.svg()


# ---------- Fig 17: decimal multiplication ----------
def f17():
    d = D(460, 450, 'Flowchart for decimal multiplication', 400)
    d.term(230, 30, 210, 40, 'Multiplicand in B|Multiplier in Q')
    d.ln((230, 50), (230, 72))
    d.box(230, 100, 170, 56, 'As ← Qs ⊕ Bs|A ← 0, Be ← 0|SC ← k')
    d.ln((230, 128), (230, 160))
    d.dia(230, 180, 70, 40, 'QL')
    d.ln((265, 180), (360, 180), (360, 210))
    d.tx(278, 173, '≠0', anchor='start', cls='lbl')
    d.box(360, 230, 130, 40, 'A ← A + B|QL ← QL − 1')
    d.ln((360, 250), (360, 262), (440, 262), (440, 150), (234, 150))
    d.ln((230, 200), (230, 290))
    d.tx(222, 248, '=0', anchor='end', cls='lbl')
    d.box(230, 310, 150, 40, 'dshr AQ|SC ← SC − 1')
    d.ln((230, 330), (230, 355))
    d.dia(230, 375, 70, 40, 'SC')
    d.ln((195, 375), (50, 375), (50, 140), (226, 140))
    d.tx(185, 368, '≠0', anchor='end', cls='lbl')
    d.ln((265, 375), (330, 375), (330, 408))
    d.tx(275, 368, '=0', anchor='start', cls='lbl')
    d.term(330, 425, 200, 34, 'END (product in AQ)')
    return d.svg()


FIGS = {f'F{i}': globals()[f'f{i}'] for i in range(1, 18)}

