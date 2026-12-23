import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random, sys

import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, cloud, sun, sky, hills, ground
from draw10 import kansas, clinic, money, bill

GREEN = (120, 255, 110)

def mansion(cr, W, H, floor=1500, tint=0.0):
    rgb(cr, (120, 40, 50)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(1, 0.85, 0.5, 0.15)
    for x in range(-400, W + 400, 110):
        for y in range(-600, floor, 110):
            ellipse(cr, x + (y // 110 % 2) * 55, y, 16, 24); cr.fill()
    rgb(cr, (90, 55, 35)); cr.rectangle(-400, floor - 40, W + 800, 40); cr.fill()
    rgb(cr, (110, 70, 45)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.15); cr.set_line_width(4)
    for y in range(floor + 60, 2400, 70): cr.move_to(-400, y); cr.line_to(W + 400, y); cr.stroke()
    # framed painting
    rrect(cr, 380, 380, 320, 380, 8); outline_fill(cr, (200, 160, 70), 10)
    rgb(cr, (70, 110, 90)); cr.rectangle(410, 410, 260, 320); cr.fill()
    if tint:
        cr.set_source_rgba(0.3, 1.0, 0.3, 0.18 * tint); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()

def glow(cr, x, y, r, a=1.0, col=(0.4, 1.0, 0.35)):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, 0.55 * a); g.add_color_stop_rgba(1, *col, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()

def bottle(cr, x, y, s, t=0.0, rot=0.0, lit=1.0, label=True):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    glow(cr, 0, -90, 220, lit * (0.8 + 0.2 * math.sin(t * 6)))
    rrect(cr, -22, -230, 44, 70, 8); outline_fill(cr, (110, 80, 60), 5)
    cr.move_to(-30, -170); cr.line_to(30, -170); cr.curve_to(70, -140, 70, -120, 70, -100); cr.line_to(70, 0); cr.line_to(-70, 0); cr.line_to(-70, -100); cr.curve_to(-70, -120, -70, -140, -30, -170); cr.close_path()
    outline_fill(cr, (150, 240, 140), 6)
    cr.set_source_rgba(0.3, 1.0, 0.3, 0.6); cr.rectangle(-64, -80, 128, 76); cr.fill()
    rnd = random.Random(1)
    for k in range(6):
        ph = (t * 0.8 + k / 6) % 1.0
        cr.set_source_rgba(1, 1, 1, 0.7 * (1 - ph)); cr.arc(rnd.uniform(-45, 45), -10 - ph * 90, 5, 0, 2 * math.pi); cr.fill()
    if label:
        rrect(cr, -52, -140, 104, 50, 4); outline_fill(cr, (250, 245, 225), 3)
        cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(19); cr.move_to(-45, -108); cr.show_text("RADITHOR")
    cr.restore()

def tycoon(cr, x, yg, s, face=1, jaw=0.0, glow_a=0.0, drink=0.0, t=0.0, teeth=1.0, sad=False, sick=0.0, wave=0.0, bottle_hand=True, club=False, holes=0.0, swing=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    if glow_a: glow(cr, 0, -520, 430, glow_a)
    # legs
    for k in range(2):
        rrect(cr, -48 + 56 * k, -220, 40, 220, 14); outline_fill(cr, (45, 45, 55), 5)
        ellipse(cr, -28 + 56 * k + 10, 0, 36, 15); outline_fill(cr, (25, 20, 20), 5)
    # body suit
    cr.move_to(-95, -470); cr.line_to(95, -470); cr.curve_to(115, -360, 110, -260, 100, -200); cr.line_to(-100, -200); cr.curve_to(-110, -260, -115, -360, -95, -470); cr.close_path()
    outline_fill(cr, (50, 55, 75), 6)
    cr.move_to(-30, -470); cr.line_to(0, -380); cr.line_to(30, -470); cr.close_path(); rgb(cr, (250, 250, 250)); cr.fill()
    cr.move_to(-22, -462); cr.line_to(0, -450); cr.line_to(22, -462); cr.line_to(22, -438); cr.line_to(0, -450); cr.line_to(-22, -438); cr.close_path(); outline_fill(cr, (180, 30, 40), 3)
    rgb(cr, (240, 200, 60)); cr.set_line_width(4); cr.move_to(-60, -330); cr.curve_to(-30, -310, 0, -320, 10, -340); cr.stroke()
    skin = (240, 200, 165)
    if sick: skin = tuple(int(c * (1 - sick) + g * sick) for c, g in zip(skin, (190, 210, 160)))
    # back arm (wave)
    cr.save(); cr.translate(-85, -450); cr.rotate(0.12 + wave * 2.3)
    rrect(cr, -20, 0, 40, 175, 18); outline_fill(cr, (50, 55, 75), 5); cr.arc(0, 180, 22, 0, 2 * math.pi); outline_fill(cr, skin, 4); cr.restore()
    # front arm with bottle/club
    cr.save(); cr.translate(85, -450); a = -0.12 - drink * 2.5 - swing
    cr.rotate(a)
    rrect(cr, -20, 0, 40, 175, 18); outline_fill(cr, (50, 55, 75), 5); cr.arc(0, 180, 22, 0, 2 * math.pi); outline_fill(cr, skin, 4)
    if bottle_hand: bottle(cr, 0, 230, 0.55, t, rot=math.pi * 0.9 * drink + (0 if drink else 0), lit=1.0, label=False)
    if club:
        cr.set_source_rgb(*INK); cr.set_line_width(12); cr.move_to(0, 180); cr.line_to(0, 470); cr.stroke()
        rgb(cr, (190, 190, 200)); cr.set_line_width(6); cr.move_to(0, 180); cr.line_to(0, 470); cr.stroke()
        rrect(cr, -10, 450, 60, 30, 6); outline_fill(cr, (170, 170, 180), 4)
    cr.restore()
    # head
    hx, hy = 0, -560
    cr.arc(hx, hy, 92, 0, 2 * math.pi); outline_fill(cr, skin, 6)
    cr.arc(hx, hy - 8, 94, math.pi * 1.02, math.pi * 1.98); cr.close_path(); rgb(cr, (40, 30, 25)); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(4); cr.move_to(-40, hy - 80); cr.curve_to(-10, hy - 92, 20, hy - 92, 50, hy - 76); cr.stroke()
    # ears
    ellipse(cr, -90, hy + 5, 16, 24); outline_fill(cr, skin, 4)
    # eyes
    for ex in (-28, 36):
        if sad:
            cr.set_source_rgb(*INK); cr.set_line_width(5); cr.move_to(ex - 14, hy - 18); cr.line_to(ex + 14, hy - 12); cr.stroke()
        cr.arc(ex, hy - 5, 14, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
        cr.arc(ex + 3, hy - 4, 7, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()
    if holes:
        cr.set_source_rgba(0.1, 0.1, 0.1, 0.8 * holes)
        for hxx, hyy, r in ((-40, hy - 60, 9), (10, hy - 70, 7), (50, hy - 45, 8)): cr.arc(hxx, hyy, r, 0, 2 * math.pi); cr.fill()
    # nose
    ellipse(cr, 18, hy + 20, 14, 12); outline_fill(cr, tuple(max(0, c - 20) for c in skin), 4)
    # mustache
    cr.move_to(-30, hy + 42); cr.curve_to(-10, hy + 28, 10, hy + 28, 0, hy + 40); cr.curve_to(10, hy + 28, 40, hy + 28, 60, hy + 42); cr.curve_to(40, hy + 52, 10, hy + 50, 0, hy + 46); cr.curve_to(-10, hy + 50, -20, hy + 52, -30, hy + 42)
    rgb(cr, (40, 30, 25)); cr.fill()
    # jaw (detachable)
    if jaw < 1.0:
        jy = jaw * 900; jr = jaw * 1.2
        cr.save(); cr.translate(10, hy + 58 + jy); cr.rotate(jr)
        if jaw > 0:
            cr.set_source_rgb(*INK); cr.move_to(-60, 0); cr.curve_to(-55, 55, 55, 55, 60, 0); cr.close_path(); cr.fill()
        cr.move_to(-64, -4); cr.curve_to(-58, 62, 58, 62, 64, -4); cr.close_path(); outline_fill(cr, skin, 5)
        if teeth > 0:
            for k in range(int(4 * teeth)):
                rgb(cr, (255, 255, 250)); cr.rectangle(-36 + k * 18, -4, 14, 14); cr.fill()
        cr.restore()
        if jaw > 0:
            # hole where jaw was (cartoon black mouth)
            cr.move_to(-54, hy + 54); cr.curve_to(-40, hy + 80, 60, hy + 80, 74, hy + 54); cr.close_path(); rgb(cr, (60, 20, 20)); cr.fill()
    else:
        cr.move_to(-54, hy + 54); cr.curve_to(-40, hy + 80, 60, hy + 80, 74, hy + 54); cr.close_path(); rgb(cr, (60, 20, 20)); cr.fill()
    cr.restore()

def falling_jaw(cr, x, y, s, rot, skin=(240, 200, 165)):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-64, -4); cr.curve_to(-58, 62, 58, 62, 64, -4); cr.close_path(); outline_fill(cr, skin, 5)
    for k in range(4): rgb(cr, (255, 255, 250)); cr.rectangle(-36 + k * 18, -4, 14, 14); cr.fill()
    cr.restore()

def tooth(cr, x, y, s, rot):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-20, -25); cr.curve_to(-25, 10, -15, 30, -8, 30); cr.line_to(0, 10); cr.line_to(8, 30); cr.curve_to(15, 30, 25, 10, 20, -25); cr.curve_to(10, -32, -10, -32, -20, -25)
    outline_fill(cr, (255, 255, 245), 4); cr.restore()

def horse(cr, x, yg, s, face=1, t=0.0, glow_a=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    if glow_a: glow(cr, 40, -260, 280, glow_a)
    for lx in (-110, -70, 70, 110):
        rrect(cr, lx - 14, -200, 28, 200, 10); outline_fill(cr, (140, 90, 55), 5)
        rgb(cr, (50, 40, 35)); cr.rectangle(lx - 15, -22, 30, 22); cr.fill()
    ellipse(cr, 0, -240, 170, 80); outline_fill(cr, (150, 95, 60), 6)
    cr.move_to(-165, -260); cr.curve_to(-230, -240, -230, -140, -200, -110); cr.set_source_rgb(*INK); cr.set_line_width(16); cr.stroke()
    cr.save(); cr.translate(140, -280); cr.rotate(-0.6)
    rrect(cr, -30, -170, 70, 190, 30); outline_fill(cr, (150, 95, 60), 6)
    cr.restore()
    cr.save(); cr.translate(250, -400); cr.rotate(0.35)
    ellipse(cr, 0, 0, 90, 46); outline_fill(cr, (150, 95, 60), 6)
    cr.arc(-20, -18, 8, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()
    cr.move_to(-60, -40); cr.line_to(-50, -85); cr.line_to(-30, -42); cr.close_path(); outline_fill(cr, (150, 95, 60), 4)
    cr.restore()
    cr.set_source_rgb(*INK); cr.set_line_width(14)
    cr.move_to(110, -350); cr.curve_to(150, -400, 200, -440, 210, -450); cr.stroke()
    cr.restore()

def skull_xray(cr, x, y, s, holes=0.0, jaw_gone=0.0, t=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -330, -420, 660, 780, 20); outline_fill(cr, (20, 30, 45), 8)
    cr.set_source_rgba(0.75, 0.9, 1.0, 0.85); cr.set_line_width(10)
    cr.arc(0, -80, 210, math.pi * 0.8, math.pi * 2.2); cr.stroke()
    cr.move_to(-170, 50); cr.curve_to(-150, 130, -90, 150, -60, 160); cr.stroke(); cr.move_to(170, 50); cr.curve_to(150, 130, 90, 150, 60, 160); cr.stroke()
    for ex in (-80, 80):
        ellipse(cr, ex, -40, 55, 50); cr.stroke()
    cr.move_to(0, 20); cr.line_to(-25, 80); cr.line_to(25, 80); cr.close_path(); cr.stroke()
    if jaw_gone < 1:
        cr.set_source_rgba(0.75, 0.9, 1.0, 0.85 * (1 - jaw_gone))
        cr.move_to(-140, 190); cr.curve_to(-120, 330, 120, 330, 140, 190); cr.stroke()
        for k in range(8): cr.rectangle(-90 + k * 23, 170, 16, 28); cr.stroke()
    else:
        cr.set_source_rgba(1, 0.4, 0.4, 0.8); cr.set_dash([18, 12]); cr.move_to(-140, 190); cr.curve_to(-120, 330, 120, 330, 140, 190); cr.stroke(); cr.set_dash([])
    if holes:
        for hx, hy, r in ((-90, -220, 26), (60, -240, 20), (140, -150, 22), (-150, -120, 16)):
            cr.set_source_rgba(0, 0, 0, holes); cr.arc(hx, hy, r * holes, 0, 2 * math.pi); cr.fill()
            cr.set_source_rgba(1, 0.4, 0.4, holes); cr.set_line_width(5); cr.arc(hx, hy, r * holes + 6, 0, 2 * math.pi); cr.stroke()
    cr.restore()

def radiation_symbol(cr, x, y, r, a=1.0):
    cr.save(); cr.translate(x, y)
    cr.set_source_rgba(1, 0.85, 0.1, a); cr.arc(0, 0, r, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0.1, 0.1, 0.1, a); cr.arc(0, 0, r * 0.18, 0, 2 * math.pi); cr.fill()
    for k in range(3):
        a0 = -math.pi / 2 + k * 2 * math.pi / 3 - 0.5
        cr.move_to(math.cos(a0) * r * 0.26, math.sin(a0) * r * 0.26)
        cr.arc(0, 0, r * 0.85, a0, a0 + 1.0); cr.arc_negative(0, 0, r * 0.26, a0 + 1.0, a0); cr.close_path(); cr.fill()
    cr.restore()

def coffin(cr, x, y, s, open_=0.0, glow_a=0.0, t=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    if glow_a: glow(cr, 0, 0, 450, glow_a * (0.8 + 0.2 * math.sin(t * 5)))
    pts = [(-110, -330), (110, -330), (170, -170), (120, 330), (-120, 330), (-170, -170)]
    cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]; cr.close_path(); outline_fill(cr, (130, 135, 145), 8)
    cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(6)
    cr.move_to(-90, -300); cr.line_to(-140, -170); cr.line_to(-100, 300); cr.stroke()
    cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(70); cr.move_to(-62, 10); cr.show_text("LEAD")
    radiation_symbol(cr, 0, 150, 70)
    cr.restore()

def graveyard(cr, W, H, hor, t, night=1.0):
    g = cairo.LinearGradient(0, 0, 0, hor); g.add_color_stop_rgb(0, 0.08, 0.1, 0.22); g.add_color_stop_rgb(1, 0.25, 0.25, 0.4)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, hor + 600); cr.fill()
    cr.set_source_rgb(0.95, 0.95, 0.85); cr.arc(820, 400, 90, 0, 2 * math.pi); cr.fill()
    rnd = random.Random(4)
    for k in range(40):
        cr.set_source_rgba(1, 1, 1, 0.5 + 0.5 * math.sin(t * 2 + k)); cr.arc(rnd.uniform(0, W), rnd.uniform(0, hor - 300), 3, 0, 2 * math.pi); cr.fill()
    rgb(cr, (40, 60, 40)); cr.rectangle(-400, hor, W + 800, 2000); cr.fill()
    for gx, gs in ((120, 0.8), (380, 0.6), (950, 0.75)):
        cr.save(); cr.translate(gx, hor + 60); cr.scale(gs, gs)
        cr.move_to(-70, 0); cr.line_to(-70, -170); cr.arc(0, -170, 70, math.pi, 0); cr.line_to(70, 0); cr.close_path(); outline_fill(cr, (140, 140, 150), 6)
        cr.set_source_rgb(*INK); cr.set_line_width(6); cr.move_to(-30, -150); cr.line_to(30, -150); cr.move_to(0, -190); cr.line_to(0, -90); cr.stroke()
        cr.restore()

def scientist(cr, x, yg, s, face=1, shovel=0.0, t=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    for k in range(2):
        rrect(cr, -40 + 46 * k, -200, 34, 200, 12); outline_fill(cr, (60, 60, 70), 5)
    cr.move_to(-80, -440); cr.line_to(80, -440); cr.line_to(95, -170); cr.line_to(-95, -170); cr.close_path(); outline_fill(cr, (250, 250, 250), 6)
    cr.arc(0, -510, 66, 0, 2 * math.pi); outline_fill(cr, (240, 200, 165), 6)
    cr.arc(0, -520, 68, math.pi * 1.05, math.pi * 1.95); cr.close_path(); rgb(cr, (110, 80, 50)); cr.fill()
    rgb(cr, (200, 230, 255)); rrect(cr, -50, -535, 100, 34, 10); cr.fill(); cr.set_source_rgb(*INK); cr.set_line_width(4); rrect(cr, -50, -535, 100, 34, 10); cr.stroke()
    cr.save(); cr.translate(60, -420); cr.rotate(-0.4 - shovel * 0.8)
    rrect(cr, -18, 0, 36, 160, 16); outline_fill(cr, (250, 250, 250), 5)
    # geiger counter
    rrect(cr, -45, 150, 90, 70, 10); outline_fill(cr, (230, 200, 60), 5)
    cr.set_source_rgb(*INK); cr.arc(0, 185, 20, math.pi, 2 * math.pi); cr.stroke()
    a = math.pi * 1.5 + 0.6 * math.sin(t * 25)
    cr.move_to(0, 185); cr.line_to(18 * math.cos(a), 185 + 18 * math.sin(a)); cr.stroke()
    cr.restore(); cr.restore()

def newspaper(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.rectangle(-380, -470, 760, 940); outline_fill(cr, (245, 240, 225), 8)
    cr.set_source_rgb(*INK); cr.select_font_face("Serif", 0, 1); cr.set_font_size(78); cr.move_to(-330, -380); cr.show_text("THE JOURNAL")
    cr.set_line_width(5); cr.move_to(-350, -350); cr.line_to(350, -350); cr.stroke()
    cr.set_source_rgba(0, 0, 0, 0.25)
    for k in range(9): cr.rectangle(-340, 40 + k * 44, 320 if k % 3 else 280, 18); cr.fill(); cr.rectangle(20, 40 + k * 44, 320, 18); cr.fill()
    cr.restore()
