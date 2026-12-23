import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random, sys

import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, cloud, sun, sky, hills, ground
from draw11 import glow, newspaper

def cottage(cr, W, H, floor=1550):
    rgb(cr, (205, 175, 130)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.08); cr.set_line_width(5)
    for y in range(-600, floor, 90):
        off = (y // 90 % 2) * 80
        for x in range(-400 + off, W + 400, 160): cr.rectangle(x, y, 160, 90); cr.stroke()
    for bx in (-50, 540, 1130):
        rgb(cr, (100, 65, 40)); cr.rectangle(bx - 30, -600, 60, floor + 600); cr.fill()
    rgb(cr, (100, 65, 40)); cr.rectangle(-400, 120, W + 800, 50); cr.fill()
    # window
    rrect(cr, 760, 380, 240, 300, 8); outline_fill(cr, (150, 200, 240), 10)
    cr.set_source_rgb(*INK); cr.set_line_width(8); cr.move_to(880, 380); cr.line_to(880, 680); cr.move_to(760, 530); cr.line_to(1000, 530); cr.stroke()
    rgb(cr, (130, 95, 60)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.15); cr.set_line_width(4)
    for x in range(-400, W + 400, 130): cr.move_to(x, floor); cr.line_to(x, 2400); cr.stroke()

def palace(cr, W, H, floor=1550):
    rgb(cr, (60, 80, 130)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(1, 0.85, 0.4, 0.2)
    for x in range(-400, W + 400, 140):
        cr.move_to(x, -600); cr.line_to(x, floor); cr.set_line_width(6); cr.stroke()
    for cx in (140, 940):
        rrect(cr, cx - 50, 200, 100, floor - 200, 10); outline_fill(cr, (230, 220, 200), 6)
    rgb(cr, (150, 30, 40)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    rgb(cr, (220, 180, 60)); cr.rectangle(-400, floor, W + 800, 18); cr.fill()

def bed(cr, x, base, s, lump=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    rrect(cr, -330, -420, 50, 420, 10); outline_fill(cr, (110, 70, 40), 6)
    rrect(cr, 280, -300, 50, 300, 10); outline_fill(cr, (110, 70, 40), 6)
    rrect(cr, -300, -220, 600, 110, 20); outline_fill(cr, (240, 240, 230), 6)
    ellipse(cr, -220, -250, 80, 40); outline_fill(cr, (255, 255, 250), 5)
    cr.move_to(-150, -230); cr.curve_to(-60, -300 - 40 * lump, 160, -300 - 40 * lump, 300, -230); cr.line_to(300, -110); cr.line_to(-150, -110); cr.close_path()
    outline_fill(cr, (170, 110, 150), 6)
    cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(4)
    for k in range(4): cr.move_to(-120 + k * 100, -260); cr.line_to(-100 + k * 100, -120); cr.stroke()
    cr.restore()

def mary(cr, x, y, s, face=1, worry=0.0, sleep=False, sweat=0.0, smirk=0.0):
    """head + shoulders peeking from bed / or used standing via body"""
    cr.save(); cr.translate(x, y); cr.scale(s * face, s)
    cr.arc(0, 0, 70, 0, 2 * math.pi); outline_fill(cr, (245, 210, 180), 6)
    # bonnet
    cr.arc(0, -22, 84, math.pi * 0.97, math.pi * 2.03); cr.close_path(); outline_fill(cr, (250, 250, 245), 6)
    cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(4)
    for k in range(1, 4): cr.arc(0, -22, 84 - k * 14, math.pi * 1.05, math.pi * 1.95); cr.stroke()
    rgb(cr, (140, 80, 40)); cr.arc(-55, 20, 22, 0, 2 * math.pi); cr.fill(); cr.arc(55, 20, 22, 0, 2 * math.pi); cr.fill()
    for ex in (-24, 26):
        if sleep:
            cr.set_source_rgb(*INK); cr.set_line_width(4); cr.arc(ex, 6, 10, 0.2, math.pi - 0.2); cr.stroke()
        else:
            cr.arc(ex, 4, 10, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill()
            cr.arc(ex + 3 * face, 5, 5.5, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()
            if worry:
                cr.set_line_width(4); cr.move_to(ex - 12, -14 + (4 if ex < 0 else -4)); cr.line_to(ex + 12, -14 - (4 if ex < 0 else -4)); cr.stroke()
    cr.set_source_rgba(1, 0.5, 0.5, 0.4); cr.arc(-38, 28, 12, 0, 2 * math.pi); cr.fill(); cr.arc(40, 28, 12, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    if smirk:
        cr.move_to(-14, 38); cr.curve_to(0, 46, 16, 44, 26, 32); cr.stroke()
    elif worry:
        cr.move_to(-14, 44); cr.curve_to(0, 34, 12, 34, 22, 44); cr.stroke()
    else:
        cr.move_to(-14, 36); cr.curve_to(0, 46, 12, 46, 22, 36); cr.stroke()
    if sweat:
        rgb(cr, (120, 190, 255)); cr.move_to(70, -30); cr.curve_to(84, -8, 84, 6, 70, 10); cr.curve_to(56, 6, 56, -8, 70, -30); cr.fill()
    cr.restore()

def mary_full(cr, x, yg, s, face=1, worry=0.0, smirk=0.0, sweat=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    cr.move_to(-60, -330); cr.line_to(60, -330); cr.line_to(130, 0); cr.line_to(-130, 0); cr.close_path(); outline_fill(cr, (120, 90, 140), 6)
    cr.move_to(-80, -120); cr.line_to(80, -120); cr.line_to(100, 0); cr.line_to(-100, 0); cr.close_path(); rgb(cr, (240, 235, 220)); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(-80, -120); cr.line_to(80, -120); cr.stroke()
    for sx in (-1, 1):
        cr.save(); cr.translate(sx * 55, -310); cr.rotate(sx * 0.15)
        rrect(cr, -18, 0, 36, 150, 16); outline_fill(cr, (120, 90, 140), 5); cr.arc(0, 155, 18, 0, 2 * math.pi); outline_fill(cr, (245, 210, 180), 4); cr.restore()
    cr.restore()
    mary(cr, x, yg - 400 * s, s, face=face, worry=worry, smirk=smirk, sweat=sweat)

def rabbit(cr, x, yg, s, face=1, hop=0.0, glow_a=0.0, dead=False):
    cr.save(); cr.translate(x, yg - abs(math.sin(hop)) * 60 * s); cr.scale(s * face, s)
    if glow_a: glow(cr, 0, -60, 160, glow_a, col=(1.0, 0.9, 0.5))
    ellipse(cr, -10, -55, 75, 55); outline_fill(cr, (215, 190, 160), 5)
    cr.arc(-80, -60, 18, 0, 2 * math.pi); outline_fill(cr, (250, 250, 250), 4)
    ellipse(cr, 55, -95, 42, 36); outline_fill(cr, (215, 190, 160), 5)
    for ex, rot in ((35, -0.25), (60, 0.15)):
        cr.save(); cr.translate(ex, -125); cr.rotate(rot)
        ellipse(cr, 0, -45, 14, 48); outline_fill(cr, (215, 190, 160), 4)
        ellipse(cr, 0, -45, 6, 34); rgb(cr, (240, 170, 170)); cr.fill(); cr.restore()
    if dead:
        cr.set_source_rgb(*INK); cr.set_line_width(4)
        cr.move_to(62, -108); cr.line_to(76, -94); cr.move_to(76, -108); cr.line_to(62, -94); cr.stroke()
    else:
        cr.arc(70, -100, 7, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()
    ellipse(cr, 95, -88, 7, 5); rgb(cr, (230, 130, 140)); cr.fill()
    ellipse(cr, 30, -8, 26, 10); outline_fill(cr, (215, 190, 160), 4)
    cr.restore()

def doc_wig(cr, x, yg, s, face=1, point=0.0, coat=(140, 30, 40), shock=0.0, writing=0.0, sad=0.0, t=0.0, gloves=False, magnify=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    for k in range(2):
        rrect(cr, -40 + 44 * k, -200, 34, 200, 12); outline_fill(cr, (240, 235, 220), 5)
        ellipse(cr, -22 + 44 * k + 10, 0, 32, 14); outline_fill(cr, (30, 25, 25), 5)
    cr.move_to(-85, -450); cr.line_to(85, -450); cr.line_to(115, -170); cr.line_to(-115, -170); cr.close_path(); outline_fill(cr, coat, 6)
    rgb(cr, (250, 250, 245)); cr.move_to(-20, -450); cr.line_to(0, -390); cr.line_to(20, -450); cr.close_path(); cr.fill()
    rgb(cr, (240, 200, 70))
    for k in range(4): cr.arc(30, -400 + k * 50, 6, 0, 2 * math.pi); cr.fill()
    cr.save(); cr.translate(-75, -430); cr.rotate(0.15 + shock * 2.4)
    rrect(cr, -18, 0, 36, 165, 16); outline_fill(cr, coat, 5); cr.arc(0, 170, 19, 0, 2 * math.pi); outline_fill(cr, (240, 205, 175), 4); cr.restore()
    cr.save(); cr.translate(75, -430); cr.rotate(-0.15 - point * 1.4 - writing * (0.9 + 0.08 * math.sin(t * 18)))
    rrect(cr, -18, 0, 36, 165, 16); outline_fill(cr, coat, 5); cr.arc(0, 170, 19, 0, 2 * math.pi); outline_fill(cr, (240, 205, 175), 4)
    if writing:
        cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(0, 170); cr.line_to(30, 260); cr.stroke()
        rgb(cr, (250, 250, 250)); cr.move_to(0, 170); cr.curve_to(-10, 120, 10, 100, 20, 90); cr.curve_to(15, 130, 10, 150, 0, 170); cr.fill()
    if magnify:
        cr.set_source_rgb(*INK); cr.set_line_width(12); cr.move_to(0, 170); cr.line_to(0, 240); cr.stroke()
        cr.arc(0, 300, 60, 0, 2 * math.pi); cr.set_source_rgba(0.8, 0.9, 1, 0.5); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(10); cr.stroke()
    cr.restore()
    # head + wig
    for k, (wx, wy) in enumerate(((-70, -520), (70, -520), (-74, -470), (74, -470), (-66, -425), (66, -425))):
        cr.arc(wx, wy, 30, 0, 2 * math.pi); outline_fill(cr, (245, 245, 240), 4)
    cr.arc(0, -520, 66, 0, 2 * math.pi); outline_fill(cr, (240, 205, 175), 6)
    cr.arc(0, -545, 72, math.pi * 1.05, math.pi * 1.95); cr.close_path(); outline_fill(cr, (245, 245, 240), 5)
    for ex in (-22, 26):
        r = 9 + 6 * shock
        cr.arc(ex, -525, r, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
        cr.arc(ex + 2, -524, 5, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    if shock:
        ellipse(cr, 4, -482, 12, 16); cr.fill()
    elif sad:
        cr.move_to(-16, -478); cr.curve_to(0, -490, 14, -490, 26, -478); cr.stroke()
    else:
        cr.move_to(-16, -488); cr.curve_to(0, -476, 14, -476, 26, -488); cr.stroke()
    cr.restore()

def king(cr, x, yg, s, face=1, t=0.0, point=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    cr.move_to(-110, -460); cr.line_to(110, -460); cr.line_to(170, 0); cr.line_to(-170, 0); cr.close_path(); outline_fill(cr, (130, 30, 120), 6)
    rgb(cr, (250, 250, 250)); cr.rectangle(-30, -460, 60, 460); cr.fill()
    cr.set_source_rgb(*INK)
    for k in range(9): cr.arc(0, -430 + k * 50, 5, 0, 2 * math.pi); cr.fill()
    rgb(cr, (250, 250, 250)); cr.rectangle(-170, -40, 340, 40); cr.fill()
    cr.save(); cr.translate(90, -430); cr.rotate(-0.2 - point * 1.4)
    rrect(cr, -20, 0, 40, 170, 18); outline_fill(cr, (130, 30, 120), 5); cr.arc(0, 175, 20, 0, 2 * math.pi); outline_fill(cr, (240, 205, 175), 4); cr.restore()
    for wx, wy in ((-70, -540), (70, -540), (-74, -490), (74, -490)):
        cr.arc(wx, wy, 30, 0, 2 * math.pi); outline_fill(cr, (230, 225, 210), 4)
    cr.arc(0, -540, 70, 0, 2 * math.pi); outline_fill(cr, (240, 205, 175), 6)
    for ex in (-24, 26):
        cr.arc(ex, -545, 9, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill(); cr.arc(ex + 2, -544, 5, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(-18, -505); cr.curve_to(0, -495, 14, -495, 26, -505); cr.stroke()
    # crown
    cr.move_to(-70, -600); cr.line_to(-70, -680); cr.line_to(-35, -640); cr.line_to(0, -700); cr.line_to(35, -640); cr.line_to(70, -680); cr.line_to(70, -600); cr.close_path()
    glow(cr, 0, -650, 160, 0.4 + 0.2 * math.sin(t * 4), col=(1, 0.85, 0.3))
    cr.move_to(-70, -600); cr.line_to(-70, -680); cr.line_to(-35, -640); cr.line_to(0, -700); cr.line_to(35, -640); cr.line_to(70, -680); cr.line_to(70, -600); cr.close_path()
    outline_fill(cr, (250, 200, 50), 6)
    for gx, gc in ((-35, (220, 40, 40)), (0, (40, 120, 220)), (35, (40, 180, 80))): cr.arc(gx, -620, 9, 0, 2 * math.pi); rgb(cr, gc); cr.fill()
    cr.restore()

def letter(cr, x, y, s, rot=0.0, seal=True):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.rectangle(-160, -110, 320, 220); outline_fill(cr, (250, 242, 215), 6)
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(-160, -110); cr.line_to(0, 10); cr.line_to(160, -110); cr.stroke()
    if seal: cr.arc(0, 10, 28, 0, 2 * math.pi); outline_fill(cr, (190, 30, 40), 4)
    cr.restore()

def table(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    for lx in (-260, 260): cr.rectangle(lx - 18, -260, 36, 260); outline_fill(cr, (110, 70, 40), 5)
    rrect(cr, -320, -300, 640, 50, 8); outline_fill(cr, (140, 95, 55), 6)
    cr.restore()

def pellets(cr, x, y, s, n=5, a=1.0):
    rnd = random.Random(9)
    for k in range(n):
        cr.arc(x + rnd.uniform(-40, 40) * s, y + rnd.uniform(-15, 15) * s, 10 * s, 0, 2 * math.pi)
        cr.set_source_rgba(0.35, 0.22, 0.12, a); cr.fill_preserve(); cr.set_source_rgba(0.1, 0.07, 0.05, a); cr.set_line_width(3); cr.stroke()

def london(cr, W, H, hor, t):
    g = cairo.LinearGradient(0, 0, 0, hor); g.add_color_stop_rgb(0, 0.55, 0.6, 0.7); g.add_color_stop_rgb(1, 0.8, 0.78, 0.75)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, hor + 600); cr.fill()
    cloud(cr, (100 + t * 10) % 1400 - 200, hor - 700, 1.0)
    # St Paul's-like dome
    cr.save(); cr.translate(540, hor)
    rgb(cr, (150, 150, 160)); cr.rectangle(-200, -300, 400, 300); cr.fill()
    cr.arc(0, -300, 160, math.pi, 2 * math.pi); cr.fill()
    cr.rectangle(-20, -520, 40, 80); cr.fill(); cr.arc(0, -540, 20, 0, 2 * math.pi); cr.fill()
    cr.restore()
    for k, (bx, bh) in enumerate(((60, 380), (200, 300), (860, 340), (1000, 420))):
        rgb(cr, (120 + k * 8, 110, 115)); cr.rectangle(bx - 70, hor - bh, 140, bh); cr.fill()
        cr.set_source_rgba(1, 0.9, 0.5, 0.6)
        for wy in range(int(hor - bh + 40), int(hor - 40), 70): cr.rectangle(bx - 40, wy, 25, 35); cr.fill(); cr.rectangle(bx + 15, wy, 25, 35); cr.fill()
    rgb(cr, (110, 105, 100)); cr.rectangle(-400, hor, W + 800, 2000); cr.fill()
