"""Cadaver Synod drawings: basilica (Lateran interior), throne, pope (Stephen VI, angry), corpse_pope (Formosus),
deacon (nervous young cleric), bishop (onlooker), bless_hand (three fingers), tiber (river + Rome), cracks (earthquake),
cell (prison bars interior), st_peters (old basilica facade), pauper_grave, mob (angry Romans)."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, sky, cloud, sun

SKIN = (238, 198, 162)
DEAD = (168, 182, 140)
GOLD = (240, 195, 60)
RED = (190, 30, 40)

def _face_eyes(cr, ex_list, y, r=9, pupil=5, dx=2):
    for ex in ex_list:
        cr.arc(ex, y, r, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill()
        cr.arc(ex + dx, y + 1, pupil, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()

def basilica(cr, W, H, floor=1550, t=0.0, dark=0.0, shake=0.0):
    """Dim stone church interior: arches, columns, stained windows, red carpet, candles."""
    rgb(cr, (120, 100, 85)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    # back wall arches
    for k in range(-1, 5):
        ax = k * 300 + 90
        cr.move_to(ax - 110, floor); cr.line_to(ax - 110, 700); cr.arc(ax, 700, 110, math.pi, 0); cr.line_to(ax + 110, floor); cr.close_path()
        rgb(cr, (70, 55, 50)); cr.fill()
        # stained window
        cr.move_to(ax - 55, 900); cr.line_to(ax - 55, 640); cr.arc(ax, 640, 55, math.pi, 0); cr.line_to(ax + 55, 900); cr.close_path()
        g = cairo.LinearGradient(0, 580, 0, 900); g.add_color_stop_rgb(0, 0.95, 0.75, 0.3); g.add_color_stop_rgb(0.5, 0.75, 0.2, 0.25); g.add_color_stop_rgb(1, 0.2, 0.35, 0.7)
        cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
        cr.set_line_width(3); cr.move_to(ax, 590); cr.line_to(ax, 900); cr.move_to(ax - 55, 760); cr.line_to(ax + 55, 760); cr.stroke()
    # columns
    for k in range(-1, 6):
        cx = k * 300 - 60
        rgb(cr, (205, 190, 165)); cr.rectangle(cx - 38, 380, 76, floor - 380); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
        cr.set_source_rgba(0, 0, 0, 0.15); cr.rectangle(cx + 10, 380, 28, floor - 380); cr.fill()
        rrect(cr, cx - 55, 360, 110, 40, 6); outline_fill(cr, (215, 200, 175), 5)
        rrect(cr, cx - 55, floor - 40, 110, 40, 6); outline_fill(cr, (215, 200, 175), 5)
    # ceiling beam
    rgb(cr, (95, 70, 50)); cr.rectangle(-400, 300, W + 800, 70); cr.fill()
    # floor
    rgb(cr, (150, 130, 110)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(3)
    for y in range(floor, H + 400, 70): cr.move_to(-400, y); cr.line_to(W + 400, y)
    cr.stroke()
    cr.move_to(W / 2 - 150, floor); cr.line_to(W / 2 + 150, floor); cr.line_to(W / 2 + 420, H + 400); cr.line_to(W / 2 - 420, H + 400); cr.close_path()
    rgb(cr, (160, 30, 40)); cr.fill()
    # candles
    for cx in (60, 1020):
        rgb(cr, (240, 230, 200)); cr.rectangle(cx - 12, floor - 180, 24, 140); cr.fill()
        rrect(cr, cx - 40, floor - 45, 80, 45, 6); outline_fill(cr, GOLD, 4)
        fl = 1 + 0.15 * math.sin(t * 17 + cx)
        cr.save(); cr.translate(cx, floor - 195); cr.scale(1, fl)
        cr.move_to(0, -30); cr.curve_to(14, -10, 12, 12, 0, 14); cr.curve_to(-12, 12, -14, -10, 0, -30); rgb(cr, (255, 190, 60)); cr.fill(); cr.restore()
        g = cairo.RadialGradient(cx, floor - 195, 5, cx, floor - 195, 160); g.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.45); g.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
        cr.set_source(g); cr.arc(cx, floor - 195, 160, 0, 2 * math.pi); cr.fill()
    if dark:
        cr.set_source_rgba(0.05, 0.03, 0.08, dark); cr.rectangle(-400, -600, W + 800, H + 1200); cr.fill()

def throne(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.move_to(-170, -720); cr.line_to(-170, -820); cr.curve_to(-120, -900, 120, -900, 170, -820); cr.line_to(170, -720); cr.close_path()
    outline_fill(cr, GOLD, 6)
    rrect(cr, -150, -800, 300, 560, 20); outline_fill(cr, (150, 20, 35), 6)
    cr.arc(0, -840, 22, 0, 2 * math.pi); outline_fill(cr, RED, 4)
    rrect(cr, -210, -330, 420, 90, 16); outline_fill(cr, GOLD, 6)
    for lx in (-185, 185): rrect(cr, lx - 22, -330, 44, 330, 10); outline_fill(cr, GOLD, 6)
    rrect(cr, -230, -40, 460, 40, 10); outline_fill(cr, (200, 150, 40), 6)
    cr.restore()

def mitre(cr, cx, cy, s=1.0, col=(250, 245, 230), trim=GOLD, rot=0.0):
    cr.save(); cr.translate(cx, cy); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-62, 0); cr.curve_to(-70, -80, -30, -150, 0, -190); cr.curve_to(30, -150, 70, -80, 62, 0); cr.close_path()
    outline_fill(cr, col, 6)
    cr.set_source_rgb(*[c / 255 for c in trim]); cr.set_line_width(14)
    cr.move_to(0, -4); cr.line_to(0, -180); cr.move_to(-62, -10); cr.line_to(62, -10); cr.stroke()
    cr.set_source_rgb(*INK); cr.set_line_width(5); cr.move_to(-62, 0); cr.curve_to(-70, -80, -30, -150, 0, -190); cr.curve_to(30, -150, 70, -80, 62, 0); cr.close_path(); cr.stroke()
    cr.arc(0, -100, 12, 0, 2 * math.pi); outline_fill(cr, RED, 3)
    cr.restore()

def _robe(cr, col, trim=GOLD, sit=False):
    if sit:
        cr.move_to(-120, -460); cr.line_to(120, -460); cr.line_to(150, -280); cr.line_to(150, -10); cr.line_to(-150, -10); cr.line_to(-150, -280); cr.close_path()
    else:
        cr.move_to(-110, -460); cr.line_to(110, -460); cr.line_to(170, 0); cr.line_to(-170, 0); cr.close_path()
    outline_fill(cr, col, 6)
    # pallium / stole
    cr.set_source_rgb(*[c / 255 for c in trim]); cr.set_line_width(34)
    cr.move_to(-70, -455); cr.line_to(-35, -10 if not sit else -280); cr.move_to(70, -455); cr.line_to(35, -10 if not sit else -280); cr.stroke()
    cr.set_source_rgb(*INK)
    for k in range(4): cr.save(); cr.translate(-50 + 0 * k, -400 + k * 80); cr.restore()

def pope(cr, x, yg, s, face=1, t=0.0, point=0.0, yell=0.0, shock=0.0, robe=(250, 245, 235), sad=0.0, chains=False):
    """Living pope (Stephen VI). yell 0-1 = angry shouting mouth, point = arm raised forward."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    # back arm
    cr.save(); cr.translate(-90, -430); cr.rotate(0.25)
    rrect(cr, -22, 0, 44, 190, 20); outline_fill(cr, robe, 5); cr.arc(0, 195, 22, 0, 2 * math.pi); outline_fill(cr, SKIN, 4); cr.restore()
    _robe(cr, robe, (200, 30, 45))
    # red cape over shoulders
    cr.move_to(-120, -470); cr.curve_to(-150, -380, -130, -330, -100, -320); cr.line_to(100, -320); cr.curve_to(130, -330, 150, -380, 120, -470); cr.close_path()
    outline_fill(cr, (200, 30, 45), 6)
    # front arm
    shake_ = math.sin(t * 30) * 0.05 * yell
    cr.save(); cr.translate(90, -430); cr.rotate(-0.2 - point * 1.45 + shake_)
    rrect(cr, -22, 0, 44, 190, 20); outline_fill(cr, robe, 5)
    cr.arc(0, 195, 24, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    if point > 0.3:
        rrect(cr, -6, 205, 12, 50, 6); outline_fill(cr, SKIN, 3)
    cr.restore()
    if chains:
        cr.set_source_rgb(0.4, 0.4, 0.45); cr.set_line_width(10)
        for k in range(6): cr.arc(-60 + k * 24, -230, 12, 0, 2 * math.pi); cr.stroke()
    # head
    cr.arc(0, -540, 72, 0, 2 * math.pi); outline_fill(cr, SKIN, 6)
    red = 0.5 * yell
    if red:
        cr.set_source_rgba(0.9, 0.2, 0.15, red); cr.arc(0, -540, 69, 0, 2 * math.pi); cr.fill()
    if shock:
        _face_eyes(cr, (-25, 25), -550, 13, 5, 0)
    else:
        _face_eyes(cr, (-24, 26), -548, 9, 5, 2)
    cr.set_source_rgb(*INK); cr.set_line_width(7)
    if yell or not sad:
        # angry brows
        cr.move_to(-44, -580 + 10 * (1 - yell)); cr.line_to(-10, -566); cr.move_to(46, -580 + 10 * (1 - yell)); cr.line_to(12, -566); cr.stroke()
    if sad:
        cr.move_to(-44, -566); cr.line_to(-10, -578); cr.move_to(46, -566); cr.line_to(12, -578); cr.stroke()
    if yell > 0.05:
        o = 10 + 22 * yell * (0.8 + 0.2 * math.sin(t * 25))
        ellipse(cr, 6, -500, 26, o); rgb(cr, (90, 20, 25)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    elif shock:
        ellipse(cr, 4, -500, 14, 18); rgb(cr, (90, 20, 25)); cr.fill()
    elif sad:
        cr.set_line_width(5); cr.move_to(-18, -492); cr.curve_to(0, -505, 14, -505, 26, -492); cr.stroke()
    else:
        cr.set_line_width(5); cr.move_to(-18, -500); cr.line_to(26, -503); cr.stroke()
    # beard stubble / grey sides
    cr.arc(-66, -560, 16, 0, 2 * math.pi); rgb(cr, (200, 200, 200)); cr.fill()
    cr.arc(66, -560, 16, 0, 2 * math.pi); cr.fill()
    mitre(cr, 0, -598, 0.95)
    cr.restore()

def corpse_pope(cr, x, yg, s, face=1, t=0.0, slump=0.0, fingers=3, robes=True, jaw=0.0, flies=1.0, hat=True):
    """Formosus: rotting corpse sitting in papal robes. yg = seat/ground line; sitting pose."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    robe = (250, 245, 235) if robes else (205, 195, 170)
    # legs (sitting, coming forward)
    for lx in (-60, 60):
        rrect(cr, lx - 40, -300, 80, 300, 20); outline_fill(cr, robe, 5)
        ellipse(cr, lx + 10, -6, 50, 22); outline_fill(cr, (120, 30, 40) if robes else DEAD, 5)
    cr.save(); cr.rotate(slump * 0.12)
    if robes:
        _robe(cr, robe, GOLD, sit=True)
        cr.move_to(-125, -470); cr.curve_to(-150, -380, -130, -330, -100, -320); cr.line_to(100, -320); cr.curve_to(130, -330, 150, -380, 125, -470); cr.close_path()
        outline_fill(cr, (200, 30, 45), 6)
    else:
        # shroud / rags
        cr.move_to(-110, -460); cr.line_to(110, -460); cr.line_to(140, -280); cr.line_to(-140, -280); cr.close_path(); outline_fill(cr, robe, 6)
        cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(4)
        for k in range(5): cr.move_to(-90 + k * 40, -450); cr.line_to(-100 + k * 45, -290)
        cr.stroke()
    # arms resting on armrests, hands bony
    for side in (-1, 1):
        cr.save(); cr.translate(side * 105, -440); cr.rotate(side * -0.35)
        rrect(cr, -22, 0, 44, 170, 20); outline_fill(cr, robe, 5); cr.restore()
    # right hand (viewer's right) with blessing fingers
    hx, hy = 165, -300
    ellipse(cr, hx, hy, 30, 24); outline_fill(cr, DEAD, 4)
    for k in range(3):
        if k < fingers:
            cr.save(); cr.translate(hx - 18 + k * 16, hy - 18); rrect(cr, -6, -40, 12, 44, 6); outline_fill(cr, DEAD, 3); cr.restore()
        else:
            cr.arc(hx - 18 + k * 16, hy - 20, 7, 0, 2 * math.pi); rgb(cr, (120, 30, 30)); cr.fill()
    ellipse(cr, -165, -300, 30, 24); outline_fill(cr, DEAD, 4)
    # head: sunken, grey-green, skull-like
    cr.save(); cr.translate(0, -540); cr.rotate(slump * 0.35 + 0.05 * math.sin(t * 1.3))
    cr.move_to(-62, -20); cr.curve_to(-70, -100, 70, -100, 62, -20); cr.curve_to(60, 40, 35, 80, 0, 82); cr.curve_to(-35, 80, -60, 40, -62, -20); cr.close_path()
    outline_fill(cr, DEAD, 6)
    # sunken eye sockets
    for ex in (-24, 24):
        ellipse(cr, ex, -18, 19, 16); rgb(cr, (50, 45, 40)); cr.fill()
        cr.arc(ex, -16, 4, 0, 2 * math.pi); rgb(cr, (230, 230, 200)); cr.fill()
    # nose hole
    cr.move_to(-6, 10); cr.line_to(6, 10); cr.line_to(0, 22); cr.close_path(); rgb(cr, (60, 50, 45)); cr.fill()
    # teeth grin / open jaw
    jy = 45 + 14 * jaw
    rrect(cr, -30, 32, 60, jy - 28, 6); rgb(cr, (60, 30, 30)); cr.fill()
    rgb(cr, (240, 235, 210))
    for k in range(6): cr.rectangle(-28 + k * 10, 32, 8, 12); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(3)
    for k in range(7): cr.move_to(-30 + k * 10, 32); cr.line_to(-30 + k * 10, 44)
    cr.stroke()
    # wisps of hair
    cr.set_source_rgb(0.85, 0.85, 0.82); cr.set_line_width(4)
    for k in range(4): cr.move_to(-55 + k * 4, -40 + k * 8); cr.curve_to(-80, -30 + k * 10, -75, 0 + k * 8, -70, 20 + k * 6)
    cr.stroke()
    if hat and robes: mitre(cr, 0, -60, 0.9, rot=-0.12 - slump * 0.1)
    cr.restore()
    cr.restore()
    # stink lines + flies
    if flies:
        cr.set_source_rgba(0.45, 0.6, 0.25, 0.6 * flies); cr.set_line_width(6)
        for k in range(3):
            ox = -60 + k * 60
            cr.move_to(ox, -680)
            for j in range(6): cr.line_to(ox + 14 * math.sin(t * 3 + j + k), -680 - j * 22)
            cr.stroke()
        cr.set_source_rgba(0.05, 0.05, 0.05, flies)
        for k in range(5):
            a = t * (2 + k * 0.4) + k * 1.3
            cr.arc(math.cos(a) * (90 + k * 12), -560 + math.sin(a * 1.3) * 70, 5, 0, 2 * math.pi); cr.fill()
    cr.restore()

def deacon(cr, x, yg, s, face=1, t=0.0, shake=1.0, sweat=1.0, talk=0.0, scroll_=True):
    """Young terrified deacon in black cassock holding a paper."""
    j = shake * 4 * math.sin(t * 40)
    cr.save(); cr.translate(x + j, yg); cr.scale(s * face, s)
    cr.move_to(-90, -430); cr.line_to(90, -430); cr.line_to(130, 0); cr.line_to(-130, 0); cr.close_path(); outline_fill(cr, (35, 35, 45), 6)
    rgb(cr, (250, 250, 250)); cr.rectangle(-20, -430, 40, 22); cr.fill()
    cr.set_source_rgb(0.85, 0.85, 0.85)
    for k in range(7): cr.arc(0, -390 + k * 50, 5, 0, 2 * math.pi); cr.fill()
    # arms holding paper in front
    for side in (-1, 1):
        cr.save(); cr.translate(side * 75, -410); cr.rotate(side * 0.6)
        rrect(cr, -20, 0, 40, 150, 18); outline_fill(cr, (35, 35, 45), 5); cr.restore()
    if scroll_:
        cr.save(); cr.translate(0, -290); cr.rotate(0.04 * math.sin(t * 35))
        cr.rectangle(-90, -70, 180, 130); outline_fill(cr, (250, 240, 210), 5)
        cr.set_source_rgba(0, 0, 0, 0.4); cr.set_line_width(4)
        for k in range(4): cr.move_to(-65, -40 + k * 26); cr.line_to(65, -40 + k * 26)
        cr.stroke(); cr.restore()
        for side in (-1, 1): cr.arc(side * 95, -280, 22, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    # head
    cr.arc(0, -510, 66, 0, 2 * math.pi); outline_fill(cr, SKIN, 6)
    # tonsure hair ring
    cr.set_source_rgb(0.45, 0.3, 0.15); cr.set_line_width(18); cr.arc(0, -515, 60, math.pi * 1.05, math.pi * 1.95); cr.stroke()
    cr.arc(0, -570, 26, 0, 2 * math.pi); rgb(cr, (245, 210, 175)); cr.fill()
    _face_eyes(cr, (-22, 22), -515, 14, 5, 3)
    cr.set_source_rgb(*INK); cr.set_line_width(5)
    cr.move_to(-40, -540); cr.line_to(-12, -548); cr.move_to(40, -540); cr.line_to(12, -548); cr.stroke()
    if talk:
        ellipse(cr, 0, -472, 14, 6 + 8 * abs(math.sin(t * 14))); rgb(cr, (90, 20, 25)); cr.fill()
    else:
        cr.move_to(-20, -470)
        for k in range(5): cr.line_to(-20 + k * 10, -470 + (6 if k % 2 else -2))
        cr.stroke()
    if sweat:
        for k, (dx, ph) in enumerate(((58, 0), (-60, 1.6), (48, 3.1))):
            yy = -540 + ((t * 120 + ph * 40) % 80)
            cr.move_to(dx, yy - 14); cr.curve_to(dx + 10, yy, dx + 8, yy + 10, dx, yy + 10); cr.curve_to(dx - 8, yy + 10, dx - 10, yy, dx, yy - 14)
            cr.set_source_rgba(0.5, 0.8, 1.0, sweat); cr.fill()
    cr.restore()

def bishop(cr, x, yg, s, face=1, col=(150, 40, 120), shock=0.0, t=0.0, phase=0.0):
    """Onlooking clergyman (seated bench row look)."""
    b = 4 * math.sin(t * 3 + phase)
    cr.save(); cr.translate(x, yg + b); cr.scale(s * face, s)
    cr.move_to(-90, -400); cr.line_to(90, -400); cr.line_to(120, 0); cr.line_to(-120, 0); cr.close_path(); outline_fill(cr, col, 6)
    cr.arc(0, -470, 60, 0, 2 * math.pi); outline_fill(cr, SKIN, 6)
    if shock: _face_eyes(cr, (-20, 20), -478, 12, 4, 0); ellipse(cr, 0, -440, 10, 13); rgb(cr, (90, 20, 25)); cr.fill()
    else:
        _face_eyes(cr, (-20, 20), -478, 8, 4, 2); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(-14, -440); cr.line_to(16, -440); cr.stroke()
    # skullcap
    cr.arc(0, -500, 42, math.pi, 0); rgb(cr, col); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    cr.restore()

def bless_hand(cr, x, y, s, cut=0.0, t=0.0, dead=True):
    """Big hand in blessing pose: thumb + first two fingers up. cut 0-1 removes the three fingers (they fall away)."""
    col = DEAD if dead else SKIN
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    # sleeve
    rrect(cr, -110, 150, 220, 260, 30); outline_fill(cr, (250, 245, 235), 6)
    cr.set_source_rgb(*[c / 255 for c in GOLD]); cr.set_line_width(18); cr.move_to(-110, 170); cr.line_to(110, 170); cr.stroke()
    # palm
    rrect(cr, -90, -60, 180, 220, 50); outline_fill(cr, col, 6)
    # curled ring + little fingers
    for k, fx in enumerate((30, 70)):
        ellipse(cr, fx, -40, 26, 34); outline_fill(cr, col, 5)
    # three raised fingers (thumb, index, middle)
    fingers = [(-115, -10, -0.9, 120), (-45, -60, -0.05, 190), (5, -60, 0.05, 200)]
    for k, (fx, fy, rot, ln) in enumerate(fingers):
        if cut > 0:
            fall = cut * (1 + k * 0.3)
            cr.save(); cr.translate(fx + 40 * fall * (k - 1), fy + 500 * fall * fall); cr.rotate(rot + fall * (2 + k))
            rrect(cr, -22, -ln, 44, ln, 22); outline_fill(cr, col, 5); cr.restore()
            cr.save(); cr.translate(fx, fy); cr.rotate(rot)
            ellipse(cr, 0, -4, 22, 12); rgb(cr, (150, 40, 40)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke(); cr.restore()
        else:
            cr.save(); cr.translate(fx, fy); cr.rotate(rot)
            rrect(cr, -22, -ln, 44, ln + 20, 22); outline_fill(cr, col, 5)
            cr.set_source_rgba(0, 0, 0, 0.3); cr.set_line_width(3)
            for j in (0.35, 0.65): cr.move_to(-14, -ln * j); cr.line_to(14, -ln * j)
            cr.stroke(); cr.restore()
    cr.restore()

def tiber(cr, W, H, hor=1100, t=0.0, night=0.0):
    """River through Rome: skyline, bridge, flowing water."""
    sky(cr, W, H, hor, top=(70, 90, 140) if night else (120, 170, 220), bot=(230, 170, 130))
    cloud(cr, (200 + t * 10) % 1300 - 150, 330, 0.9)
    # skyline
    rng = random.Random(4)
    for k in range(12):
        bx = k * 100 - 40; bh = rng.randint(120, 260)
        rrect(cr, bx, hor - bh, 96, bh + 20, 4); outline_fill(cr, (210, 170, 120) if k % 2 else (190, 140, 100), 4)
        rgb(cr, (170, 70, 50)); cr.move_to(bx - 6, hor - bh); cr.line_to(bx + 48, hor - bh - 40); cr.line_to(bx + 102, hor - bh); cr.close_path(); cr.fill()
    # bridge arches
    rgb(cr, (200, 180, 150)); cr.rectangle(-400, hor + 20, W + 800, 60); cr.fill()
    for k in range(5):
        cr.arc(k * 260 + 40, hor + 170, 100, math.pi, 0); rgb(cr, (60, 90, 110)); cr.fill()
    # water
    g = cairo.LinearGradient(0, hor + 80, 0, H)
    g.add_color_stop_rgb(0, 0.30, 0.45, 0.45); g.add_color_stop_rgb(1, 0.15, 0.28, 0.30)
    cr.set_source(g); cr.rectangle(-400, hor + 120, W + 800, H + 800); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(5)
    for k in range(18):
        y = hor + 180 + (k * 97) % 800; x = ((k * 233 + t * 120) % 1500) - 300
        cr.move_to(x, y); cr.curve_to(x + 30, y - 10, x + 60, y + 10, x + 100, y); cr.stroke()

def splash(cr, x, y, s, k):
    """Water splash, k = 0..1 age."""
    if k <= 0 or k >= 1: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for j in range(9):
        a = math.pi * (0.1 + 0.8 * j / 8)
        r = 60 + 220 * k
        dx, dy = math.cos(a) * r, -math.sin(a) * r * 1.3 + 300 * k * k
        cr.arc(-dx, dy, 22 * (1 - k) + 6, 0, 2 * math.pi); cr.set_source_rgba(0.8, 0.92, 1, 1 - k); cr.fill()
    ellipse(cr, 0, 0, 160 * (0.5 + k), 30 * (0.5 + k)); cr.set_source_rgba(1, 1, 1, 0.7 * (1 - k)); cr.set_line_width(8); cr.stroke()
    cr.restore()

def body_bundle(cr, x, y, s, rot=0.0):
    """Wrapped body falling (no gore): white shroud bundle with mitre-less head shape."""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -70, -220, 140, 440, 60); outline_fill(cr, (215, 205, 180), 6)
    cr.set_source_rgba(0, 0, 0, 0.3); cr.set_line_width(5)
    for k in range(5): cr.move_to(-68, -150 + k * 70); cr.curve_to(-20, -130 + k * 70, 20, -170 + k * 70, 68, -150 + k * 70)
    cr.stroke()
    cr.restore()

def cracks(cr, W, H, k, seed=3):
    """Earthquake cracks spreading, k 0..1."""
    rng = random.Random(seed)
    cr.set_source_rgb(0.08, 0.06, 0.05); cr.set_line_width(9)
    for c in range(5):
        x, y = rng.uniform(100, W - 100), rng.uniform(300, 1100)
        cr.move_to(x, y); n = int(8 * k) + 1
        for j in range(n):
            x += rng.uniform(-70, 70); y += rng.uniform(40, 110); cr.line_to(x, y)
        cr.stroke()

def debris(cr, W, t, t0, n=10, seed=5):
    rng = random.Random(seed)
    for j in range(n):
        at = t0 + rng.uniform(0, 0.8)
        if t < at: continue
        kk = t - at; x = rng.uniform(60, W - 60); y = 300 + 1600 * kk * kk; r = rng.uniform(14, 34)
        cr.save(); cr.translate(x, y); cr.rotate(kk * 4 + j)
        rrect(cr, -r, -r * 0.7, 2 * r, 1.4 * r, 4); outline_fill(cr, (190, 175, 150), 4); cr.restore()

def cell(cr, W, H, t=0.0):
    """Dark prison cell seen from inside: stone wall, small high window with light beam, bars in front."""
    rgb(cr, (70, 65, 70)); cr.rectangle(-400, -600, W + 800, H + 1200); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(4)
    for y in range(-600, H + 400, 80):
        cr.move_to(-400, y); cr.line_to(W + 400, y)
        off = 0 if (y // 80) % 2 else 80
        for x in range(-400 + off, W + 400, 160): cr.move_to(x, y); cr.line_to(x, y + 80)
    cr.stroke()
    rrect(cr, 640, 360, 200, 150, 10); rgb(cr, (190, 210, 240)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    cr.set_line_width(10)
    for bx in (680, 740, 800): cr.move_to(bx, 360); cr.line_to(bx, 510)
    cr.stroke()
    cr.move_to(640, 510); cr.line_to(840, 510); cr.line_to(500, 1700); cr.line_to(120, 1700); cr.close_path()
    cr.set_source_rgba(1, 1, 0.85, 0.12); cr.fill()
    rgb(cr, (55, 50, 50)); cr.rectangle(-400, 1600, W + 800, 1000); cr.fill()

def bars_front(cr, W, H, a=1.0):
    cr.set_source_rgba(0.12, 0.12, 0.14, a); cr.set_line_width(26)
    for bx in range(30, W + 60, 150): cr.move_to(bx, -400); cr.line_to(bx, H + 400)
    cr.stroke()
    cr.set_line_width(30); cr.move_to(-100, 260); cr.line_to(W + 100, 260); cr.move_to(-100, 1560); cr.line_to(W + 100, 1560); cr.stroke()

def st_peters(cr, W, H, hor=1300, t=0.0):
    """Old St Peter's basilica facade with steps, sunny sky."""
    sky(cr, W, H, hor); sun(cr, 860, 380)
    cloud(cr, (100 + t * 12) % 1300 - 150, 320, 1.0)
    cx = W / 2
    rgb(cr, (225, 205, 170)); cr.rectangle(cx - 360, hor - 560, 720, 560); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    cr.move_to(cx - 400, hor - 560); cr.line_to(cx, hor - 800); cr.line_to(cx + 400, hor - 560); cr.close_path(); outline_fill(cr, (200, 90, 60), 6)
    cr.arc(cx, hor - 650, 50, 0, 2 * math.pi); outline_fill(cr, (250, 220, 120), 5)
    for k in range(4):
        x = cx - 270 + k * 180
        cr.move_to(x - 50, hor); cr.line_to(x - 50, hor - 280); cr.arc(x, hor - 280, 50, math.pi, 0); cr.line_to(x + 50, hor); cr.close_path(); outline_fill(cr, (90, 70, 60), 5)
    for k in range(3):
        x = cx - 180 + k * 180
        cr.move_to(x - 35, hor - 360); cr.line_to(x - 35, hor - 450); cr.arc(x, hor - 450, 35, math.pi, 0); cr.line_to(x + 35, hor - 360); cr.close_path()
        rgb(cr, (240, 200, 90)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    # cross
    cr.set_source_rgb(*INK); cr.set_line_width(12); cr.move_to(cx, hor - 800); cr.line_to(cx, hor - 900); cr.move_to(cx - 30, hor - 870); cr.line_to(cx + 30, hor - 870); cr.stroke()
    for k in range(4):
        rgb(cr, (200, 190, 170)); cr.rectangle(-400, hor + k * 40, W + 800, 40); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
    rgb(cr, (190, 170, 140)); cr.rectangle(-400, hor + 160, W + 800, 2000); cr.fill()

def pauper_grave(cr, x, base, s, open_=1.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    ellipse(cr, 0, 0, 260, 70); rgb(cr, (60, 40, 25)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    cr.move_to(240, -10); cr.curve_to(300, -120, 420, -120, 460, 0); cr.close_path(); outline_fill(cr, (120, 85, 55), 5)
    # wooden cross marker, plain
    rrect(cr, -320, -260, 26, 260, 4); outline_fill(cr, (130, 95, 60), 4); rrect(cr, -370, -210, 126, 24, 4); outline_fill(cr, (130, 95, 60), 4)
    # shovel
    cr.save(); cr.translate(380, -110); cr.rotate(0.5)
    rrect(cr, -8, -220, 16, 220, 6); outline_fill(cr, (140, 100, 60), 4)
    cr.move_to(-40, 0); cr.line_to(40, 0); cr.line_to(30, 90); cr.line_to(0, 110); cr.line_to(-30, 90); cr.close_path(); outline_fill(cr, (150, 155, 165), 4)
    cr.restore()
    cr.restore()

def mob(cr, W, base, t, n=7, s=0.8, seed=2):
    """Angry Romans with raised fists and torches."""
    rng = random.Random(seed)
    cols = [(150, 60, 50), (90, 80, 70), (60, 90, 120), (120, 100, 60), (80, 60, 90)]
    for k in range(n):
        x = 80 + k * (W - 160) / max(1, n - 1); b = 10 * math.sin(t * 8 + k)
        c = cols[k % len(cols)]
        cr.save(); cr.translate(x, base + b + (k % 2) * 40); cr.scale(s, s)
        cr.move_to(-70, -300); cr.line_to(70, -300); cr.line_to(100, 0); cr.line_to(-100, 0); cr.close_path(); outline_fill(cr, c, 5)
        arm = -1.9 + 0.3 * math.sin(t * 10 + k)
        cr.save(); cr.translate(55, -290); cr.rotate(arm)
        rrect(cr, -16, 0, 32, 150, 14); outline_fill(cr, c, 4); cr.arc(0, 160, 22, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
        if k % 2 == 0:
            rrect(cr, -6, 160, 12, 90, 4); outline_fill(cr, (110, 70, 40), 3)
            fl = 1 + 0.2 * math.sin(t * 20 + k)
            cr.save(); cr.translate(0, 270); cr.scale(1, fl)
            cr.move_to(0, 50); cr.curve_to(28, 20, 22, -10, 0, -14); cr.curve_to(-22, -10, -28, 20, 0, 50); rgb(cr, (255, 170, 40)); cr.fill(); cr.restore()
        cr.restore()
        cr.arc(0, -360, 54, 0, 2 * math.pi); outline_fill(cr, SKIN, 5)
        _face_eyes(cr, (-18, 18), -366, 8, 4, 0)
        cr.set_source_rgb(*INK); cr.set_line_width(5)
        cr.move_to(-34, -392); cr.line_to(-8, -380); cr.move_to(34, -392); cr.line_to(8, -380); cr.stroke()
        ellipse(cr, 0, -330, 14, 10 + 4 * abs(math.sin(t * 12 + k))); rgb(cr, (90, 20, 25)); cr.fill()
        cr.restore()

def wood_coffin(cr, x, y, s, open_=0.0, rot=0.0, corpse=False, t=0.0):
    """Plain wooden coffin seen from above, centred at (x, y). open_ slides the lid off; corpse shows a skull face inside."""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    pts = [(-100, -300), (100, -300), (150, -150), (110, 300), (-110, 300), (-150, -150)]
    cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]; cr.close_path(); outline_fill(cr, (90, 60, 35), 8)
    cr.move_to(-80, -270); cr.line_to(80, -270); cr.line_to(122, -150); cr.line_to(88, 270); cr.line_to(-88, 270); cr.line_to(-122, -150); cr.close_path()
    rgb(cr, (40, 28, 20)); cr.fill()
    if corpse:
        ellipse(cr, 0, -170, 55, 65); outline_fill(cr, DEAD, 5)
        for ex in (-20, 20): ellipse(cr, ex, -185, 15, 13); rgb(cr, (50, 45, 40)); cr.fill()
        rgb(cr, (240, 235, 210)); cr.rectangle(-22, -135, 44, 12); cr.fill()
        rrect(cr, -70, -100, 140, 340, 40); outline_fill(cr, (215, 205, 180), 5)
    if open_ < 1:
        cr.save(); cr.translate(260 * open_, -60 * open_); cr.rotate(0.5 * open_)
        cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]; cr.close_path(); outline_fill(cr, (150, 105, 65), 8)
        cr.set_source_rgb(*INK); cr.set_line_width(14); cr.move_to(0, -200); cr.line_to(0, 120); cr.move_to(-60, -110); cr.line_to(60, -110); cr.stroke()
        cr.restore()
    cr.restore()
