"""Tarrare (the man who ate everything) drawings: tarrare, apple, cork, stone, basket, milk_jug, spy_box,
fairground, army_camp, general, prussian, gallows, golden_fork, egg, pills, scale_sign, xray_body, hourglass, whip_lines."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK

SKIN = (236, 196, 160)
HAIR = (190, 90, 40)
SHIRT = (215, 200, 165)
PANTS = (110, 80, 55)
FR_BLUE = (40, 60, 140)
PR_BLUE = (30, 35, 60)
GOLD = (235, 190, 60)

def _eye(cr, x, y, shock, sad):
    cr.set_source_rgb(*INK)
    if shock > 0:
        cr.arc(x, y, 13, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
        cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke(); cr.arc(x, y, 5, 0, 2 * math.pi); cr.fill()
    else:
        ellipse(cr, x, y, 7, 8); cr.fill()
        if sad > 0:
            cr.set_line_width(5); cr.move_to(x - 14, y - 14 + (8 if x > 0 else -2)); cr.line_to(x + 14, y - 14 + (-2 if x > 0 else 8)); cr.stroke()

def tarrare(cr, x, yg, s, face=1, mouth=0.0, cheeks=0.0, t=0.0, chew=0.0, shock=0.0, sad=0.0, sweat=0.0,
            disguise=False, arms_up=0.0, hold=None, run=0.0, phase=0.0, rope=False, apples=0):
    """Skinny young showman with wild red hair and a huge stretchy mouth. ~700*s tall.
    mouth 0..1 opens jaw; cheeks 0..1 balloons cheeks; chew animates; apples = apples visible in cheeks."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    m = min(1.0, max(0.0, mouth + (0.25 * (0.5 + 0.5 * math.sin(t * 14)) if chew > 0 else 0)))
    # legs
    sw = math.sin(t * 12 + phase) * 0.5 * run
    for k, a in enumerate((sw, -sw)):
        cr.save(); cr.translate(-20 + 40 * k, -230); cr.rotate(a)
        rrect(cr, -15, 0, 30, 225, 12); outline_fill(cr, PANTS, 5)
        ellipse(cr, 10, 228, 30, 12); outline_fill(cr, (60, 40, 30), 5)
        cr.restore()
    # skinny torso (ragged shirt)
    cr.move_to(-62, -470); cr.line_to(62, -470); cr.line_to(56, -225)
    for k in range(6): cr.line_to(56 - (k + 1) * 112 / 6 + (10 if k % 2 == 0 else 0), -225 + (14 if k % 2 == 0 else 0))
    cr.close_path(); outline_fill(cr, SHIRT, 6)
    rgb(cr, PANTS); cr.rectangle(-55, -250, 110, 18); cr.fill()
    # ribs hint
    cr.set_source_rgba(*INK, 0.35); cr.set_line_width(3)
    for k in range(3): cr.move_to(-30, -420 + k * 30); cr.curve_to(-10, -412 + k * 30, 10, -412 + k * 30, 30, -420 + k * 30); cr.stroke()
    # arms
    for k, sg in enumerate((-1, 1)):
        ang = sg * (0.15 + arms_up * 2.6) + (sw * 0.8 if k == 0 else -sw * 0.8)
        if hold is not None and sg == 1: ang = -1.2
        cr.save(); cr.translate(sg * 58, -455); cr.rotate(-ang if sg == 1 else -ang)
        rrect(cr, -12, 0, 24, 190, 10); outline_fill(cr, SKIN, 4)
        cr.arc(0, 196, 16, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
        cr.restore()
    if rope:
        cr.set_source_rgb(0.75, 0.6, 0.35); cr.set_line_width(12); cr.move_to(-40, -485); cr.curve_to(-20, -470, 20, -470, 40, -485); cr.stroke()
    # neck
    rrect(cr, -15, -510, 30, 50, 8); outline_fill(cr, SKIN, 4)
    # head
    hy = -585
    cw = 68 + 46 * cheeks
    ellipse(cr, 0, hy + 10 * cheeks, cw, 80 + 10 * cheeks); outline_fill(cr, SKIN, 6)
    if cheeks > 0.05:
        cr.set_source_rgba(0.95, 0.4, 0.4, 0.45 * cheeks)
        for sg in (-1, 1): ellipse(cr, sg * (cw - 30), hy + 30, 26, 18); cr.fill()
        # apples bulging in cheeks
        for k in range(min(apples, 12)):
            sg = -1 if k % 2 == 0 else 1; row = k // 4; col = (k // 2) % 2
            cr.set_source_rgba(0.8, 0.2, 0.2, 0.28)
            cr.arc(sg * (cw - 40 - col * 26), hy + 4 + row * 24, 14, 0, 2 * math.pi); cr.fill()
    # hair
    rgb(cr, HAIR)
    for k in range(9):
        a = math.pi + k * math.pi / 8
        cr.move_to(math.cos(a) * 60, hy - 30 + math.sin(a) * 60)
        cr.line_to(math.cos(a) * 92, hy - 34 + math.sin(a) * 88 + (8 if k % 2 else -8))
        cr.line_to(math.cos(a + 0.2) * 60, hy - 30 + math.sin(a + 0.2) * 60); cr.close_path(); cr.fill()
    cr.arc(0, hy - 30, 62, math.pi, 2 * math.pi); cr.fill()
    if disguise:
        ellipse(cr, 0, hy - 70, 110, 22); outline_fill(cr, (150, 120, 70), 5)
        cr.move_to(-60, hy - 72); cr.curve_to(-55, hy - 150, 55, hy - 150, 60, hy - 72); cr.close_path(); outline_fill(cr, (150, 120, 70), 5)
    # eyes
    for ex in (-26, 26): _eye(cr, ex, hy - 20, shock, sad)
    # nose
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(4, hy - 8); cr.line_to(10, hy + 12); cr.line_to(0, hy + 14); cr.stroke()
    # mouth
    if m > 0.05:
        mw = 30 + 34 * m + 30 * cheeks; mh = 8 + 64 * m
        ellipse(cr, 0, hy + 44 + mh * 0.4, mw, mh); outline_fill(cr, (110, 20, 30), 5)
        rgb(cr, (250, 250, 240))
        for k in range(-2, 3): cr.rectangle(k * mw * 0.3 - 6, hy + 44 + mh * 0.4 - mh + 3, 12, 10); cr.fill()
        if m > 0.4: rgb(cr, (220, 90, 100)); ellipse(cr, 0, hy + 44 + mh * 0.85, mw * 0.5, mh * 0.25); cr.fill()
    else:
        cr.set_line_width(5)
        if sad > 0: cr.move_to(-20, hy + 52); cr.curve_to(-6, hy + 40, 6, hy + 40, 20, hy + 52)
        else: cr.move_to(-24, hy + 42); cr.curve_to(-8, hy + 56, 8, hy + 56, 24, hy + 42)
        cr.stroke()
    if sweat > 0:
        cr.set_source_rgba(0.5, 0.8, 1.0, 0.9)
        for k, (sx, sy) in enumerate(((-78, -40), (80, -10))):
            yy = hy + sy + ((t * 60 + k * 20) % 40)
            cr.move_to(sx, yy - 14); cr.curve_to(sx + 9, yy, sx + 7, yy + 9, sx, yy + 9); cr.curve_to(sx - 7, yy + 9, sx - 9, yy, sx, yy - 14); cr.fill()
    cr.restore()

def apple(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(0, -28); cr.curve_to(30, -46, 52, -10, 40, 18); cr.curve_to(30, 44, 8, 40, 0, 34)
    cr.curve_to(-8, 40, -30, 44, -40, 18); cr.curve_to(-52, -10, -30, -46, 0, -28); cr.close_path(); outline_fill(cr, (215, 40, 45), 5)
    cr.set_source_rgba(1, 1, 1, 0.5); ellipse(cr, -18, -10, 8, 12); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(6); cr.move_to(0, -28); cr.line_to(4, -48); cr.stroke()
    cr.move_to(6, -42); cr.curve_to(20, -58, 34, -50, 32, -44); cr.curve_to(22, -38, 12, -40, 6, -42); outline_fill(cr, (80, 170, 60), 3)
    cr.restore()

def cork(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-22, -30); cr.line_to(22, -30); cr.line_to(17, 30); cr.line_to(-17, 30); cr.close_path(); outline_fill(cr, (200, 150, 90), 5)
    cr.set_source_rgba(0.4, 0.25, 0.1, 0.6)
    for (dx, dy) in ((-8, -12), (6, 2), (-4, 16), (9, -20)): cr.arc(dx, dy, 3, 0, 2 * math.pi); cr.fill()
    cr.restore()

def stone(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-36, 8); cr.curve_to(-40, -24, -6, -34, 18, -26); cr.curve_to(42, -18, 44, 16, 26, 26); cr.curve_to(4, 36, -30, 30, -36, 8)
    cr.close_path(); outline_fill(cr, (140, 140, 150), 5)
    cr.set_source_rgba(1, 1, 1, 0.3); ellipse(cr, -10, -12, 12, 6); cr.fill()
    cr.restore()

def basket(cr, x, y, s, n=7):
    """Wicker basket heaped with n apples; (x, y) = bottom centre."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    pos = [(-60, -110), (0, -118), (60, -110), (-30, -150), (30, -150), (0, -185), (-85, -95), (85, -95)]
    for k in range(min(n, len(pos))): apple(cr, pos[k][0], pos[k][1], 0.85)
    cr.move_to(-120, -100); cr.line_to(120, -100); cr.line_to(95, 0); cr.line_to(-95, 0); cr.close_path(); outline_fill(cr, (190, 140, 70), 6)
    cr.set_source_rgba(*INK, 0.45); cr.set_line_width(3)
    for k in range(1, 4): yy = -100 + k * 25; cr.move_to(-120 + k * 6, yy); cr.line_to(120 - k * 6, yy); cr.stroke()
    for k in range(-4, 5): cr.move_to(k * 26, -100); cr.line_to(k * 21, 0); cr.stroke()
    cr.restore()

def milk_jug(cr, x, y, s, level=1.0, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-50, -160); cr.line_to(50, -160); cr.curve_to(80, -100, 80, -20, 60, 0); cr.line_to(-60, 0)
    cr.curve_to(-80, -20, -80, -100, -50, -160); cr.close_path(); outline_fill(cr, (175, 120, 75), 6)
    cr.set_source_rgb(*INK); cr.set_line_width(14); cr.arc(78, -90, 36, -1.2, 1.2); cr.stroke()
    cr.set_source_rgb(0.68, 0.46, 0.29); cr.set_line_width(7); cr.arc(78, -90, 36, -1.2, 1.2); cr.stroke()
    if level > 0.02:
        ellipse(cr, 0, -160, 48, 12); outline_fill(cr, (250, 250, 245), 4)
    rgb(cr, (250, 250, 245)); cr.rectangle(-40, -110, 80, 30); cr.fill()
    cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(26)
    cr.move_to(-30, -86); cr.show_text("MILK")
    cr.restore()

def spy_box(cr, x, y, s, rot=0.0, open_=0.0, paper=0.0, stamp=None):
    """Small wooden courier box (x, y = centre). open_ lifts lid, paper pulls the note out."""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    if paper > 0:
        cr.save(); cr.translate(0, -40 - 120 * paper); cr.rotate(-0.1 * paper)
        rrect(cr, -70, -90, 140, 130, 6); outline_fill(cr, (250, 240, 210), 5)
        cr.set_source_rgba(*INK, 0.6); cr.set_line_width(4)
        for k in range(4): cr.move_to(-50, -60 + k * 24); cr.line_to(50 - (k % 2) * 25, -60 + k * 24); cr.stroke()
        if stamp:
            cr.save(); cr.rotate(-0.25); cr.set_source_rgba(0.85, 0.1, 0.1, 0.9); cr.set_line_width(6)
            rrect(cr, -78, -40, 156, 50, 6); cr.stroke(); cr.select_font_face("Sans", 0, 1); cr.set_font_size(34)
            e = cr.text_extents(stamp); cr.move_to(-e[2] / 2 - e[0], -2); cr.show_text(stamp); cr.restore()
        cr.restore()
    rrect(cr, -70, -40, 140, 80, 8); outline_fill(cr, (160, 105, 55), 6)
    cr.set_source_rgba(*INK, 0.35); cr.set_line_width(3)
    for k in range(3): cr.move_to(-60, -20 + k * 20); cr.line_to(60, -16 + k * 20); cr.stroke()
    cr.save(); cr.translate(-70, -40); cr.rotate(-1.2 * open_)
    rrect(cr, 0, -16, 140, 20, 6); outline_fill(cr, (180, 120, 65), 5)
    cr.restore()
    cr.set_source_rgb(0.9, 0.75, 0.3); cr.arc(0, -10, 8, 0, 2 * math.pi); cr.fill()
    cr.restore()

def fairground(cr, W, H, floor=1500, t=0.0):
    """Striped show tent interior with bunting and a wooden stage floor."""
    for k in range(-6, 16):
        rgb(cr, (200, 40, 50) if k % 2 == 0 else (245, 230, 200))
        cr.move_to(540, -400); cr.line_to(k * 110 - 300, floor); cr.line_to((k + 1) * 110 - 300, floor); cr.close_path(); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.18); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    for row, yy in enumerate((260, 520)):
        cr.set_source_rgb(*INK); cr.set_line_width(4)
        cr.move_to(-100, yy); cr.curve_to(300, yy + 90, 780, yy + 90, W + 100, yy); cr.stroke()
        for k in range(14):
            px = -60 + k * 90; py = yy + 90 * 0.75 * math.sin(math.pi * (px + 100) / (W + 200)) + 4 * math.sin(t * 3 + k)
            cr.move_to(px - 26, py); cr.line_to(px + 26, py); cr.line_to(px, py + 48); cr.close_path()
            outline_fill(cr, [(250, 200, 60), (60, 140, 220), (90, 190, 90)][(k + row) % 3], 3)
    rgb(cr, (150, 95, 50)); cr.rectangle(-400, floor, W + 800, H - floor + 600); cr.fill()
    cr.set_source_rgba(*INK, 0.35); cr.set_line_width(3)
    for k in range(8): cr.move_to(-400, floor + 30 + k * 60); cr.line_to(W + 400, floor + 30 + k * 60); cr.stroke()

def army_camp(cr, W, H, hor=1300, t=0.0, dusk=0.0):
    """Revolutionary army camp: sky, hills, canvas tents and a French tricolour."""
    top = (120 - 60 * dusk, 170 - 90 * dusk, 220 - 100 * dusk); bot = (240, 210 - 50 * dusk, 170 - 40 * dusk)
    g = cairo.LinearGradient(0, -600, 0, hor)
    g.add_color_stop_rgb(0, *[c / 255 for c in top]); g.add_color_stop_rgb(1, *[c / 255 for c in bot])
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, hor + 600); cr.fill()
    rgb(cr, (110, 140, 90)); cr.move_to(-400, hor)
    for k in range(9): cr.curve_to(-400 + k * 220 + 70, hor - 120, -400 + k * 220 + 150, hor - 120, -400 + (k + 1) * 220, hor)
    cr.line_to(W + 400, H + 600); cr.line_to(-400, H + 600); cr.close_path(); cr.fill()
    rgb(cr, (150, 160, 95)); cr.rectangle(-400, hor, W + 800, H - hor + 600); cr.fill()
    for k, (tx, ts) in enumerate(((120, 0.8), (420, 0.65), (760, 0.75), (1000, 0.6))):
        cr.save(); cr.translate(tx, hor + 20); cr.scale(ts, ts)
        cr.move_to(-150, 0); cr.line_to(0, -220); cr.line_to(150, 0); cr.close_path(); outline_fill(cr, (235, 225, 195), 6)
        cr.move_to(-30, 0); cr.line_to(0, -150); cr.line_to(30, 0); cr.close_path(); outline_fill(cr, (90, 75, 55), 4)
        cr.restore()
    fx, fy = 880, hor - 380
    cr.set_source_rgb(*INK); cr.set_line_width(10); cr.move_to(fx, hor + 10); cr.line_to(fx, fy); cr.stroke()
    for k, c in enumerate(((40, 60, 160), (250, 250, 250), (210, 40, 50))):
        wv = 10 * math.sin(t * 4 + k)
        cr.move_to(fx + k * 60, fy + wv * 0.5); cr.line_to(fx + (k + 1) * 60, fy + wv); cr.line_to(fx + (k + 1) * 60, fy + 120 + wv); cr.line_to(fx + k * 60, fy + 120 + wv * 0.5)
        cr.close_path(); outline_fill(cr, c, 4)

def _soldier_body(cr, coat, trim, hat, face_expr, point, t, whip=0.0):
    for k in range(2):
        rrect(cr, -40 + 46 * k, -220, 34, 220, 12); outline_fill(cr, (235, 235, 230), 5)
        ellipse(cr, -22 + 46 * k + 6, 0, 30, 12); outline_fill(cr, (20, 18, 18), 5)
    cr.move_to(-85, -470); cr.line_to(85, -470); cr.line_to(110, -170); cr.line_to(-110, -170); cr.close_path(); outline_fill(cr, coat, 6)
    rgb(cr, trim); cr.rectangle(-12, -470, 24, 300); cr.fill()
    rgb(cr, (240, 240, 235)); cr.move_to(-85, -250); cr.line_to(85, -250); cr.line_to(85, -230); cr.line_to(-85, -230); cr.close_path(); cr.fill()
    cr.save(); cr.translate(-78, -450); cr.rotate(0.12)
    rrect(cr, -18, 0, 36, 175, 16); outline_fill(cr, coat, 5); cr.arc(0, 180, 18, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    cr.restore()
    ang = -0.15 - point * 1.4 - whip * (1.5 + 1.2 * math.sin(t * 16))
    cr.save(); cr.translate(78, -450); cr.rotate(ang)
    rrect(cr, -18, 0, 36, 175, 16); outline_fill(cr, coat, 5); cr.arc(0, 180, 18, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    if whip > 0:
        cr.set_source_rgb(0.3, 0.2, 0.1); cr.set_line_width(7); cr.move_to(0, 190)
        cr.curve_to(60, 260, -40, 320, 40, 380 + 30 * math.sin(t * 16)); cr.stroke()
    cr.restore()
    cr.arc(0, -535, 64, 0, 2 * math.pi); outline_fill(cr, SKIN, 6)
    cr.set_source_rgb(*INK)
    for ex in (-22, 22):
        ellipse(cr, ex, -540, 6, 7); cr.fill()
        if face_expr == "angry":
            cr.set_line_width(6); cr.move_to(ex - 14, -562 + (-6 if ex < 0 else 6)); cr.line_to(ex + 14, -562 + (6 if ex < 0 else -6)); cr.stroke()
    cr.set_line_width(5)
    if face_expr == "angry": cr.move_to(-18, -490); cr.curve_to(-6, -500, 6, -500, 18, -490)
    else: cr.move_to(-18, -498); cr.curve_to(-6, -486, 6, -486, 18, -498)
    cr.stroke()
    cr.set_line_width(7); cr.move_to(-26, -510); cr.curve_to(-10, -520, 10, -520, 26, -510); cr.stroke()
    if hat == "bicorne":
        cr.move_to(-120, -575); cr.curve_to(-60, -680, 60, -680, 120, -575); cr.curve_to(40, -600, -40, -600, -120, -575); outline_fill(cr, (25, 25, 30), 5)
        rgb(cr, (210, 40, 50)); cr.arc(0, -620, 14, 0, 2 * math.pi); cr.fill()
        rgb(cr, (250, 250, 250)); cr.arc(0, -620, 8, 0, 2 * math.pi); cr.fill()
        rgb(cr, (40, 60, 160)); cr.arc(0, -620, 3, 0, 2 * math.pi); cr.fill()
    else:
        cr.move_to(-90, -580); cr.line_to(0, -640); cr.line_to(90, -580); cr.line_to(0, -600); cr.close_path(); outline_fill(cr, (25, 25, 30), 5)

def general(cr, x, yg, s, face=1, point=0.0, t=0.0):
    """French revolutionary general: blue coat, gold epaulettes, bicorne with cockade."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    _soldier_body(cr, FR_BLUE, (250, 250, 245), "bicorne", "calm", point, t)
    rgb(cr, GOLD)
    for sg in (-1, 1): ellipse(cr, sg * 88, -468, 34, 14); cr.fill()
    cr.set_source_rgb(*GOLD); cr.set_line_width(6)
    for sg in (-1, 1):
        for k in range(4): cr.move_to(sg * (60 + k * 9), -462); cr.line_to(sg * (62 + k * 9), -440); cr.stroke()
    cr.restore()

def prussian(cr, x, yg, s, face=1, point=0.0, whip=0.0, t=0.0, angry=True):
    """Prussian soldier: dark blue coat, red trim, black tricorn."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    _soldier_body(cr, PR_BLUE, (200, 40, 40), "tricorn", "angry" if angry else "calm", point, t, whip)
    cr.restore()

def gallows(cr, x, base, s, noose=1.0, cut=0.0):
    """Wooden gallows, base centre (x, base). Rope hangs at x+200*s; cut 0..1 snaps it."""
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    rrect(cr, -40, -900, 60, 900, 6); outline_fill(cr, (120, 80, 45), 6)
    rrect(cr, -60, -930, 340, 50, 6); outline_fill(cr, (120, 80, 45), 6)
    cr.move_to(20, -700); cr.line_to(150, -880); cr.line_to(185, -880); cr.line_to(20, -650); cr.close_path(); outline_fill(cr, (120, 80, 45), 5)
    rrect(cr, -220, -40, 560, 40, 6); outline_fill(cr, (100, 65, 35), 6)
    if noose > 0:
        cr.set_source_rgb(0.78, 0.62, 0.35); cr.set_line_width(12)
        if cut > 0:
            cr.move_to(240, -880); cr.line_to(240, -700 + 40 * cut); cr.stroke()
        else:
            cr.move_to(240, -880); cr.line_to(240, -600); cr.stroke()
    cr.restore()

def golden_fork(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -12, -10, 24, 220, 10); outline_fill(cr, GOLD, 5)
    cr.move_to(-46, -10); cr.line_to(46, -10); cr.curve_to(46, 20, -46, 20, -46, -10); outline_fill(cr, GOLD, 5)
    for k in range(4): rrect(cr, -44 + k * 26, -140, 14, 134, 6); outline_fill(cr, GOLD, 4)
    cr.set_source_rgba(1, 1, 1, 0.55); cr.rectangle(-6, 30, 5, 150); cr.fill()
    cr.restore()

def egg(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(0, -40); cr.curve_to(28, -40, 34, 10, 30, 22); cr.curve_to(22, 44, -22, 44, -30, 22); cr.curve_to(-34, 10, -28, -40, 0, -40)
    cr.close_path(); outline_fill(cr, (250, 245, 230), 5)
    cr.restore()

def pills(cr, x, y, s, n=7):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rnd = random.Random(4)
    for k in range(n):
        cr.arc(rnd.uniform(-60, 60), rnd.uniform(-20, 20), 15, 0, 2 * math.pi); outline_fill(cr, (120, 85, 50), 4)
    cr.restore()

def potion(cr, x, y, s, col=(140, 60, 40), label="LAUDANUM"):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -20, -170, 40, 50, 6); outline_fill(cr, (150, 110, 70), 5)
    cr.move_to(-22, -125); cr.line_to(22, -125); cr.curve_to(70, -90, 70, 0, 50, 0); cr.line_to(-50, 0); cr.curve_to(-70, 0, -70, -90, -22, -125)
    cr.close_path(); outline_fill(cr, col, 6)
    rgb(cr, (245, 235, 205)); cr.rectangle(-52, -75, 104, 40); cr.fill()
    cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(18 if len(label) > 7 else 22)
    e = cr.text_extents(label); cr.move_to(-e[2] / 2 - e[0], -48); cr.show_text(label)
    cr.restore()

def scale_sign(cr, x, y, s, txt="100 LBS"):
    """Old weighing scale dial with a big readout."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -30, 0, 60, 300, 8); outline_fill(cr, (90, 70, 50), 5)
    cr.arc(0, 0, 130, 0, 2 * math.pi); outline_fill(cr, (230, 200, 120), 7)
    cr.arc(0, 0, 105, 0, 2 * math.pi); outline_fill(cr, (250, 245, 230), 4)
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    for k in range(12):
        a = k * math.pi / 6; cr.move_to(math.cos(a) * 88, math.sin(a) * 88); cr.line_to(math.cos(a) * 100, math.sin(a) * 100); cr.stroke()
    cr.set_source_rgb(0.85, 0.15, 0.15); cr.set_line_width(7); cr.move_to(0, 0); cr.line_to(-55, -55); cr.stroke()
    cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(34)
    e = cr.text_extents(txt); cr.move_to(-e[2] / 2 - e[0], 60); cr.show_text(txt)
    cr.restore()

def xray_body(cr, x, yg, s, k=0.0, t=0.0):
    """Glowing x-ray style silhouette with the courier box travelling down (k 0..1)."""
    cr.save(); cr.translate(x, yg); cr.scale(s, s)
    cr.set_source_rgba(0.35, 0.8, 1.0, 0.25)
    cr.arc(0, -620, 80, 0, 2 * math.pi); cr.fill()
    rrect(cr, -100, -520, 200, 300, 40); cr.fill()
    for sg in (-1, 1): rrect(cr, sg * 30 - 20, -230, 40, 230, 16); cr.fill()
    cr.set_source_rgba(0.75, 0.95, 1.0, 0.9); cr.set_line_width(6)
    cr.arc(0, -620, 80, 0, 2 * math.pi); cr.stroke(); rrect(cr, -100, -520, 200, 300, 40); cr.stroke()
    for j in range(5): cr.move_to(-70, -480 + j * 30); cr.curve_to(-20, -470 + j * 30, 20, -470 + j * 30, 70, -480 + j * 30); cr.stroke()
    # gut path
    cr.set_source_rgba(1.0, 0.85, 0.4, 0.6); cr.set_line_width(14)
    cr.move_to(0, -560); cr.line_to(0, -420); cr.curve_to(60, -400, 60, -350, 0, -340); cr.curve_to(-60, -330, -60, -280, 0, -270); cr.line_to(0, -230); cr.stroke()
    yy = -560 + 330 * k; xx = 40 * math.sin(k * 9) if 0.4 < k < 0.95 else 0
    spy_box(cr, xx, yy, 0.45)
    cr.restore()

def hourglass(cr, x, y, s, k=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -70, -110, 140, 18, 6); outline_fill(cr, (120, 80, 45), 4)
    rrect(cr, -70, 92, 140, 18, 6); outline_fill(cr, (120, 80, 45), 4)
    cr.move_to(-55, -92); cr.line_to(55, -92); cr.line_to(8, 0); cr.line_to(55, 92); cr.line_to(-55, 92); cr.line_to(-8, 0); cr.close_path()
    outline_fill(cr, (220, 240, 250), 5, 0.7)
    rgb(cr, (230, 190, 100))
    tp = 1 - k
    if tp > 0.02: cr.move_to(-45 * tp, -10 - 70 * tp); cr.line_to(45 * tp, -10 - 70 * tp); cr.line_to(0, -6); cr.close_path(); cr.fill()
    cr.move_to(-50 * k, 88); cr.line_to(50 * k, 88); cr.line_to(0, 88 - 70 * k); cr.close_path(); cr.fill()
    cr.restore()

def whip_lines(cr, x, y, t, a=1.0):
    cr.set_source_rgba(1, 1, 1, 0.85 * a); cr.set_line_width(8); cr.set_line_cap(1)
    for k in range(3):
        ph = (t * 4 + k * 0.33) % 1
        cr.move_to(x - 80 + k * 40, y - 60 + ph * 30); cr.line_to(x + 40 + k * 40, y + 20 + ph * 30); cr.stroke()

def dashed_line(cr, x0, x1, y, t=0.0):
    cr.set_source_rgb(0.9, 0.15, 0.15); cr.set_line_width(12); cr.set_dash([40, 26], (t * 60) % 66)
    cr.move_to(x0, y); cr.line_to(x1, y); cr.stroke(); cr.set_dash([])

def ward(cr, W, H, floor=1500):
    """18th-century military hospital ward: stone walls, arched windows, plank floor, cots."""
    rgb(cr, (205, 195, 175)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(*INK, 0.12); cr.set_line_width(3)
    for yy in range(-600, floor, 80):
        cr.move_to(-400, yy); cr.line_to(W + 400, yy); cr.stroke()
    for wx in (180, 540, 900):
        rrect(cr, wx - 90, 560, 180, 380, 90); outline_fill(cr, (170, 205, 230), 6)
        cr.set_source_rgb(*INK); cr.set_line_width(5); cr.move_to(wx, 560); cr.line_to(wx, 940); cr.stroke()
    rgb(cr, (140, 100, 65)); cr.rectangle(-400, floor, W + 800, H - floor + 600); cr.fill()
    cr.set_source_rgba(*INK, 0.3)
    for k in range(-6, 16): cr.move_to(k * 110, floor); cr.line_to(k * 160 - 400, H + 200); cr.stroke()
