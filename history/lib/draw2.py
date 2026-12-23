import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random, sys

import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, cloud, sun, puff

def sky2(cr, W, horizon, top=(150, 180, 205), bot=(225, 215, 195)):
    g = cairo.LinearGradient(0, -600, 0, horizon)
    g.add_color_stop_rgb(0, *[c / 255 for c in top]); g.add_color_stop_rgb(1, *[c / 255 for c in bot])
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, horizon + 600); cr.fill()

def street(cr, W, H, y):
    rgb(cr, (120, 112, 104)); cr.rectangle(-400, y, W + 800, H - y + 900); cr.fill()
    rgb(cr, (150, 140, 128)); cr.rectangle(-400, y, W + 800, 40); cr.fill()  # sidewalk
    cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(3)
    for r in range(8):
        yy = y + 70 + r * 46
        cr.move_to(-400, yy); cr.line_to(W + 400, yy); cr.stroke()
        off = (r % 2) * 40
        for x in range(-400 + off, W + 400, 80):
            cr.move_to(x, yy - 46); cr.line_to(x, yy); cr.stroke()

BRICK = [(150, 70, 52), (128, 62, 48), (170, 92, 66), (110, 80, 70)]
def building(cr, x, base, w, h, col, seed=0, lit=False):
    rnd = random.Random(seed)
    cr.rectangle(x, base - h, w, h); outline_fill(cr, col, 5)
    rgb(cr, (min(255, col[0] + 30), min(255, col[1] + 25), min(255, col[2] + 20)))
    cr.rectangle(x - 10, base - h - 22, w + 20, 26); cr.fill()
    cr.set_source_rgba(*INK, 1); cr.set_line_width(4); cr.rectangle(x - 10, base - h - 22, w + 20, 26); cr.stroke()
    cols = max(2, int(w // 95)); rows = max(2, int((h - 120) // 130))
    for r in range(rows):
        for c in range(cols):
            wx = x + (w / cols) * (c + 0.5) - 26; wy = base - h + 45 + r * 130
            rrect(cr, wx, wy, 52, 80, 6); outline_fill(cr, (250, 225, 160) if (lit and rnd.random() < 0.4) else (60, 70, 85), 4)
            rgb(cr, (235, 225, 210)); cr.rectangle(wx - 6, wy + 80, 64, 8); cr.fill()
    # door
    rrect(cr, x + w / 2 - 35, base - 120, 70, 120, 10); outline_fill(cr, (70, 45, 30), 4)

def elevated(cr, x0, x1, y, bend=None, bottom=1380):
    # girder deck with columns; bend(x) returns vertical sag
    def sag(x): return bend(x) if bend else 0
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for x in range(int(x0), int(x1) + 1, 240):
        cr.move_to(x, y + 70 + sag(x)); cr.line_to(x + sag(x) * 0.4, bottom)
        cr.set_source_rgb(*INK); cr.set_line_width(30); cr.stroke_preserve(); rgb(cr, (70, 85, 80)); cr.set_line_width(20); cr.stroke()
    cr.move_to(x0, y + sag(x0))
    for x in range(int(x0), int(x1) + 1, 20): cr.line_to(x, y + sag(x))
    for x in range(int(x1), int(x0) - 1, -20): cr.line_to(x, y + 70 + sag(x))
    cr.close_path(); outline_fill(cr, (80, 98, 92), 6)
    cr.set_source_rgba(0, 0, 0, 0.35); cr.set_line_width(3)
    for x in range(int(x0), int(x1), 40):
        cr.move_to(x, y + 8 + sag(x)); cr.line_to(x + 20, y + 62 + sag(x + 20)); cr.stroke()

def train(cr, x, y, w=420):
    rrect(cr, x, y - 150, w, 150, 18); outline_fill(cr, (140, 40, 35), 6)
    for i in range(int(w // 80)):
        rrect(cr, x + 22 + i * 80, y - 125, 52, 55, 6); outline_fill(cr, (230, 210, 150), 3)
    rgb(cr, (60, 30, 25)); cr.rectangle(x, y - 160, w, 14); cr.fill()

def tank(cr, cx, base, w, h, crack=0.0, t=0.0):
    x = cx - w / 2
    g = cairo.LinearGradient(x, 0, x + w, 0)
    for s, c in ((0, (70, 78, 82)), (0.35, (130, 140, 145)), (1, (55, 60, 64))):
        g.add_color_stop_rgb(s, *[v / 255 for v in c])
    cr.rectangle(x, base - h, w, h); cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    ellipse(cr, cx, base - h, w / 2, 26); outline_fill(cr, (100, 108, 112), 6)
    cr.set_source_rgba(0, 0, 0, 0.35)
    for r in range(1, 7):
        yy = base - h + r * h / 7
        cr.set_line_width(3); cr.move_to(x, yy); cr.line_to(x + w, yy); cr.stroke()
        for k in range(14):
            cr.arc(x + 12 + k * (w - 24) / 13, yy - 8, 3.5, 0, 2 * math.pi); cr.fill()
    if crack > 0:
        rnd = random.Random(5)
        cr.set_source_rgb(*INK); cr.set_line_width(7)
        for s in range(4):
            px, py = cx + rnd.uniform(-w * 0.3, w * 0.3), base - h * rnd.uniform(0.2, 0.6)
            cr.move_to(px, py)
            for i in range(int(8 * crack)):
                px += rnd.uniform(-30, 30); py += rnd.uniform(-45, 45); cr.line_to(px, py)
            cr.stroke()
        # gush
        if crack > 0.6:
            a = (crack - 0.6) / 0.4
            for k in range(5):
                gx = cx + (k - 2) * w * 0.2
                cr.set_line_cap(cairo.LINE_CAP_ROUND)
                def gp():
                    cr.move_to(gx, base - h * 0.35)
                    cr.curve_to(gx + 30 * a * (k - 2), base - h * 0.25, gx + 140 * a * (k - 2), base - h * 0.2, gx + 200 * a * (k - 2), base)
                gp(); cr.set_source_rgb(*INK); cr.set_line_width(70 * a + 18); cr.stroke()
                gp(); cr.set_source_rgb(0.36, 0.17, 0.06); cr.set_line_width(70 * a + 8); cr.stroke()
                gp(); cr.set_source_rgba(1, 0.8, 0.5, 0.45); cr.set_line_width(10); cr.stroke()
        # flying rivets
        for k in range(10):
            ang = rnd.uniform(0, 6.28); d = crack * rnd.uniform(80, 260)
            cr.set_source_rgb(0.3, 0.3, 0.3); cr.arc(cx + math.cos(ang) * d, base - h * 0.45 + math.sin(ang) * d, 7, 0, 2 * math.pi); cr.fill()

MOL_D = (52, 24, 10); MOL_L = (128, 62, 22)
def wave(cr, fx, b, h, t, W, back_x=-600, depth_behind=0.4):
    wob = math.sin(t * 5) * 0.03 * h
    def path():
        cr.move_to(back_x, b + 20)
        cr.line_to(back_x, b - depth_behind * h)
        cr.curve_to(fx - 0.9 * h, b - 0.55 * h, fx - 0.55 * h, b - 1.0 * h + wob, fx - 0.1 * h, b - 1.02 * h + wob)
        cr.curve_to(fx + 0.2 * h, b - 1.03 * h, fx + 0.42 * h, b - 0.9 * h, fx + 0.4 * h, b - 0.66 * h)
        cr.curve_to(fx + 0.33 * h, b - 0.72 * h, fx + 0.22 * h, b - 0.76 * h, fx + 0.1 * h, b - 0.68 * h)
        cr.curve_to(fx - 0.02 * h, b - 0.58 * h, fx - 0.02 * h, b - 0.3 * h, fx + 0.12 * h, b - 0.14 * h)
        cr.curve_to(fx + 0.25 * h, b - 0.02 * h, fx + 0.4 * h, b, fx + 0.55 * h, b + 20)
        cr.close_path()
    path()
    g = cairo.LinearGradient(0, b - h, 0, b)
    g.add_color_stop_rgb(0, 0.62, 0.33, 0.12); g.add_color_stop_rgb(0.45, *[v / 255 for v in MOL_L]); g.add_color_stop_rgb(1, *[v / 255 for v in MOL_D])
    cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(7); cr.stroke()
    # hollow under the curl
    cr.move_to(fx + 0.1 * h, b - 0.66 * h); cr.curve_to(fx + 0.02 * h, b - 0.55 * h, fx + 0.02 * h, b - 0.33 * h, fx + 0.12 * h, b - 0.2 * h)
    cr.curve_to(fx - 0.1 * h, b - 0.3 * h, fx - 0.12 * h, b - 0.55 * h, fx + 0.1 * h, b - 0.66 * h); cr.close_path()
    cr.set_source_rgba(0.12, 0.05, 0.02, 0.7); cr.fill()
    # glossy lip highlight
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(fx - 0.55 * h, b - 0.93 * h + wob); cr.curve_to(fx - 0.3 * h, b - 1.0 * h, fx + 0.1 * h, b - 1.0 * h, fx + 0.3 * h, b - 0.86 * h)
    cr.set_source_rgba(1, 0.82, 0.55, 0.7); cr.set_line_width(14); cr.stroke()
    for k in range(7):
        x = fx - 0.25 * h - k * 160 + (t * 260) % 160
        if x < back_x + 40: continue
        y = b - 0.45 * h - (k % 3) * 0.12 * h
        cr.move_to(x, y); cr.curve_to(x + 40, y - 18, x + 90, y - 18, x + 130, y); cr.set_source_rgba(1, 0.8, 0.5, 0.35); cr.set_line_width(9); cr.stroke()
    # splashes from lip
    rnd = random.Random(int(t * 10))
    for k in range(9):
        a = (t * 1.8 + k * 0.11) % 1.0
        sx = fx + 0.35 * h + a * 0.35 * h + (k % 3) * 25; sy = b - 0.8 * h + a * a * 0.8 * h - (k % 4) * 30
        cr.set_source_rgb(*[v / 255 for v in MOL_D]); cr.arc(sx, sy, 14 - k % 3 * 3, 0, 2 * math.pi); cr.fill()
    for k in range(6):
        a = (t * 2.4 + k * 0.17) % 1.0
        cr.set_source_rgba(*[v / 255 for v in MOL_L], 1 - a)
        cr.arc(fx + 0.5 * h + a * 140, b - a * 120 + 10, 18 * (1 - a) + 6, 0, 2 * math.pi); cr.fill()

def goo_floor(cr, W, y, depth, t):
    cr.move_to(-400, y - depth)
    for x in range(-400, W + 401, 30): cr.line_to(x, y - depth - 6 * math.sin(x * 0.02 + t * 2))
    cr.line_to(W + 400, y + 900); cr.line_to(-400, y + 900); cr.close_path()
    g = cairo.LinearGradient(0, y - depth, 0, y + 400)
    g.add_color_stop_rgb(0, *[v / 255 for v in MOL_L]); g.add_color_stop_rgb(1, *[v / 255 for v in MOL_D])
    cr.set_source(g); cr.fill()

def person(cr, x, yg, s, face=1, coat=(50, 55, 70), hat="cap", run=0.0, phase=0.0, sniff=0.0, look_up=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    sw = math.sin(phase) * (0.2 + 0.6 * run)
    for k, a in ((0, sw), (1, -sw)):
        cr.save(); cr.translate(-14 + 28 * k, -160); cr.rotate(a)
        rrect(cr, -16, 0, 32, 135, 14); outline_fill(cr, (60, 58, 62) if k == 0 else (75, 72, 78), 5)
        rrect(cr, -18, 128, 48, 28, 12); outline_fill(cr, (35, 28, 24), 5)
        cr.restore()
    cr.save(); cr.rotate(0.18 * run)
    rrect(cr, -52, -330, 104, 190, 30); outline_fill(cr, coat, 6)
    for arm_a, ex in ((-sw * 1.2, -48), (sw * 1.2, 48)):
        cr.save(); cr.translate(ex, -300); cr.rotate(arm_a + (0.0 if ex < 0 else 0)); rrect(cr, -15, 0, 30, 120, 14); outline_fill(cr, coat, 5)
        cr.arc(0, 128, 14, 0, 2 * math.pi); outline_fill(cr, (240, 196, 158), 4); cr.restore()
    cr.save(); cr.translate(0, -375); cr.rotate(-0.25 * look_up)
    cr.arc(0, 0, 46, 0, 2 * math.pi); outline_fill(cr, (240, 196, 158), 6)
    cr.set_source_rgb(*INK)
    if sniff > 0:
        cr.set_line_width(4)
        for ex in (-6, 22): cr.move_to(ex, -6); cr.curve_to(ex + 5, -10, ex + 10, -10, ex + 14, -6); cr.stroke()
        cr.arc(30, 14, 7, 0, 2 * math.pi); cr.stroke()
    else:
        for ex in (0, 24): ellipse(cr, ex, -5 - 3 * run, 5, 7 + 3 * run); cr.fill()
        if run > 0: ellipse(cr, 14, 22, 8, 10); cr.fill()
        else:
            cr.set_line_width(4); cr.move_to(4, 20); cr.curve_to(10, 26, 18, 26, 24, 20); cr.stroke()
    if hat == "cap":
        cr.move_to(-46, -18); cr.curve_to(-40, -60, 40, -60, 46, -18); cr.close_path(); outline_fill(cr, (90, 85, 80), 5)
        cr.move_to(20, -24); cr.curve_to(50, -26, 70, -18, 72, -12); cr.line_to(30, -14); cr.close_path(); outline_fill(cr, (80, 75, 70), 4)
    elif hat == "bowler":
        cr.move_to(-36, -24); cr.curve_to(-36, -78, 36, -78, 36, -24); cr.close_path(); outline_fill(cr, (30, 30, 34), 5)
        ellipse(cr, 0, -24, 58, 11); outline_fill(cr, (30, 30, 34), 5)
    elif hat == "fire":
        cr.move_to(-50, -20); cr.curve_to(-44, -76, 44, -76, 50, -20); cr.close_path(); outline_fill(cr, (40, 40, 44), 5)
        ellipse(cr, -10, -18, 70, 12); outline_fill(cr, (40, 40, 44), 5)
        rgb(cr, (220, 180, 60)); cr.arc(0, -48, 10, 0, 2 * math.pi); cr.fill()
    cr.restore(); cr.restore(); cr.restore()

def scent(cr, x, y, t, a=1.0):
    cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        ph = (t * 0.8 + k * 0.33) % 1.0
        cr.set_source_rgba(1, 0.75, 0.35, a * math.sin(ph * math.pi))
        xx = x + (k - 1) * 70; yy = y - ph * 220
        cr.move_to(xx, yy)
        for i in range(1, 8): cr.line_to(xx + 18 * math.sin(i * 1.2 + t * 4), yy - i * 18)
        cr.stroke()
