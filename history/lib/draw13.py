"""London Beer Flood drawings: brewery, wooden vat with iron hoops, beer wave, brick wall, pint, candle, pub sign, gavel, teacup."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK
import draw2
from draw2 import wave

PORTER_D = (40, 20, 10); PORTER_L = (110, 55, 20)

def brewery(cr, W, H, floor=1600, dark=0.0):
    g = cairo.LinearGradient(0, -600, 0, floor)
    g.add_color_stop_rgb(0, 0.30, 0.22, 0.17); g.add_color_stop_rgb(1, 0.48, 0.36, 0.26)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(4)
    for y in range(-600, floor, 70):
        off = (y // 70 % 2) * 70
        for x in range(-400 + off, W + 400, 140): cr.rectangle(x, y, 140, 70); cr.stroke()
    for bx in (-200, 300, 800, 1300):
        rgb(cr, (70, 45, 28)); cr.rectangle(bx - 25, -600, 50, floor + 600); cr.fill()
    rgb(cr, (70, 45, 28)); cr.rectangle(-400, 60, W + 800, 45); cr.fill()
    rgb(cr, (95, 80, 65)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.18); cr.set_line_width(4)
    for x in range(-400, W + 400, 150): cr.move_to(x, floor); cr.line_to(x + (x - 540) * 0.6, 2600); cr.stroke()
    if dark > 0: cr.set_source_rgba(0, 0, 0, dark); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()

def vat(cr, cx, base, w, h, hoop_drop=0.0, crack=0.0, fill=1.0, t=0.0, label=True):
    """wooden vat. hoop_drop 0..1 slides the 3rd hoop down; crack 0..1 splits staves and gushes beer."""
    x = cx - w / 2
    g = cairo.LinearGradient(x, 0, x + w, 0)
    for s, c in ((0, (95, 58, 30)), (0.35, (170, 115, 65)), (1, (80, 48, 25))):
        g.add_color_stop_rgb(s, *[v / 255 for v in c])
    cr.move_to(x, base); cr.line_to(x + w * 0.04, base - h); cr.line_to(x + w * 0.96, base - h); cr.line_to(x + w, base); cr.close_path()
    cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(7); cr.stroke()
    cr.set_source_rgba(0, 0, 0, 0.3); cr.set_line_width(4)
    n = 12
    for k in range(1, n):
        xb = x + w * k / n; xt = x + w * 0.04 + w * 0.92 * k / n
        cr.move_to(xb, base); cr.line_to(xt, base - h); cr.stroke()
    ellipse(cr, cx, base - h, w * 0.46, 22); outline_fill(cr, (120, 80, 45), 6)
    if fill > 0:
        ellipse(cr, cx, base - h, w * 0.42 * fill, 16 * fill); rgb(cr, (235, 225, 200)); cr.fill()
    rnd = random.Random(3)
    for k in range(6):
        yy = base - h + (k + 0.5) * h / 6
        if k == 2: yy = yy + hoop_drop * (base - yy - 20)
        f = (base - yy) / h
        hw = w / 2 - w * 0.04 * f
        cr.rectangle(cx - hw - 6, yy - 14, 2 * hw + 12, 28)
        outline_fill(cr, (70, 72, 78) if not (k == 2 and hoop_drop > 0) else (150, 60, 50), 5)
        for r in range(8):
            cr.set_source_rgb(0.2, 0.2, 0.22); cr.arc(cx - hw + (2 * hw) * r / 7, yy, 4, 0, 2 * math.pi); cr.fill()
    if label:
        rrect(cr, cx - 120, base - h * 0.5 - 40, 240, 80, 10); outline_fill(cr, (235, 220, 180), 5)
        cr.set_source_rgb(*INK); cr.select_font_face("Serif", 0, 1); cr.set_font_size(46)
        e = cr.text_extents("PORTER"); cr.move_to(cx - e[2] / 2 - e[0], base - h * 0.5 + 16); cr.show_text("PORTER")
    if crack > 0:
        cr.set_source_rgb(*INK); cr.set_line_width(9)
        for s in range(5):
            px, py = cx + rnd.uniform(-w * 0.35, w * 0.35), base - h * rnd.uniform(0.15, 0.7)
            cr.move_to(px, py)
            for i in range(int(7 * crack)):
                px += rnd.uniform(-25, 25); py += rnd.uniform(-50, 50); cr.line_to(px, py)
            cr.stroke()
        if crack > 0.5:
            a = min(1.0, (crack - 0.5) / 0.4)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            for k in range(5):
                gx = cx + (k - 2) * w * 0.2
                def gp():
                    cr.move_to(gx, base - h * 0.4)
                    cr.curve_to(gx + 30 * a * (k - 2), base - h * 0.3, gx + 160 * a * (k - 2), base - h * 0.2, gx + 240 * a * (k - 2), base)
                gp(); cr.set_source_rgb(*INK); cr.set_line_width(80 * a + 18); cr.stroke()
                gp(); cr.set_source_rgb(*[v / 255 for v in PORTER_L]); cr.set_line_width(80 * a + 8); cr.stroke()
                gp(); cr.set_source_rgba(1, 0.95, 0.85, 0.7); cr.set_line_width(12); cr.stroke()
            # flying stave splinters
            for k in range(10):
                ang = rnd.uniform(0, 6.28); d = a * rnd.uniform(100, 380)
                cr.save(); cr.translate(cx + math.cos(ang) * d, base - h * 0.45 + math.sin(ang) * d); cr.rotate(ang + t * 4)
                rrect(cr, -40, -9, 80, 18, 5); outline_fill(cr, (150, 100, 55), 4); cr.restore()

def beer_wave(cr, fx, b, h, t, W, back_x=-600, depth_behind=0.4):
    wave(cr, fx, b, h, t, W, back_x, depth_behind)
    # foam on the crest
    rnd = random.Random(1)
    for k in range(16):
        u = k / 15
        px = fx - 0.75 * h + u * 1.1 * h
        py = b - (0.62 + 0.4 * math.sin(min(1, u * 1.15) * math.pi * 0.62)) * h
        r = 26 + rnd.random() * 18 + 4 * math.sin(t * 6 + k)
        cr.set_source_rgb(*INK); cr.arc(px, py, r + 5, 0, 2 * math.pi); cr.fill()
    for k in range(16):
        u = k / 15
        px = fx - 0.75 * h + u * 1.1 * h
        py = b - (0.62 + 0.4 * math.sin(min(1, u * 1.15) * math.pi * 0.62)) * h
        rnd2 = random.Random(k)
        r = 26 + rnd2.random() * 18 + 4 * math.sin(t * 6 + k)
        rgb(cr, (245, 238, 220)); cr.arc(px, py, r, 0, 2 * math.pi); cr.fill()

def beer_floor(cr, W, y, depth, t):
    cr.move_to(-400, y - depth)
    for x in range(-400, W + 401, 30): cr.line_to(x, y - depth - 7 * math.sin(x * 0.02 + t * 3))
    cr.line_to(W + 400, y + 900); cr.line_to(-400, y + 900); cr.close_path()
    g = cairo.LinearGradient(0, y - depth, 0, y + 400)
    g.add_color_stop_rgb(0, *[v / 255 for v in PORTER_L]); g.add_color_stop_rgb(1, *[v / 255 for v in PORTER_D])
    cr.set_source(g); cr.fill()
    cr.set_source_rgba(1, 0.95, 0.85, 0.8)
    for x in range(-400, W + 401, 60):
        cr.arc(x + 20 * math.sin(t * 2 + x), y - depth - 7 * math.sin(x * 0.02 + t * 3), 12, 0, 2 * math.pi); cr.fill()

def brick_wall(cr, x0, x1, base, h, broken=0.0, t=0.0, seed=4):
    """brick wall; broken>0 knocks a hole in the middle and throws bricks."""
    rnd = random.Random(seed)
    bw, bh = 90, 45
    cx = (x0 + x1) / 2
    rows = int(h // bh)
    for r in range(rows):
        y = base - (r + 1) * bh
        off = (r % 2) * bw / 2
        xx = x0 - off
        while xx < x1:
            d = math.hypot(xx + bw / 2 - cx, (y - (base - h * 0.45)) * 1.3)
            hole = broken * 520
            col = [(150, 70, 52), (128, 62, 48), (170, 92, 66)][rnd.randint(0, 2)]
            if d > hole:
                cr.rectangle(max(x0, xx), y, min(bw, x1 - max(x0, xx)), bh); outline_fill(cr, col, 4)
            elif broken > 0:
                a = rnd.uniform(-0.8, 0.8); sp = rnd.uniform(500, 1100)
                k = min(1.2, broken * 1.6)
                px = xx + math.sin(a) * sp * k + (xx - cx) * k
                py = y - math.cos(a) * sp * k * 0.6 + 1600 * k * k * 0.6
                cr.save(); cr.translate(px, py); cr.rotate(a * 6 * k)
                cr.rectangle(-bw / 2, -bh / 2, bw, bh); outline_fill(cr, col, 4); cr.restore()
            xx += bw

def pint(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-50, -90); cr.line_to(50, -90); cr.line_to(40, 90); cr.line_to(-40, 90); cr.close_path(); outline_fill(cr, PORTER_L, 6)
    ellipse(cr, 0, -90, 56, 26); outline_fill(cr, (245, 238, 220), 5)
    cr.set_source_rgba(1, 1, 1, 0.35); cr.rectangle(-36, -60, 12, 130); cr.fill()
    cr.restore()

def candle(cr, x, y, s, t):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -18, -120, 36, 120, 6); outline_fill(cr, (245, 240, 225), 4)
    fl = 1 + 0.12 * math.sin(t * 17 + x)
    g = cairo.RadialGradient(0, -150, 2, 0, -150, 90)
    g.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.5); g.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
    cr.set_source(g); cr.arc(0, -150, 90, 0, 2 * math.pi); cr.fill()
    cr.move_to(0, -120); cr.curve_to(-16, -135, -6 * fl, -165 * fl, 0, -180 * fl); cr.curve_to(6 * fl, -165 * fl, 16, -135, 0, -120)
    outline_fill(cr, (255, 200, 60), 3)
    cr.restore()

def pub_sign(cr, x, y, s, text="TAVISTOCK ARMS", swing=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(swing); cr.scale(s, s)
    cr.set_source_rgb(*INK); cr.set_line_width(6); cr.move_to(-150, -200); cr.line_to(-150, -110); cr.move_to(150, -200); cr.line_to(150, -110); cr.stroke()
    rrect(cr, -230, -110, 460, 220, 14); outline_fill(cr, (40, 70, 50), 7)
    rrect(cr, -210, -90, 420, 180, 10); cr.set_source_rgb(0.85, 0.7, 0.3); cr.set_line_width(5); cr.stroke()
    cr.set_source_rgb(0.95, 0.85, 0.5); cr.select_font_face("Serif", 0, 1)
    for i, wd in enumerate(text.split()):
        cr.set_font_size(58); e = cr.text_extents(wd); cr.move_to(-e[2] / 2 - e[0], -15 + i * 70); cr.show_text(wd)
    cr.restore()

def gavel(cr, x, y, s, ang=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    rrect(cr, -12, -10, 24, 220, 10); outline_fill(cr, (120, 70, 35), 5)
    rrect(cr, -80, -60, 160, 70, 16); outline_fill(cr, (100, 58, 28), 6)
    cr.restore()

def teacup(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    ellipse(cr, 0, 40, 110, 22); outline_fill(cr, (245, 245, 250), 5)
    cr.move_to(-75, -40); cr.curve_to(-70, 50, 70, 50, 75, -40); cr.close_path(); outline_fill(cr, (245, 245, 250), 6)
    cr.arc(92, -5, 26, -1.4, 1.4); cr.set_source_rgb(*INK); cr.set_line_width(14); cr.stroke()
    cr.arc(92, -5, 26, -1.4, 1.4); cr.set_source_rgb(0.96, 0.96, 0.98); cr.set_line_width(6); cr.stroke()
    ellipse(cr, 0, -40, 75, 16); outline_fill(cr, (170, 110, 60), 5)
    cr.set_source_rgb(0.35, 0.55, 0.8); cr.set_line_width(6)
    cr.move_to(-60, 0); cr.curve_to(-20, 15, 20, 15, 60, 0); cr.stroke()
    cr.restore()

def slum(cr, W, H, base, t, sway=0.0):
    """row of shabby London houses with a grey sky"""
    g = cairo.LinearGradient(0, -600, 0, base)
    g.add_color_stop_rgb(0, 0.55, 0.58, 0.62); g.add_color_stop_rgb(1, 0.82, 0.78, 0.72)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, base + 600); cr.fill()
    cols = [(120, 95, 80), (105, 90, 85), (135, 105, 85), (98, 82, 72), (125, 100, 90)]
    for k, (bx, bw, bh) in enumerate(((-300, 300, 820), (20, 280, 900), (320, 300, 760), (640, 280, 880), (940, 320, 800))):
        cr.save(); cr.translate(bx + bw / 2, base); cr.rotate(sway * (1 if k % 2 else -1) * 0.04); cr.translate(-(bx + bw / 2), -base)
        draw2.building(cr, bx, base, bw, bh, cols[k], seed=k)
        rgb(cr, (80, 60, 50)); cr.rectangle(bx + bw * 0.7, base - bh - 90, 40, 80); cr.fill()
        cr.restore()
    rgb(cr, (115, 105, 95)); cr.rectangle(-400, base, W + 800, 2000); cr.fill()
