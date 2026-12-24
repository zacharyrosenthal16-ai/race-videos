import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, cloud, sun

KHAKI = (150, 135, 85)

def jungle(cr, W, H, floor=1600, t=0.0, dusk=0.0):
    g = cairo.LinearGradient(0, 0, 0, floor)
    g.add_color_stop_rgb(0, 0.45 - 0.2 * dusk, 0.7 - 0.3 * dusk, 0.55 - 0.2 * dusk)
    g.add_color_stop_rgb(1, 0.2, 0.4, 0.25)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    rnd = random.Random(5)
    for layer, (col, n, sc) in enumerate((((40, 95, 55), 9, 1.4), ((30, 80, 45), 7, 1.8))):
        for k in range(n):
            x = rnd.uniform(-200, W + 200); s = sc * rnd.uniform(0.8, 1.2)
            sw = 8 * math.sin(t * 1.5 + k)
            rgb(cr, (90, 70, 45)); cr.rectangle(x - 14 * s, floor - 700 * s, 28 * s, 700 * s); cr.fill()
            for j in range(7):
                a = -math.pi / 2 + (j - 3) * 0.45
                cr.save(); cr.translate(x + sw, floor - 700 * s); cr.rotate(a + math.pi / 2)
                ellipse(cr, 0, -150 * s, 40 * s, 160 * s); rgb(cr, col); cr.fill(); cr.restore()
    rgb(cr, (60, 85, 40)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    for k in range(30):
        x = rnd.uniform(-100, W + 100); y = rnd.uniform(floor, floor + 400)
        cr.save(); cr.translate(x, y); cr.rotate(rnd.uniform(-0.6, 0.6))
        ellipse(cr, 0, 0, 60, 18); rgb(cr, (50, 110, 55)); cr.fill(); cr.restore()

def soldier(cr, x, yg, s, face=1, rifle=True, salute=0.0, age=0.0, shock=0.0, phase=0.0, walk=0.0, ragged=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    sw = math.sin(phase) * 0.5 * walk
    for k, a in ((0, sw), (1, -sw)):
        cr.save(); cr.translate(-24 + 48 * k, -210); cr.rotate(a)
        rrect(cr, -20, 0, 40, 210, 12); outline_fill(cr, KHAKI, 5)
        rrect(cr, -22, 120, 44, 70, 6); outline_fill(cr, (190, 175, 130), 4)
        ellipse(cr, 10, 210, 32, 14); outline_fill(cr, (60, 45, 30), 5); cr.restore()
    cr.move_to(-85, -470); cr.line_to(85, -470); cr.line_to(95, -200); cr.line_to(-95, -200); cr.close_path(); outline_fill(cr, KHAKI, 6)
    if ragged:
        rnd = random.Random(2); cr.set_source_rgba(0.25, 0.2, 0.1, 0.5 * ragged)
        for k in range(8): cr.arc(rnd.uniform(-70, 70), rnd.uniform(-450, -220), rnd.uniform(6, 14), 0, 2 * math.pi); cr.fill()
    rgb(cr, (110, 80, 40)); cr.rectangle(-95, -260, 190, 22); cr.fill()
    for bx in (-50, 50): rrect(cr, bx - 14, -440, 28, 34, 4); outline_fill(cr, (130, 115, 70), 3)
    skin = (230, 195, 155)
    cr.save(); cr.translate(-78, -450); cr.rotate(0.15)
    rrect(cr, -18, 0, 36, 170, 16); outline_fill(cr, KHAKI, 5); cr.arc(0, 175, 19, 0, 2 * math.pi); outline_fill(cr, skin, 4); cr.restore()
    cr.save(); cr.translate(78, -450); cr.rotate(-0.15 - salute * 2.4)
    rrect(cr, -18, 0, 36, 170, 16); outline_fill(cr, KHAKI, 5); cr.arc(0, 175, 19, 0, 2 * math.pi); outline_fill(cr, skin, 4); cr.restore()
    if rifle and not salute:
        cr.save(); cr.translate(60, -260); cr.rotate(-0.35)
        rrect(cr, -9, -330, 18, 330, 4); outline_fill(cr, (100, 70, 40), 4)
        rgb(cr, (60, 60, 65)); cr.rectangle(-5, -420, 10, 120); cr.fill()
        cr.restore()
    cr.arc(0, -540, 68, 0, 2 * math.pi); outline_fill(cr, skin, 6)
    if age:
        cr.set_source_rgba(0.3, 0.25, 0.2, 0.6 * age); cr.set_line_width(3)
        for k in range(3): cr.move_to(-30, -585 + k * 8); cr.line_to(30, -585 + k * 8); cr.stroke()
        cr.set_source_rgba(0.35, 0.3, 0.25, 0.7 * age)
        for k in range(14): cr.arc(-40 + k * 6, -495 + (k % 3) * 4, 3, 0, 2 * math.pi); cr.fill()
    # cap with neck flap
    cr.move_to(-72, -560); cr.curve_to(-72, -640, 72, -640, 72, -560); cr.close_path(); outline_fill(cr, KHAKI, 5)
    cr.move_to(-70, -560); cr.line_to(-82, -490); cr.line_to(-40, -520); cr.close_path(); outline_fill(cr, (175, 160, 110), 4)
    rgb(cr, (200, 40, 40)); cr.arc(0, -600, 9, 0, 2 * math.pi); cr.fill()
    rrect(cr, -10, -572, 95, 18, 6); outline_fill(cr, (120, 105, 65), 4)
    for ex in (-22, 26):
        r = 8 + 6 * shock
        cr.arc(ex, -535, r, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
        cr.arc(ex + 2, -534, 4.5, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(5)
    cr.move_to(-26, -578); cr.line_to(-8, -570); cr.move_to(34, -578); cr.line_to(16, -570); cr.stroke()
    if shock: ellipse(cr, 4, -495, 10, 14); cr.fill()
    else: cr.move_to(-14, -498); cr.line_to(20, -498); cr.stroke()
    cr.restore()

def leaflet(cr, x, y, s, rot):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.rectangle(-70, -45, 140, 90); outline_fill(cr, (250, 245, 225), 4)
    cr.set_source_rgba(0, 0, 0, 0.5); cr.set_line_width(5)
    for k in range(3): cr.move_to(-50, -20 + k * 20); cr.line_to(50 - k * 15, -20 + k * 20); cr.stroke()
    cr.restore()

def leaflet_rain(cr, W, t, t0, n=24, s=1.0):
    rnd = random.Random(11)
    for k in range(n):
        st = t0 + rnd.uniform(-0.8, 1.5)
        if t < st: continue
        kk = t - st; x = rnd.uniform(-50, W + 50) + 60 * math.sin(kk * 2 + k)
        y = -100 + kk * rnd.uniform(250, 420)
        if y < 2000: leaflet(cr, x, y, s * rnd.uniform(0.7, 1.1), math.sin(kk * 3 + k) * 0.8)

def grave(cr, x, base, s, text="ONODA"):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.move_to(-130, 0); cr.line_to(-130, -260); cr.arc(0, -260, 130, math.pi, 0); cr.line_to(130, 0); cr.close_path(); outline_fill(cr, (150, 150, 158), 7)
    cr.set_source_rgb(*INK); cr.select_font_face("Serif", 0, 1); cr.set_font_size(44); cr.move_to(-82, -240); cr.show_text(text)
    cr.set_font_size(40); cr.move_to(-70, -170); cr.show_text("1959")
    rgb(cr, (70, 110, 50)); cr.rectangle(-160, -20, 320, 20); cr.fill()
    cr.restore()

def year_card(cr, x, y, s, year):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -150, -110, 300, 220, 16); outline_fill(cr, (250, 250, 245), 7)
    rgb(cr, (200, 40, 40)); cr.rectangle(-150, -110, 300, 60); cr.fill()
    cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(96); cr.move_to(-118, 70); cr.show_text(str(year))
    cr.restore()

def adventurer(cr, x, yg, s, face=1, phase=0.0, walk=0.0, wave=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    sw = math.sin(phase) * 0.5 * walk
    for k, a in ((0, sw), (1, -sw)):
        cr.save(); cr.translate(-22 + 44 * k, -200); cr.rotate(a)
        rrect(cr, -18, 0, 36, 200, 12); outline_fill(cr, (60, 80, 140), 5)
        ellipse(cr, 10, 200, 32, 14); outline_fill(cr, (110, 70, 40), 5); cr.restore()
    rrect(cr, -150, -470, 110, 230, 20); outline_fill(cr, (200, 110, 50), 5)
    cr.move_to(-80, -460); cr.line_to(80, -460); cr.line_to(90, -200); cr.line_to(-90, -200); cr.close_path(); outline_fill(cr, (220, 70, 60), 6)
    cr.save(); cr.translate(75, -440); cr.rotate(-0.15 - wave * 2.6)
    rrect(cr, -17, 0, 34, 160, 15); outline_fill(cr, (220, 70, 60), 5); cr.arc(0, 165, 18, 0, 2 * math.pi); outline_fill(cr, (235, 200, 160), 4); cr.restore()
    cr.arc(0, -530, 64, 0, 2 * math.pi); outline_fill(cr, (235, 200, 160), 6)
    cr.arc(0, -545, 66, math.pi * 1.02, math.pi * 1.98); cr.close_path(); rgb(cr, (30, 25, 25)); cr.fill()
    for ex in (-22, 24):
        cr.arc(ex, -530, 7, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()
    cr.set_line_width(5); cr.move_to(-16, -498); cr.curve_to(0, -486, 14, -486, 26, -498); cr.stroke()
    cr.restore()

def panda(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ellipse(cr, 0, 40, 70, 60); outline_fill(cr, (250, 250, 250), 5)
    cr.arc(0, -40, 55, 0, 2 * math.pi); outline_fill(cr, (250, 250, 250), 5)
    for ex in (-38, 38): cr.arc(ex, -85, 20, 0, 2 * math.pi); rgb(cr, (30, 30, 30)); cr.fill()
    for ex in (-20, 20):
        ellipse(cr, ex, -45, 13, 17); rgb(cr, (30, 30, 30)); cr.fill()
        cr.arc(ex, -47, 4, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill()
    ellipse(cr, 0, -22, 8, 6); rgb(cr, (30, 30, 30)); cr.fill()
    cr.restore()

def yeti(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ellipse(cr, 0, 30, 75, 95); outline_fill(cr, (235, 240, 248), 5)
    cr.arc(0, -85, 50, 0, 2 * math.pi); outline_fill(cr, (235, 240, 248), 5)
    ellipse(cr, 0, -78, 30, 26); rgb(cr, (150, 170, 200)); cr.fill()
    for ex in (-12, 12): cr.arc(ex, -84, 5, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(-10, -66); cr.line_to(10, -66); cr.stroke()
    cr.restore()

def question_box(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -80, -80, 160, 160, 18); outline_fill(cr, (255, 250, 235), 6)
    cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(130); cr.move_to(-38, 46); cr.show_text("?")
    cr.restore()

def bookstore(cr, W, H, floor=1550):
    rgb(cr, (120, 85, 55)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    rnd = random.Random(3)
    for row in range(6):
        y = 150 + row * 230
        rgb(cr, (80, 55, 35)); cr.rectangle(-400, y + 180, W + 800, 24); cr.fill()
        x = -380
        while x < W + 380:
            w = rnd.uniform(28, 55); h = rnd.uniform(130, 180)
            rgb(cr, rnd.choice([(170, 50, 45), (50, 90, 140), (60, 120, 70), (200, 160, 60), (110, 70, 120)]))
            cr.rectangle(x, y + 180 - h, w - 4, h); cr.fill(); x += w
    rgb(cr, (95, 65, 45)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()

def old_major(cr, x, yg, s, face=1, point=0.0, t=0.0, suit=(70, 75, 85)):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    for k in range(2):
        rrect(cr, -40 + 46 * k, -200, 34, 200, 12); outline_fill(cr, (60, 60, 70), 5)
        ellipse(cr, -22 + 46 * k + 10, 0, 32, 14); outline_fill(cr, (30, 25, 25), 5)
    cr.move_to(-85, -450); cr.line_to(85, -450); cr.line_to(95, -190); cr.line_to(-95, -190); cr.close_path(); outline_fill(cr, suit, 6)
    rgb(cr, (240, 240, 235)); cr.move_to(-25, -450); cr.line_to(0, -390); cr.line_to(25, -450); cr.close_path(); cr.fill()
    cr.save(); cr.translate(75, -430); cr.rotate(-0.15 - point * 1.4)
    rrect(cr, -18, 0, 36, 165, 16); outline_fill(cr, suit, 5); cr.arc(0, 170, 19, 0, 2 * math.pi); outline_fill(cr, (230, 195, 160), 4); cr.restore()
    cr.arc(0, -520, 66, 0, 2 * math.pi); outline_fill(cr, (230, 195, 160), 6)
    cr.arc(0, -540, 68, math.pi * 1.15, math.pi * 1.85); cr.set_source_rgb(0.8, 0.8, 0.82); cr.set_line_width(14); cr.stroke()
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    for gx in (-24, 28): cr.arc(gx, -525, 17, 0, 2 * math.pi); cr.stroke()
    cr.move_to(-7, -525); cr.line_to(11, -525); cr.stroke()
    for gx in (-24, 28): cr.arc(gx + 2, -524, 5, 0, 2 * math.pi); cr.fill()
    cr.move_to(-16, -486); cr.curve_to(0, -478, 14, -478, 26, -486); cr.stroke()
    cr.restore()

def plane(cr, x, y, s, t):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ellipse(cr, 0, 0, 260, 50); outline_fill(cr, (235, 235, 240), 6)
    cr.move_to(-40, -10); cr.line_to(-120, -150); cr.line_to(0, -150); cr.line_to(60, -10); cr.close_path(); outline_fill(cr, (210, 215, 225), 5)
    cr.move_to(-40, 10); cr.line_to(-120, 150); cr.line_to(0, 150); cr.line_to(60, 10); cr.close_path(); outline_fill(cr, (200, 205, 215), 5)
    cr.move_to(-230, -10); cr.line_to(-270, -100); cr.line_to(-200, -100); cr.line_to(-170, -10); cr.close_path(); outline_fill(cr, (210, 215, 225), 5)
    for k in range(5): cr.arc(-120 + k * 50, -10, 12, 0, 2 * math.pi); rgb(cr, (120, 170, 220)); cr.fill()
    rgb(cr, (200, 40, 40)); cr.arc(60, 0, 22, 0, 2 * math.pi); cr.fill()
    cr.restore()

def coconut(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.arc(0, 0, 50, 0, 2 * math.pi); outline_fill(cr, (110, 75, 45), 5)
    for ex, ey in ((-12, -10), (12, -10), (0, 10)): cr.arc(ex, ey, 6, 0, 2 * math.pi); rgb(cr, (60, 40, 25)); cr.fill()
    cr.restore()
