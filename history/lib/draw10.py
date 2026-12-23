import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random, sys

import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, cloud, sun, sky, hills, ground
from draw2 import person

def kansas(cr, W, H, hor, t, dusk=0.0):
    sky(cr, W, H, hor)
    if dusk:
        cr.set_source_rgba(0.9, 0.4, 0.2, 0.35 * dusk); cr.rectangle(-400, -600, W + 800, hor + 600); cr.fill()
    sun(cr, 850, hor - 520)
    cloud(cr, (150 + t * 14) % 1400 - 200, hor - 650, 1.0); cloud(cr, (800 + t * 9) % 1400 - 200, hor - 420, 0.7)
    hills(cr, W, hor, 0)
    ground(cr, W, H, hor, col=(214, 175, 90))
    rnd = random.Random(2)
    cr.set_source_rgba(0.6, 0.45, 0.15, 0.5); cr.set_line_width(4)
    for k in range(60):
        x = rnd.uniform(-50, W + 50); y = rnd.uniform(hor + 30, H); h = 20 + (y - hor) * 0.06
        sw = 6 * math.sin(t * 2 + x * 0.01)
        cr.move_to(x, y); cr.line_to(x + sw, y - h); cr.stroke()

def clinic(cr, W, H, floor=1500):
    rgb(cr, (225, 235, 230)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.05)
    for x in range(-400, W + 400, 120): cr.rectangle(x, -600, 60, floor + 600); cr.fill()
    rgb(cr, (170, 150, 125)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(4)
    for x in range(-400, W + 400, 140): cr.move_to(x, floor); cr.line_to(x - 200, 2000); cr.stroke()

def doctor(cr, x, yg, s, face=1, point=0.0, grin=1.0, sweat=0.0, phase=0.0, run=0.0, hold_goat=False, wave_arm=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    sw = math.sin(phase) * (0.15 + 0.6 * run)
    for k, a in ((0, sw), (1, -sw)):
        cr.save(); cr.translate(-22 + 44 * k, -200); cr.rotate(a)
        rrect(cr, -18, 0, 36, 200, 14); outline_fill(cr, (60, 60, 70), 5)
        ellipse(cr, 12, 200, 34, 15); outline_fill(cr, (30, 25, 25), 5); cr.restore()
    # coat
    cr.move_to(-80, -470); cr.line_to(80, -470); cr.line_to(100, -170); cr.line_to(-100, -170); cr.close_path()
    outline_fill(cr, (250, 250, 250), 6)
    rgb(cr, (120, 30, 40)); cr.move_to(0, -470); cr.line_to(-14, -420); cr.line_to(0, -330); cr.line_to(14, -420); cr.close_path(); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(-40, -470); cr.line_to(0, -380); cr.line_to(40, -470); cr.stroke()
    # back arm
    cr.save(); cr.translate(-70, -450); cr.rotate(0.15 + wave_arm * 2.4)
    rrect(cr, -18, 0, 36, 170, 16); outline_fill(cr, (245, 245, 245), 5); cr.arc(0, 175, 20, 0, 2 * math.pi); outline_fill(cr, (240, 200, 165), 4); cr.restore()
    # front arm
    cr.save(); cr.translate(70, -450); cr.rotate(-0.15 - point * 1.35)
    rrect(cr, -18, 0, 36, 170, 16); outline_fill(cr, (245, 245, 245), 5); cr.arc(0, 175, 20, 0, 2 * math.pi); outline_fill(cr, (240, 200, 165), 4); cr.restore()
    # head
    cr.arc(0, -540, 72, 0, 2 * math.pi); outline_fill(cr, (240, 200, 165), 6)
    # hair (slicked)
    cr.arc(0, -560, 74, math.pi * 1.05, math.pi * 1.95); cr.close_path(); rgb(cr, (70, 50, 35)); cr.fill()
    # goatee
    cr.move_to(-26, -495); cr.curve_to(-20, -455, 20, -455, 26, -495); cr.line_to(0, -440); cr.close_path(); rgb(cr, (70, 50, 35)); cr.fill()
    # glasses
    cr.set_source_rgb(*INK); cr.set_line_width(5)
    for gx in (-26, 30): cr.arc(gx, -550, 20, 0, 2 * math.pi); cr.stroke()
    cr.move_to(-6, -550); cr.line_to(10, -550); cr.stroke()
    for gx in (-26, 30): cr.arc(gx + 3, -548, 6, 0, 2 * math.pi); cr.fill()
    # head mirror
    cr.arc(-10, -615, 26, 0, 2 * math.pi); outline_fill(cr, (220, 225, 235), 4)
    cr.set_source_rgba(1, 1, 1, 0.8); cr.arc(-16, -621, 8, 0, 2 * math.pi); cr.fill()
    # mouth
    cr.set_source_rgb(*INK); cr.set_line_width(5)
    if grin > 0.5:
        cr.move_to(-26, -512); cr.curve_to(-10, -492, 20, -492, 34, -514); cr.close_path(); rgb(cr, (255, 255, 255)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.stroke()
    else:
        cr.move_to(-18, -500); cr.curve_to(-5, -512, 15, -512, 26, -500); cr.stroke()
    if sweat:
        rgb(cr, (120, 190, 255)); cr.move_to(70, -600); cr.curve_to(85, -575, 85, -560, 70, -555); cr.curve_to(55, -560, 55, -575, 70, -600); cr.fill()
    cr.restore()

def goat(cr, x, yg, s, face=1, phase=0.0, bleat=0.0, run=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    sw = math.sin(phase) * (0.1 + 0.5 * run)
    for k, (lx, a) in enumerate(((-80, sw), (-50, -sw), (60, -sw), (90, sw))):
        cr.save(); cr.translate(lx, -110); cr.rotate(a); rrect(cr, -10, 0, 20, 110, 8); outline_fill(cr, (235, 230, 220), 4)
        cr.rectangle(-11, 95, 22, 16); rgb(cr, (60, 50, 45)); cr.fill(); cr.restore()
    ellipse(cr, 0, -150, 130, 70); outline_fill(cr, (240, 236, 226), 6)
    cr.move_to(-125, -170); cr.line_to(-165, -200); cr.line_to(-135, -150); cr.close_path(); outline_fill(cr, (240, 236, 226), 4)
    # neck+head
    cr.save(); cr.translate(110, -190); cr.rotate(-0.3 + bleat * 0.3)
    rrect(cr, -20, -80, 50, 100, 20); outline_fill(cr, (240, 236, 226), 5)
    ellipse(cr, 40, -100, 55, 40); outline_fill(cr, (240, 236, 226), 6)
    # horns
    cr.set_source_rgb(*INK); cr.set_line_width(16); cr.move_to(20, -135); cr.curve_to(0, -190, -40, -190, -50, -150); cr.stroke()
    rgb(cr, (170, 150, 120)); cr.set_line_width(9); cr.move_to(20, -135); cr.curve_to(0, -190, -40, -190, -50, -150); cr.stroke()
    ellipse(cr, -10, -110, 30, 12); outline_fill(cr, (225, 215, 200), 4)
    cr.arc(45, -110, 9, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill(); cr.set_source_rgb(*INK); cr.rectangle(40, -112, 12, 5); cr.fill()
    # beard
    cr.move_to(70, -75); cr.line_to(85, -20); cr.line_to(95, -75); cr.close_path(); outline_fill(cr, (220, 215, 205), 4)
    if bleat > 0.3:
        ellipse(cr, 92, -82, 10, 6 + 8 * bleat); cr.set_source_rgb(*INK); cr.fill()
    cr.restore(); cr.restore()

def radio_tower(cr, x, base, s, t, waves=1.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.set_source_rgb(*INK); cr.set_line_width(14)
    cr.move_to(-120, 0); cr.line_to(0, -900); cr.line_to(120, 0); cr.stroke()
    rgb(cr, (200, 60, 50)); cr.set_line_width(8)
    cr.move_to(-120, 0); cr.line_to(0, -900); cr.line_to(120, 0); cr.stroke()
    cr.set_line_width(6)
    for k in range(1, 9):
        y = -k * 100; w = 120 * (1 + y / 900)
        cr.move_to(-w, y); cr.line_to(w, y - 100 if k < 9 else y); cr.stroke()
    cr.arc(0, -910, 22, 0, 2 * math.pi); outline_fill(cr, (255, 220, 80), 5)
    for k in range(4):
        ph = (t * 0.8 + k / 4) % 1.0
        cr.set_source_rgba(1, 1, 1, 0.9 * (1 - ph) * waves); cr.set_line_width(10)
        r = 50 + ph * 480
        cr.arc(0, -910, r, -0.7, 0.7); cr.stroke(); cr.arc(0, -910, r, math.pi - 0.7, math.pi + 0.7); cr.stroke()
    cr.restore()

def station(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.rectangle(-200, -260, 400, 260); outline_fill(cr, (190, 160, 120), 6)
    cr.move_to(-230, -260); cr.line_to(0, -380); cr.line_to(230, -260); cr.close_path(); outline_fill(cr, (130, 70, 55), 6)
    rgb(cr, (255, 255, 255)); cr.rectangle(-150, -220, 300, 70); cr.fill()
    cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(58); cr.move_to(-90, -165); cr.show_text("KFKB")
    rrect(cr, -50, -120, 100, 120, 6); outline_fill(cr, (110, 70, 45), 5)
    cr.restore()

def license_doc(cr, x, y, s, rip=0.0, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    for side in (-1, 1):
        cr.save(); cr.translate(side * rip * 120, side * rip * 30); cr.rotate(side * rip * 0.4)
        cr.move_to(0, -230); cr.line_to(side * 180, -230); cr.line_to(side * 180, 230); cr.line_to(0, 230)
        for k in range(8): cr.line_to(side * (8 if k % 2 else -8) * (1 if rip else 0), 230 - k * 57.5)
        cr.close_path(); outline_fill(cr, (250, 242, 215), 6)
        cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(6)
        for k in range(4): cr.move_to(side * 20, -60 + k * 50); cr.line_to(side * 150, -60 + k * 50); cr.stroke()
        cr.restore()
    if rip < 0.05:
        cr.arc(0, 150, 45, 0, 2 * math.pi); outline_fill(cr, (200, 50, 50), 5)
        cr.set_source_rgb(*INK); cr.select_font_face("Serif", 0, 1); cr.set_font_size(44); cr.move_to(-130, -150); cr.show_text("MEDICAL")
        cr.move_to(-125, -100); cr.show_text("LICENSE")
    cr.restore()

def airplane(cr, x, y, s, t, banner=True):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    if banner:
        cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(-260, 0); cr.line_to(-330, 0); cr.stroke()
        wv = math.sin(t * 8) * 8
        cr.move_to(-330, -45); cr.curve_to(-500, -45 + wv, -700, -45 - wv, -860, -45); cr.line_to(-860, 45); cr.curve_to(-700, 45 - wv, -500, 45 + wv, -330, 45); cr.close_path()
        outline_fill(cr, (255, 250, 235), 5)
        rgb(cr, (200, 40, 40)); cr.select_font_face("Sans", 0, 1); cr.set_font_size(50); cr.move_to(-835, 18); cr.show_text("WRITE IN BRINKLEY")
    ellipse(cr, 0, 0, 260, 55); outline_fill(cr, (230, 60, 50), 6)
    cr.move_to(-30, -20); cr.line_to(-90, -170); cr.line_to(40, -170); cr.line_to(60, -20); cr.close_path(); outline_fill(cr, (250, 220, 90), 6)
    cr.move_to(-30, 20); cr.line_to(-90, 140); cr.line_to(40, 140); cr.line_to(60, 20); cr.close_path(); outline_fill(cr, (240, 200, 70), 6)
    cr.move_to(-230, -20); cr.line_to(-280, -110); cr.line_to(-200, -110); cr.line_to(-160, -20); cr.close_path(); outline_fill(cr, (250, 220, 90), 5)
    ellipse(cr, 60, -40, 50, 30); outline_fill(cr, (170, 220, 255), 5)
    cr.save(); cr.translate(262, 0); cr.rotate(t * 40)
    ellipse(cr, 0, 0, 14, 110); outline_fill(cr, (90, 80, 70), 4); cr.restore()
    cr.restore()

def ballot(cr, x, y, s, name, bad=False, rot=0.0, stamp=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -230, -140, 460, 280, 10); outline_fill(cr, (252, 250, 240), 6)
    cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(40); cr.move_to(-200, -80); cr.show_text("GOVERNOR:")
    cr.select_font_face("Serif", 1, 0); cr.set_font_size(56); cr.move_to(-200, 20); cr.show_text(name)
    cr.set_line_width(3); cr.move_to(-200, 35); cr.line_to(200, 35); cr.stroke()
    if bad and stamp > 0:
        cr.save(); cr.rotate(-0.25); cr.scale(stamp, stamp)
        cr.set_source_rgba(0.85, 0.1, 0.1, 0.9); cr.set_line_width(10); rrect(cr, -200, -60, 400, 120, 14); cr.stroke()
        cr.select_font_face("Sans", 0, 1); cr.set_font_size(84); cr.move_to(-180, 30); cr.show_text("REJECTED")
        cr.restore()
    cr.restore()

def money(cr, x, y, s, n=6):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for k in range(n):
        rrect(cr, -200, -k * 34, 400, 140, 10); outline_fill(cr, (110, 180, 100), 5)
        ellipse(cr, 0, -k * 34 + 70, 40, 40); rgb(cr, (80, 150, 75)); cr.fill()
    cr.restore()

def bill(cr, x, y, s, rot):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -90, -45, 180, 90, 8); outline_fill(cr, (120, 190, 110), 4)
    ellipse(cr, 0, 0, 22, 22); rgb(cr, (80, 150, 75)); cr.fill()
    cr.restore()

def border_sign(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    for px in (-170, 170): cr.rectangle(px - 12, -380, 24, 380); outline_fill(cr, (110, 80, 50), 5)
    rrect(cr, -260, -470, 520, 190, 12); outline_fill(cr, (40, 120, 70), 7)
    rgb(cr, (255, 255, 255)); cr.select_font_face("Sans", 0, 1); cr.set_font_size(76); cr.move_to(-205, -350); cr.show_text("MEXICO")
    cr.set_font_size(40); cr.move_to(-200, -300); cr.show_text("BIENVENIDOS")
    cr.restore()

def desert(cr, W, H, hor, t):
    g = cairo.LinearGradient(0, 0, 0, hor); g.add_color_stop_rgb(0, 0.95, 0.6, 0.35); g.add_color_stop_rgb(1, 1.0, 0.85, 0.55)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, hor + 600); cr.fill()
    sun(cr, 800, hor - 420, 110)
    rgb(cr, (200, 120, 80)); cr.move_to(-400, hor)
    for x in range(-400, W + 420, 60): cr.line_to(x, hor - 80 - 60 * math.sin(x / 150) ** 2)
    cr.line_to(W + 400, hor); cr.close_path(); cr.fill()
    rgb(cr, (225, 180, 120)); cr.rectangle(-400, hor, W + 800, 2000); cr.fill()
    for cx, cs in ((120, 1.0), (980, 0.8)):
        cr.save(); cr.translate(cx, hor + 300); cr.scale(cs, cs)
        rrect(cr, -30, -300, 60, 300, 30); outline_fill(cr, (90, 150, 80), 5)
        rrect(cr, -90, -220, 40, 120, 20); outline_fill(cr, (90, 150, 80), 5)
        rrect(cr, 50, -260, 40, 130, 20); outline_fill(cr, (90, 150, 80), 5)
        cr.restore()
