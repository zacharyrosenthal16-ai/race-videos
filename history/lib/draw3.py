import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random, sys

import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, cloud, sun

def sky3(cr, W, horizon):
    g = cairo.LinearGradient(0, -600, 0, horizon)
    g.add_color_stop_rgb(0, 0.42, 0.66, 0.9); g.add_color_stop_rgb(1, 0.98, 0.88, 0.66)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, horizon + 600); cr.fill()

def cathedral(cr, x, base, s=1.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    col = (196, 120, 110)
    cr.rectangle(-140, -520, 280, 520); outline_fill(cr, col, 6)
    cr.move_to(-60, -520); cr.line_to(-60, -820); cr.line_to(60, -820); cr.line_to(60, -520); cr.close_path(); outline_fill(cr, col, 6)
    cr.move_to(-60, -820); cr.line_to(0, -1130); cr.line_to(60, -820); cr.close_path(); outline_fill(cr, (176, 104, 96), 6)
    rgb(cr, (90, 50, 50))
    ellipse(cr, 0, -400, 70, 70); cr.fill()
    for yy in (-700, -600):
        rrect(cr, -22, yy, 44, 80, 20); cr.fill()
    cr.restore()

def house(cr, x, base, w, h, wall, roof, seed=0):
    rnd = random.Random(seed)
    cr.rectangle(x, base - h, w, h); outline_fill(cr, wall, 6)
    # timber frame
    cr.set_source_rgb(0.32, 0.2, 0.12); cr.set_line_width(12)
    for yy in (base - h + 8, base - h * 0.55, base - 6):
        cr.move_to(x, yy); cr.line_to(x + w, yy); cr.stroke()
    for xx in (x + 8, x + w / 2, x + w - 8):
        cr.move_to(xx, base - h); cr.line_to(xx, base); cr.stroke()
    cr.set_line_width(9)
    for xa, xb in ((x + 8, x + w / 2), (x + w / 2, x + w - 8)):
        cr.move_to(xa, base - h * 0.55); cr.line_to(xb, base - h + 8); cr.stroke()
        cr.move_to(xb, base - h * 0.55); cr.line_to(xa, base - h + 8); cr.stroke()
    # windows
    for xx in (x + w * 0.25, x + w * 0.75):
        rrect(cr, xx - 24, base - h * 0.45, 48, 60, 6); outline_fill(cr, (70, 60, 50), 4)
    rrect(cr, x + w / 2 - 32, base - 150, 64, 150, 30); outline_fill(cr, (95, 60, 35), 5)
    # steep roof
    cr.move_to(x - 25, base - h); cr.line_to(x + w / 2, base - h - w * 0.95); cr.line_to(x + w + 25, base - h); cr.close_path(); outline_fill(cr, roof, 6)
    cr.set_source_rgba(0, 0, 0, 0.15); cr.set_line_width(4)
    for k in range(1, 6):
        f = k / 6
        cr.move_to(x - 25 + (w / 2 + 25) * f, base - h - w * 0.95 * f); cr.line_to(x + w + 25 - (w / 2 + 25) * f, base - h - w * 0.95 * f); cr.stroke()
    rrect(cr, x + w / 2 - 18, base - h - w * 0.55, 36, 46, 8); outline_fill(cr, (70, 60, 50), 4)

def cobbles(cr, W, H, y):
    rgb(cr, (168, 150, 128)); cr.rectangle(-400, y, W + 800, H - y + 900); cr.fill()
    rnd = random.Random(2)
    cr.set_source_rgba(0, 0, 0, 0.13)
    for r in range(14):
        yy = y + 20 + r * (30 + r * 4)
        for k in range(40):
            xx = -300 + k * (60 + r * 6) + (r % 2) * 30
            ellipse(cr, xx, yy, 24 + r * 2.5, 9 + r); cr.fill()

SKIN = (238, 198, 160)
def mp(cr, x, yg, s, kind="m", col=(150, 60, 50), col2=(90, 80, 70), dance=0.0, phase=0.0, face=1, hat="hood", instrument=None, stare=0.0, think=0.0):
    """medieval person. kind m=tunic+hose, f=long dress, o=official robe"""
    cr.save(); cr.translate(x, yg)
    bob = -abs(math.sin(phase * 2)) * 22 * dance
    tilt = math.sin(phase) * 0.12 * dance
    cr.scale(s * face, s); cr.translate(0, bob); cr.rotate(tilt)
    kick = math.sin(phase * 2) * dance
    if kind == "m":
        for k, a in ((0, 0.45 * max(0, kick)), (1, -0.45 * max(0, -kick))):
            cr.save(); cr.translate(-16 + 32 * k, -170); cr.rotate(a * (1 if k else -1))
            rrect(cr, -15, 0, 30, 150, 13); outline_fill(cr, col2, 5)
            ellipse(cr, 10, 152, 26, 12); outline_fill(cr, (60, 40, 28), 4)
            cr.restore()
        cr.move_to(-55, -330); cr.line_to(55, -330); cr.line_to(70, -150); cr.line_to(-70, -150); cr.close_path(); outline_fill(cr, col, 6)
        rgb(cr, (80, 55, 35)); cr.rectangle(-58, -215, 116, 14); cr.fill()
    elif kind == "f":
        for k in (0, 1):
            off = (k - 0.5) * 40 + 25 * kick * (1 if k else -1)
            ellipse(cr, off, -4, 24, 11); outline_fill(cr, (60, 40, 28), 4)
        sway = 25 * math.sin(phase * 2 + 1) * dance
        cr.move_to(-50, -330); cr.line_to(50, -330); cr.curve_to(70, -200, 90 + sway, -60, 100 + sway, -10)
        cr.curve_to(40, 5, -40, 5, -100 + sway, -10); cr.curve_to(-90 + sway, -60, -70, -200, -50, -330); cr.close_path(); outline_fill(cr, col, 6)
        rgb(cr, (240, 230, 210)); cr.move_to(-30, -330); cr.line_to(30, -330); cr.line_to(22, -200); cr.line_to(-22, -200); cr.close_path(); cr.fill()
    else:  # official robe
        ellipse(cr, -20, -4, 26, 11); outline_fill(cr, (40, 30, 24), 4); ellipse(cr, 25, -4, 26, 11); outline_fill(cr, (40, 30, 24), 4)
        cr.move_to(-55, -330); cr.line_to(55, -330); cr.line_to(80, -10); cr.line_to(-80, -10); cr.close_path(); outline_fill(cr, col, 6)
        rgb(cr, (230, 200, 90)); cr.rectangle(-6, -330, 12, 320); cr.fill()
        rgb(cr, (240, 240, 235)); ellipse(cr, 0, -330, 60, 14); cr.fill()
    # arms
    def arm(sx, sy, ang, length=125):
        ex, ey = sx + math.sin(ang) * length, sy + math.cos(ang) * length
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(sx, sy); cr.line_to(ex, ey); cr.set_source_rgb(*INK); cr.set_line_width(36); cr.stroke_preserve(); rgb(cr, col); cr.set_line_width(26); cr.stroke()
        cr.arc(ex, ey, 14, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
        return ex, ey
    if instrument == "drum":
        ellipse(cr, 60, -210, 55, 60); outline_fill(cr, (170, 120, 70), 5); ellipse(cr, 60, -260, 55, 14); outline_fill(cr, (235, 220, 190), 4)
        arm(-45, -310, 2.0 + 0.5 * math.sin(phase * 4)); arm(45, -310, 2.3 + 0.5 * math.sin(phase * 4 + 3))
    elif instrument == "horn":
        arm(-45, -310, 2.4); arm(45, -310, 2.0)
        cr.save(); cr.translate(40, -385); cr.rotate(-0.5 + 0.08 * math.sin(phase * 3))
        cr.move_to(0, -8); cr.line_to(150, -14); cr.line_to(190, -40); cr.line_to(190, 40); cr.line_to(150, 14); cr.line_to(0, 8); cr.close_path(); outline_fill(cr, (215, 170, 70), 5)
        cr.restore()
    elif instrument == "lute":
        cr.save(); cr.translate(10, -230); cr.rotate(-0.6)
        ellipse(cr, 0, 0, 62, 48); outline_fill(cr, (180, 120, 60), 5)
        rrect(cr, 50, -10, 130, 20, 6); outline_fill(cr, (120, 80, 40), 4)
        cr.set_source_rgb(*INK); cr.arc(0, 0, 12, 0, 2 * math.pi); cr.fill(); cr.restore()
        arm(-45, -310, 0.6 + 0.3 * math.sin(phase * 6)); arm(45, -310, 2.6)
    elif think > 0:
        arm(-45, -310, 0.15); arm(45, -310, 3.0 - 0.2 * think, 110)
    elif dance > 0:
        arm(-45, -310, 2.6 + 0.5 * math.sin(phase * 2), 130); arm(45, -310, 2.9 + 0.5 * math.sin(phase * 2 + 2.5), 130)
    else:
        arm(-45, -310, 0.2); arm(45, -310, -0.2)
    # head
    cr.save(); cr.translate(0, -380); cr.rotate(0.15 * math.sin(phase * 2 + 0.5) * dance)
    cr.arc(0, 0, 46, 0, 2 * math.pi); outline_fill(cr, SKIN, 6)
    cr.set_source_rgb(*INK)
    if dance > 0:
        for ex in (2, 24): cr.arc(ex, -6, 8, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke(); cr.arc(ex + 1, -6, 3.5, 0, 2 * math.pi); cr.fill()
        ellipse(cr, 14, 22, 9, 6 + 4 * abs(math.sin(phase * 3))); cr.fill()
    elif stare > 0:
        for ex in (2, 24): cr.arc(ex, -6, 9, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke(); cr.arc(ex - 2, -6, 4, 0, 2 * math.pi); cr.fill()
        ellipse(cr, 12, 24, 7, 9); cr.fill()
    else:
        for ex in (2, 24): ellipse(cr, ex, -5, 5, 7); cr.fill()
        cr.set_line_width(4); cr.move_to(4, 20); cr.curve_to(10, 24 - 6 * think, 18, 24 - 6 * think, 24, 20); cr.stroke()
    if hat == "hood":
        cr.move_to(-52, 10); cr.curve_to(-60, -70, 50, -80, 50, -20); cr.curve_to(30, -45, -20, -45, -38, -10); cr.close_path(); outline_fill(cr, col2, 5)
    elif hat == "coif":
        cr.move_to(-50, 20); cr.curve_to(-56, -60, 50, -66, 52, -8); cr.curve_to(30, -36, -24, -40, -34, 0); cr.close_path(); outline_fill(cr, (245, 240, 228), 5)
    elif hat == "tall":
        rrect(cr, -40, -110, 80, 80, 14); outline_fill(cr, (40, 30, 30), 5); ellipse(cr, 0, -32, 56, 12); outline_fill(cr, (40, 30, 30), 5)
    elif hat == "feather":
        ellipse(cr, 0, -36, 54, 18); outline_fill(cr, (120, 40, 40), 5)
        cr.move_to(20, -48); cr.curve_to(40, -110, 80, -120, 90, -100); cr.curve_to(60, -95, 40, -70, 30, -46); cr.close_path(); outline_fill(cr, (245, 245, 240), 4)
    cr.restore()
    cr.restore()

def stage(cr, cx, base, w=760, h=170):
    x = cx - w / 2
    rrect(cr, x, base - h, w, 40, 6); outline_fill(cr, (170, 115, 65), 6)
    cr.rectangle(x + 20, base - h + 40, w - 40, h - 40); outline_fill(cr, (130, 85, 48), 6)
    cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(4)
    for k in range(1, 9): cr.move_to(x + 20 + k * (w - 40) / 9, base - h + 40); cr.line_to(x + 20 + k * (w - 40) / 9, base); cr.stroke()
    # bunting
    for k in range(9):
        bx = x + k * w / 9
        rgb(cr, ((220, 60, 60), (240, 200, 70), (70, 120, 200))[k % 3])
        cr.move_to(bx, base - h - 200); cr.line_to(bx + w / 9, base - h - 200); cr.line_to(bx + w / 18, base - h - 150); cr.close_path(); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(x, base - h - 200); cr.line_to(x + w, base - h - 200); cr.stroke()
    for px in (x, x + w):
        cr.rectangle(px - 8, base - h - 220, 16, 220); outline_fill(cr, (120, 80, 45), 4)

def notes(cr, x, y, t, a=1.0):
    for k in range(4):
        ph = (t * 0.9 + k * 0.25) % 1.0
        xx = x + (k - 1.5) * 70 + 30 * math.sin(ph * 6 + k); yy = y - ph * 260
        cr.set_source_rgba(0.12, 0.09, 0.07, a * math.sin(ph * math.pi))
        ellipse(cr, xx, yy, 14, 10); cr.fill(); cr.set_line_width(5); cr.move_to(xx + 12, yy); cr.line_to(xx + 12, yy - 45); cr.stroke()
