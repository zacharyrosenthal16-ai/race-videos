"""Laughter-epidemic drawings: schoolgirl (laugh/cry/faint/calm/worry), teacher (stern), classroom, desk,
lake_school (Lake Victoria shore + banana trees + mission school), banana_tree, hut, village, haha (laugh bubble),
closed_sign, microscope, lake_map (spreading rings), tz_flag (Tanganyika 1961 flag), books, head_stress (zigzags)."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, cloud, sun

SKIN_D = (120, 78, 52); HAIR = (30, 22, 18)
UNIF = (60, 110, 180)

def schoolgirl(cr, x, yg, s, face=1, mood="calm", t=0.0, seed=0, dress=UNIF, sit=False, faint=0.0):
    """mood: calm, laugh, cry, worry, sweat. faint in [0,1] tips her over."""
    cr.save(); cr.translate(x, yg)
    if faint > 0: cr.rotate(faint * 1.4 * face)
    cr.scale(s * face, s)
    shake = 0.0
    if mood == "laugh": shake = 6 * math.sin(t * 22 + seed)
    cr.translate(0, -abs(shake) * 0.8)
    if not sit:
        for k in (0, 1):
            cr.save(); cr.translate(-20 + 40 * k, -190)
            rrect(cr, -15, 0, 30, 190, 12); outline_fill(cr, SKIN_D, 5)
            ellipse(cr, 6, 192, 28, 12); outline_fill(cr, (30, 25, 25), 5)
            cr.restore()
    # dress
    cr.move_to(-62, -440); cr.line_to(62, -440); cr.line_to(100, -170); cr.line_to(-100, -170); cr.close_path(); outline_fill(cr, dress, 6)
    cr.move_to(-40, -440); cr.line_to(0, -400); cr.line_to(40, -440); cr.close_path(); outline_fill(cr, (250, 250, 250), 4)
    # arms
    la = 0.25; ra = -0.25
    if mood == "laugh": la = 2.5 + 0.15 * math.sin(t * 20 + seed); ra = -0.9 - 0.2 * math.sin(t * 18 + seed)
    if mood == "cry": la = 2.7; ra = -2.7
    if mood in ("worry", "sweat"): la = 2.6; ra = -0.3
    for sx, a in ((-62, la), (62, ra)):
        cr.save(); cr.translate(sx, -425); cr.rotate(a if sx < 0 else a)
        rrect(cr, -14, 0, 28, 150, 12); outline_fill(cr, SKIN_D, 5)
        cr.arc(0, 156, 16, 0, 2 * math.pi); outline_fill(cr, SKIN_D, 4)
        cr.restore()
    # head
    hy = -515 + shake * 0.5
    cr.save(); cr.translate(shake * 0.6, 0)
    if mood == "laugh": cr.translate(0, hy); cr.rotate(-0.18 + 0.06 * math.sin(t * 20 + seed)); cr.translate(0, -hy)
    cr.arc(0, hy, 66, 0, 2 * math.pi); outline_fill(cr, SKIN_D, 6)
    rgb(cr, HAIR); cr.arc(0, hy - 8, 68, math.pi * 1.02, math.pi * 1.98); cr.fill()
    for k in range(7):
        cr.arc(-54 + k * 18, hy - 58 + (abs(k - 3) * 6), 14, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(6); cr.set_line_cap(1)
    if mood == "laugh":
        for ex in (-24, 24):
            cr.move_to(ex - 14, hy - 10); cr.line_to(ex, hy - 22); cr.line_to(ex + 14, hy - 10); cr.stroke()
        cr.move_to(-30, hy + 14); cr.curve_to(-26, hy + 58, 26, hy + 58, 30, hy + 14); cr.close_path()
        rgb(cr, (120, 20, 30)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
        rgb(cr, (250, 250, 250)); cr.rectangle(-26, hy + 15, 52, 9); cr.fill()
        cr.set_source_rgba(0.6, 0.85, 1, 0.9)
        for ex in (-40, 40): ellipse(cr, ex, hy + 8 + (t * 60 + seed * 7) % 30, 6, 9); cr.fill()
    elif mood == "cry":
        for ex in (-24, 24):
            cr.move_to(ex - 13, hy - 14); cr.line_to(ex + 13, hy - 10); cr.stroke()
        cr.move_to(-20, hy + 34); cr.curve_to(-8, hy + 20, 8, hy + 20, 20, hy + 34); cr.stroke()
        cr.set_source_rgba(0.5, 0.8, 1, 0.95)
        for ex in (-28, 28):
            for k in range(3): ellipse(cr, ex, hy + 6 + ((t * 120 + k * 25) % 70), 7, 11); cr.fill()
    else:
        for ex in (-24, 24):
            if mood in ("worry", "sweat"):
                cr.arc(ex, hy - 10, 12, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
                cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke(); cr.arc(ex, hy - 10, 4.5, 0, 2 * math.pi); cr.fill()
            elif faint > 0.5:
                cr.move_to(ex - 10, hy - 18); cr.line_to(ex + 10, hy - 2); cr.move_to(ex + 10, hy - 18); cr.line_to(ex - 10, hy - 2); cr.stroke()
            else:
                ellipse(cr, ex, hy - 10, 6, 8); cr.fill()
        cr.set_line_width(5)
        if mood in ("worry", "sweat"): ellipse(cr, 0, hy + 30, 11, 8); cr.fill()
        else: cr.move_to(-20, hy + 24); cr.curve_to(-6, hy + 38, 8, hy + 38, 22, hy + 24); cr.stroke()
        if mood == "sweat":
            cr.set_source_rgba(0.5, 0.8, 1, 0.95); ellipse(cr, 58, hy - 40 + (t * 40) % 40, 9, 14); cr.fill()
    cr.restore()
    cr.restore()

def teacher(cr, x, yg, s, face=1, t=0.0, point=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    for k in (0, 1):
        cr.save(); cr.translate(-24 + 48 * k, -200)
        rrect(cr, -18, 0, 36, 200, 12); outline_fill(cr, (60, 45, 40), 5)
        ellipse(cr, 8, 200, 32, 13); outline_fill(cr, (25, 20, 20), 5)
        cr.restore()
    cr.move_to(-80, -480); cr.line_to(80, -480); cr.line_to(110, -170); cr.line_to(-110, -170); cr.close_path(); outline_fill(cr, (240, 240, 235), 6)
    rrect(cr, -110, -300, 220, 130, 10); outline_fill(cr, (70, 70, 90), 5)
    # crossed arms or pointing
    if point > 0:
        cr.save(); cr.translate(70, -460); cr.rotate(-1.4 * point - 0.2)
        rrect(cr, -16, 0, 32, 170, 14); outline_fill(cr, (240, 240, 235), 5); cr.arc(0, 176, 17, 0, 2 * math.pi); outline_fill(cr, SKIN_D, 4)
        cr.restore()
    rrect(cr, -85, -390, 170, 46, 20); outline_fill(cr, (230, 230, 225), 5)
    cr.arc(-70, -367, 18, 0, 2 * math.pi); outline_fill(cr, SKIN_D, 4)
    if point <= 0: cr.arc(70, -367, 18, 0, 2 * math.pi); outline_fill(cr, SKIN_D, 4)
    hy = -555
    cr.arc(0, hy, 68, 0, 2 * math.pi); outline_fill(cr, SKIN_D, 6)
    rgb(cr, HAIR); cr.arc(0, hy - 10, 70, math.pi * 1.0, math.pi * 2.0); cr.fill()
    cr.arc(0, hy - 78, 34, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(5)
    for ex in (-25, 25):
        cr.arc(ex, hy - 8, 18, 0, 2 * math.pi); cr.stroke()
        ellipse(cr, ex, hy - 8, 5, 6); cr.fill()
        cr.set_line_width(7); cr.move_to(ex - 18, hy - 36 + (8 if ex < 0 else -8) * -0.5); cr.line_to(ex + 18, hy - 32 - (8 if ex < 0 else -8) * 0.5); cr.stroke(); cr.set_line_width(5)
    cr.move_to(-7, hy - 8); cr.line_to(7, hy - 8); cr.stroke()
    cr.move_to(-20, hy + 34); cr.line_to(20, hy + 34); cr.stroke()
    cr.restore()

def classroom(cr, W, H, floor=1500, board_txt=True):
    rgb(cr, (225, 205, 160)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    rgb(cr, (170, 130, 90)); cr.rectangle(-400, floor - 260, W + 800, 260); cr.fill()
    rrect(cr, 140, 520, 800, 420, 12); outline_fill(cr, (45, 80, 60), 10)
    rgb(cr, (140, 100, 60)); cr.rectangle(140, 930, 800, 24); cr.fill()
    if board_txt:
        cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(7); cr.set_line_cap(1)
        cr.move_to(210, 620); cr.line_to(330, 620); cr.move_to(380, 620); cr.line_to(560, 620)
        cr.move_to(210, 700); cr.line_to(470, 700); cr.move_to(210, 780); cr.line_to(380, 780); cr.stroke()
        cr.move_to(640, 640); cr.line_to(700, 760); cr.line_to(820, 600); cr.stroke()
    for wx in (-180, 1260):
        rrect(cr, wx - 110, 380, 220, 360, 10); outline_fill(cr, (170, 215, 240), 8)
    rgb(cr, (160, 110, 70)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(4)
    for k in range(8): cr.move_to(-400, floor + 60 + k * 90); cr.line_to(W + 400, floor + 60 + k * 90); cr.stroke()

def desk(cr, x, yg, s):
    cr.save(); cr.translate(x, yg); cr.scale(s, s)
    rrect(cr, -150, -230, 300, 40, 8); outline_fill(cr, (150, 100, 55), 5)
    for lx in (-125, 105): cr.rectangle(lx, -190, 20, 190); outline_fill(cr, (110, 75, 45), 4)
    cr.restore()

def banana_tree(cr, x, base, s, t=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.move_to(-18, 0); cr.line_to(-10, -420); cr.line_to(10, -420); cr.line_to(18, 0); cr.close_path(); outline_fill(cr, (120, 140, 70), 5)
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.55 + 0.05 * math.sin(t * 1.4 + k)
        cr.save(); cr.translate(0, -420); cr.rotate(a + math.pi / 2)
        cr.move_to(0, 0); cr.curve_to(-70, -80, -50, -230, 0, -300); cr.curve_to(50, -230, 70, -80, 0, 0); outline_fill(cr, (70, 150, 60), 4)
        cr.set_source_rgba(0, 0, 0, 0.2); cr.set_line_width(3); cr.move_to(0, 0); cr.line_to(0, -290); cr.stroke()
        cr.restore()
    cr.restore()

def mission_school(cr, x, base, s, closed=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.rectangle(-330, -280, 660, 280); outline_fill(cr, (235, 220, 190), 6)
    cr.move_to(-370, -280); cr.line_to(-300, -380); cr.line_to(300, -380); cr.line_to(370, -280); cr.close_path(); outline_fill(cr, (170, 70, 50), 6)
    for wx in (-240, -120, 120, 240): rrect(cr, wx - 40, -210, 80, 100, 30); outline_fill(cr, (90, 130, 160), 5)
    rrect(cr, -55, -200, 110, 200, 50); outline_fill(cr, (110, 70, 45), 5)
    cr.rectangle(-8, -470, 16, 90); rgb(cr, (90, 70, 50)); cr.fill()
    cr.rectangle(-34, -450, 68, 14); cr.fill()
    if closed > 0: closed_sign(cr, 0, -120, 1.2 * closed)
    cr.restore()

def closed_sign(cr, x, y, s, rot=-0.15, txt="CLOSED"):
    if s <= 0.01: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -190, -60, 380, 120, 14); outline_fill(cr, (230, 40, 40), 8)
    cr.select_font_face("DejaVu Sans", 0, 1); cr.set_font_size(76)
    xb, yb, w, h, _, _ = cr.text_extents(txt)
    cr.move_to(-w / 2 - xb, h / 2 - 2); cr.set_source_rgb(1, 1, 1); cr.show_text(txt)
    cr.restore()

def lake_school(cr, W, H, hor, t, closed=0.0):
    g = cairo.LinearGradient(0, 0, 0, hor); g.add_color_stop_rgb(0, 0.45, 0.72, 0.92); g.add_color_stop_rgb(1, 0.95, 0.88, 0.7)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, hor + 600); cr.fill()
    sun(cr, 860, 380, 80); cloud(cr, (100 + t * 10) % 1300 - 150, 300, 0.9)
    rgb(cr, (60, 120, 170)); cr.rectangle(-400, hor - 160, W + 800, 160); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(4)
    for k in range(10):
        xx = (k * 160 + t * 30) % (W + 400) - 200; cr.move_to(xx, hor - 100 + (k % 3) * 30); cr.line_to(xx + 70, hor - 100 + (k % 3) * 30); cr.stroke()
    rgb(cr, (110, 160, 70)); cr.rectangle(-400, hor, W + 800, 2000); cr.fill()
    rgb(cr, (190, 120, 70)); cr.move_to(380, H + 200); cr.line_to(500, hor); cr.line_to(580, hor); cr.line_to(700, H + 200); cr.close_path(); cr.fill()
    banana_tree(cr, 90, hor + 60, 1.0, t); banana_tree(cr, 990, hor + 80, 1.1, t + 1)
    mission_school(cr, 540, hor + 10, 0.9, closed)
    banana_tree(cr, -20, hor + 260, 1.3, t + 2); banana_tree(cr, 1110, hor + 300, 1.25, t + 3)

def hut(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.rectangle(-120, -170, 240, 170); outline_fill(cr, (180, 120, 80), 6)
    cr.move_to(-160, -160); cr.line_to(0, -330); cr.line_to(160, -160); cr.close_path(); outline_fill(cr, (200, 170, 90), 6)
    cr.set_source_rgba(0, 0, 0, 0.15); cr.set_line_width(4)
    for k in range(6): cr.move_to(-130 + k * 50, -170); cr.line_to(0, -320); cr.stroke()
    rrect(cr, -35, -120, 70, 120, 30); outline_fill(cr, (70, 45, 30), 5)
    cr.restore()

def village(cr, W, H, hor, t):
    g = cairo.LinearGradient(0, 0, 0, hor); g.add_color_stop_rgb(0, 0.5, 0.75, 0.95); g.add_color_stop_rgb(1, 0.98, 0.85, 0.65)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, hor + 600); cr.fill()
    sun(cr, 200, 420, 80); cloud(cr, (500 + t * 12) % 1300 - 150, 330, 0.8)
    rgb(cr, (150, 170, 80)); cr.rectangle(-400, hor, W + 800, 2000); cr.fill()
    banana_tree(cr, 980, hor + 20, 0.9, t)
    hut(cr, 160, hor + 30, 1.0); hut(cr, 560, hor + 10, 0.8); hut(cr, 870, hor + 60, 1.05)
    rgb(cr, (200, 150, 90)); cr.rectangle(-400, hor + 200, W + 800, 2000); cr.fill()

def haha(cr, x, y, s, a=1.0, rot=0.0, txt="HA HA"):
    if s <= 0.01 or a <= 0.01: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.select_font_face("DejaVu Sans", 0, 1); cr.set_font_size(70)
    xb, yb, w, h, _, _ = cr.text_extents(txt)
    rrect(cr, -w / 2 - 30, -h / 2 - 22, w + 60, h + 44, 36); outline_fill(cr, (255, 245, 150), 6, a)
    cr.move_to(-30, h / 2 + 20); cr.line_to(-60, h / 2 + 60); cr.line_to(0, h / 2 + 20); cr.close_path(); outline_fill(cr, (255, 245, 150), 5, a)
    cr.move_to(-w / 2 - xb, h / 2 - 2); cr.set_source_rgba(0.85, 0.2, 0.2, a); cr.show_text(txt)
    cr.restore()

def microscope(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    rrect(cr, -110, -40, 220, 40, 12); outline_fill(cr, (60, 60, 70), 5)
    cr.move_to(40, -40); cr.curve_to(110, -150, 90, -260, 20, -320); cr.set_source_rgb(*INK); cr.set_line_width(36); cr.stroke_preserve()
    rgb(cr, (90, 90, 100)); cr.set_line_width(24); cr.stroke()
    rrect(cr, -90, -170, 140, 22, 6); outline_fill(cr, (200, 200, 210), 4)
    cr.save(); cr.translate(-10, -300); cr.rotate(-0.35)
    rrect(cr, -26, -150, 52, 190, 10); outline_fill(cr, (230, 230, 240), 5)
    rrect(cr, -18, -190, 36, 50, 6); outline_fill(cr, (60, 60, 70), 4)
    cr.restore()
    cr.restore()

def lake_map(cr, W, H, t, rings=0.0, xs=0):
    rgb(cr, (225, 205, 150)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    cr.set_source_rgba(0.5, 0.35, 0.2, 0.2); cr.set_line_width(3)
    for k in range(20): cr.move_to(-400, k * 120); cr.line_to(W + 400, k * 120); cr.stroke()
    # Lake Victoria blob
    cr.move_to(540, 700); cr.curve_to(820, 640, 960, 860, 900, 1080); cr.curve_to(860, 1300, 650, 1360, 560, 1260)
    cr.curve_to(470, 1170, 420, 980, 450, 860); cr.curve_to(470, 760, 500, 710, 540, 700); cr.close_path()
    outline_fill(cr, (90, 150, 210), 7)
    cr.select_font_face("DejaVu Sans", 0, 1); cr.set_font_size(40); cr.set_source_rgba(1, 1, 1, 0.9)
    cr.move_to(560, 980); cr.show_text("LAKE"); cr.move_to(540, 1030); cr.show_text("VICTORIA")
    cx, cy = 380, 1050
    for k in range(4):
        r = (rings * 700 - k * 170)
        if r > 0:
            cr.set_source_rgba(0.9, 0.2, 0.2, max(0, 0.6 - r / 1300)); cr.set_line_width(12); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.stroke()
    cr.arc(cx, cy, 22, 0, 2 * math.pi); outline_fill(cr, (230, 40, 40), 5)
    rnd = random.Random(4)
    pts = [(cx + rnd.uniform(-330, 300), cy + rnd.uniform(-520, 560)) for _ in range(14)]
    for k, (px, py) in enumerate(pts[:xs]):
        if 450 < px < 900 and 720 < py < 1300: px -= 330
        cr.save(); cr.translate(px, py)
        cr.rectangle(-30, -30, 60, 45); outline_fill(cr, (240, 230, 210), 4)
        cr.move_to(-38, -30); cr.line_to(0, -60); cr.line_to(38, -30); cr.close_path(); outline_fill(cr, (170, 70, 50), 4)
        cr.set_source_rgb(0.9, 0.1, 0.1); cr.set_line_width(9); cr.set_line_cap(1)
        cr.move_to(-34, -50); cr.line_to(34, 18); cr.move_to(34, -50); cr.line_to(-34, 18); cr.stroke()
        cr.restore()

def tz_flag(cr, x, top, s, t=0.0):
    """Tanganyika 1961 flag: green with a horizontal black band edged in gold, on a pole."""
    cr.save(); cr.translate(x, top); cr.scale(s, s)
    rgb(cr, (200, 200, 200)); cr.rectangle(-10, 0, 20, 900); outline_fill(cr, (200, 200, 205), 4)
    cr.arc(0, -10, 18, 0, 2 * math.pi); outline_fill(cr, (230, 190, 70), 4)
    wv = lambda xx: 14 * math.sin(xx / 70 + t * 5)
    def band(y0, y1, col):
        cr.move_to(10, y0 + wv(0))
        for xx in range(0, 421, 20): cr.line_to(10 + xx, y0 + wv(xx) * xx / 420)
        for xx in range(420, -1, -20): cr.line_to(10 + xx, y1 + wv(xx) * xx / 420)
        cr.close_path(); rgb(cr, col); cr.fill()
    band(20, 300, (30, 140, 70)); band(130, 190, (240, 200, 40)); band(142, 178, (20, 20, 20))
    cr.move_to(10, 20)
    for xx in range(0, 421, 20): cr.line_to(10 + xx, 20 + wv(xx) * xx / 420)
    for xx in range(420, -1, -20): cr.line_to(10 + xx, 300 + wv(xx) * xx / 420)
    cr.close_path(); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    cr.restore()

def books(cr, x, base, s, n=6):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cols = [(170, 50, 45), (50, 90, 140), (60, 120, 70), (200, 160, 60), (110, 70, 120), (200, 90, 40)]
    for k in range(n):
        off = 10 * math.sin(k * 2.1)
        rrect(cr, -110 + off, -45 * (k + 1), 220, 42, 6); outline_fill(cr, cols[k % len(cols)], 4)
    cr.restore()

def zigzag(cr, x0, y0, x1, y1, a=1.0, t=0.0, col=(1.0, 0.85, 0.2)):
    n = 7; cr.move_to(x0, y0)
    for k in range(1, n + 1):
        f = k / n; px = x0 + (x1 - x0) * f; py = y0 + (y1 - y0) * f
        if k < n:
            nx, ny = -(y1 - y0), (x1 - x0); L = math.hypot(nx, ny) or 1
            o = 26 * (1 if k % 2 else -1) * (1 + 0.3 * math.sin(t * 20 + k))
            px += nx / L * o; py += ny / L * o
        cr.line_to(px, py)
    cr.set_source_rgba(0.1, 0.05, 0.0, a); cr.set_line_width(16); cr.stroke_preserve()
    cr.set_source_rgba(*col, a); cr.set_line_width(8); cr.stroke()
