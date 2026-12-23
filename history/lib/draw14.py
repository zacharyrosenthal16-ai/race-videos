"""Acoustic Kitty drawings: cat (with implants), cia_lab, embassy, park, taxi, spy (agent in fedora w/ headphones),
mic, transmitter, food_bowl, memo, soundwaves, radio_van."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK

CAT = (235, 150, 70); CAT_D = (190, 105, 40)

def cat(cr, x, yg, s, face=1, walk=0.0, phase=0.0, tail=0.0, implants=0.0, glow_a=0.0, eyes="open",
        stitches=0.0, mouth="smile", col=CAT, col2=CAT_D, sit=False, look=0.0):
    """Side-view cartoon cat, standing on four legs (or sitting). yg = ground line."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    sw = math.sin(phase) * 0.35 * walk
    # tail
    cr.save(); cr.translate(-125, -150 if not sit else -60)
    cr.set_source_rgb(*INK); cr.set_line_width(36); cr.set_line_cap(1)
    a = 0.4 * math.sin(tail)
    cr.move_to(0, 0); cr.curve_to(-60, -20, -80 + 30 * a, -120, -40 + 50 * a, -190); cr.stroke()
    rgb(cr, col); cr.set_line_width(24)
    cr.move_to(0, 0); cr.curve_to(-60, -20, -80 + 30 * a, -120, -40 + 50 * a, -190); cr.stroke()
    if implants > 0:  # antenna wire running along the tail
        cr.set_source_rgba(0.2, 0.2, 0.25, implants); cr.set_line_width(5)
        cr.move_to(0, -4); cr.curve_to(-60, -24, -80 + 30 * a, -124, -40 + 50 * a, -194); cr.stroke()
    cr.restore()
    if not sit:
        for k, (lx, ph) in enumerate(((-95, sw), (-60, -sw), (70, -sw), (105, sw))):
            cr.save(); cr.translate(lx, -110); cr.rotate(ph)
            rrect(cr, -17, 0, 34, 112, 15); outline_fill(cr, col2 if k % 2 else col, 5)
            ellipse(cr, 4, 110, 24, 12); outline_fill(cr, (250, 240, 230), 4)
            cr.restore()
        ellipse(cr, 0, -150, 150, 72); outline_fill(cr, col, 6)
        for k in range(3):
            cr.set_source_rgba(*[c / 255 for c in col2], 1); cr.set_line_width(12); cr.set_line_cap(1)
            cr.move_to(-60 + k * 45, -215); cr.line_to(-70 + k * 45, -170); cr.stroke()
        hx, hy = 150, -230
    else:
        cr.move_to(-120, 0); cr.curve_to(-140, -200, -40, -300, 40, -280); cr.curve_to(110, -250, 120, -80, 100, 0); cr.close_path()
        outline_fill(cr, col, 6)
        ellipse(cr, -30, -6, 70, 22); outline_fill(cr, col2, 5); ellipse(cr, 60, -6, 50, 20); outline_fill(cr, (250, 240, 230), 5)
        hx, hy = 40, -330
    # head
    cr.save(); cr.translate(hx, hy); cr.rotate(-0.2 * look)
    for ex in (-1, 1):
        cr.move_to(ex * 70, -40); cr.line_to(ex * 52, -118); cr.line_to(ex * 12, -64); cr.close_path(); outline_fill(cr, col, 6)
        cr.move_to(ex * 58, -50); cr.line_to(ex * 50, -96); cr.line_to(ex * 26, -62); cr.close_path(); rgb(cr, (245, 160, 170)); cr.fill()
    ellipse(cr, 0, 0, 92, 80); outline_fill(cr, col, 6)
    ellipse(cr, 18, 30, 48, 32); outline_fill(cr, (250, 240, 230), 4)
    cr.set_source_rgb(*INK)
    for ex in (-26, 46):
        if eyes == "open":
            ellipse(cr, ex, -10, 15, 21); rgb(cr, (140, 200, 90)); cr.fill()
            cr.set_source_rgb(*INK); ellipse(cr, ex + 3, -10, 6, 16); cr.fill()
            cr.set_source_rgb(1, 1, 1); cr.arc(ex + 6, -18, 4, 0, 2 * math.pi); cr.fill(); cr.set_source_rgb(*INK)
            ellipse(cr, ex, -10, 15, 21); cr.set_line_width(4); cr.stroke()
        elif eyes == "x":
            cr.set_line_width(6)
            cr.move_to(ex - 12, -22); cr.line_to(ex + 12, 2); cr.move_to(ex + 12, -22); cr.line_to(ex - 12, 2); cr.stroke()
        else:  # happy closed
            cr.set_line_width(6); cr.move_to(ex - 14, -6); cr.curve_to(ex - 6, -20, ex + 6, -20, ex + 14, -6); cr.stroke()
    rgb(cr, (240, 120, 140)); cr.move_to(12, 14); cr.line_to(30, 14); cr.line_to(21, 26); cr.close_path(); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    if mouth == "smile":
        cr.move_to(21, 26); cr.curve_to(15, 40, 4, 40, 0, 32); cr.move_to(21, 26); cr.curve_to(27, 40, 38, 40, 42, 32); cr.stroke()
    elif mouth == "o":
        ellipse(cr, 21, 42, 10, 13); cr.fill()
    elif mouth == "meow":
        ellipse(cr, 21, 44, 16, 18); rgb(cr, (120, 30, 40)); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(3)
    for k in (-1, 1):
        for d in (-8, 6):
            cr.move_to(60, 28 + d); cr.line_to(115, 20 + d * 2 + k * 0); cr.stroke()
            cr.move_to(-16, 28 + d); cr.line_to(-70, 20 + d * 2); cr.stroke()
    if implants > 0:
        # mic in ear (left ear), transmitter at skull base
        cr.set_source_rgba(0.25, 0.25, 0.3, implants); cr.arc(-48, -64, 13, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(0.85, 0.85, 0.9, implants); cr.arc(-48, -64, 6, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(0.2, 0.2, 0.25, implants); cr.set_line_width(5)
        cr.move_to(-48, -64); cr.curve_to(-90, -40, -110, 10, -95, 50); cr.stroke()
        cr.save(); cr.translate(-92, 45); cr.rotate(0.3)
        rrect(cr, -26, -16, 52, 32, 6); cr.set_source_rgba(0.3, 0.6, 0.35, implants); cr.fill_preserve()
        cr.set_source_rgba(*INK, implants); cr.set_line_width(4); cr.stroke()
        cr.set_source_rgba(1, 0.2, 0.2, implants); cr.arc(14, -4, 5, 0, 2 * math.pi); cr.fill()
        cr.restore()
    if glow_a > 0:
        cr.set_source_rgba(1, 0.25, 0.25, glow_a); cr.arc(-92, 45, 12, 0, 2 * math.pi); cr.fill()
    if stitches > 0:
        cr.set_source_rgba(*INK, stitches); cr.set_line_width(4)
        cr.move_to(-80, -30); cr.line_to(-60, 50); cr.stroke()
        for k in range(5):
            yy = -24 + k * 17; xx = -78 + k * 4
            cr.move_to(xx - 10, yy - 4); cr.line_to(xx + 10, yy + 4); cr.stroke()
    cr.restore(); cr.restore()

def cia_lab(cr, W, H, floor=1550):
    g = cairo.LinearGradient(0, -600, 0, floor)
    g.add_color_stop_rgb(0, 0.20, 0.26, 0.30); g.add_color_stop_rgb(1, 0.36, 0.44, 0.48)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.05); cr.set_line_width(3)
    for x in range(-400, W + 400, 120): cr.move_to(x, -600); cr.line_to(x, floor); cr.stroke()
    # wall shelves with gadgets
    for sx in (60, 700):
        cr.rectangle(sx, 760, 320, 18); outline_fill(cr, (120, 100, 80), 4)
        for k in range(3):
            rrect(cr, sx + 20 + k * 100, 680, 70, 80, 8); outline_fill(cr, [(90, 110, 90), (150, 150, 160), (70, 80, 100)][k], 4)
            cr.set_source_rgb(1, 0.3, 0.2) if k != 1 else cr.set_source_rgb(0.3, 1, 0.4); cr.arc(sx + 55 + k * 100, 705, 7, 0, 2 * math.pi); cr.fill()
    # lamp
    cr.set_source_rgba(1, 1, 0.85, 0.12); cr.move_to(470, 300); cr.line_to(610, 300); cr.line_to(900, floor); cr.line_to(180, floor); cr.close_path(); cr.fill()
    cr.move_to(470, 300); cr.line_to(610, 300); cr.line_to(580, 250); cr.line_to(500, 250); cr.close_path(); outline_fill(cr, (200, 200, 205), 5)
    rgb(cr, (70, 75, 80)); cr.rectangle(-400, floor, W + 800, H - floor + 900); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.2); cr.set_line_width(3)
    for x in range(-400, W + 400, 160): cr.move_to(x, floor); cr.line_to(x - 200, H + 400); cr.stroke()

def op_table(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    for lx in (-200, 200): cr.rectangle(lx - 12, -200, 24, 200); outline_fill(cr, (170, 175, 180), 4)
    rrect(cr, -260, -230, 520, 40, 10); outline_fill(cr, (215, 225, 230), 6)
    rrect(cr, -240, -250, 480, 24, 10); outline_fill(cr, (150, 200, 210), 4)
    cr.restore()

def mic(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -45, -110, 90, 150, 45); outline_fill(cr, (110, 115, 125), 7)
    cr.set_source_rgba(0, 0, 0, 0.35); cr.set_line_width(4)
    for k in range(5): cr.move_to(-38, -80 + k * 22); cr.line_to(38, -80 + k * 22); cr.stroke()
    rrect(cr, -12, 40, 24, 70, 8); outline_fill(cr, (70, 70, 78), 5)
    cr.restore()

def transmitter(cr, x, y, s, t=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -90, -55, 180, 110, 12); outline_fill(cr, (60, 140, 80), 7)
    for k in range(4):
        rrect(cr, -70 + k * 38, -30, 26, 26, 4); outline_fill(cr, (30, 30, 34), 3)
    cr.set_source_rgb(1, 0.2 + 0.5 * (math.sin(t * 10) > 0), 0.2); cr.arc(60, 25, 11, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(6); cr.move_to(70, -55); cr.line_to(110, -150); cr.stroke()
    cr.restore()

def soundwaves(cr, x, y, t, a=1.0, n=3, s=1.0, ang=0.0):
    for k in range(n):
        ph = (t * 1.2 + k / n) % 1.0
        r = (40 + ph * 160) * s
        cr.set_source_rgba(0.4, 0.9, 1.0, a * (1 - ph)); cr.set_line_width(10 * s)
        cr.arc(x, y, r, ang - 0.6, ang + 0.6); cr.stroke()

def embassy(cr, W, H, base, t=0.0, sky_col=((120, 150, 185), (215, 205, 190))):
    g = cairo.LinearGradient(0, -600, 0, base)
    g.add_color_stop_rgb(0, *[c / 255 for c in sky_col[0]]); g.add_color_stop_rgb(1, *[c / 255 for c in sky_col[1]])
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, base + 600); cr.fill()
    # grand building
    cr.rectangle(80, base - 640, 920, 640); outline_fill(cr, (215, 200, 175), 6)
    cr.move_to(40, base - 640); cr.line_to(540, base - 860); cr.line_to(1040, base - 640); cr.close_path(); outline_fill(cr, (200, 185, 160), 6)
    for k in range(6):
        cx = 160 + k * 152
        cr.rectangle(cx - 22, base - 600, 44, 600); outline_fill(cr, (235, 225, 205), 4)
    for r in range(3):
        for c in range(5):
            rrect(cr, 210 + c * 152, base - 560 + r * 170, 60, 100, 6); outline_fill(cr, (60, 70, 85), 4)
    rrect(cr, 490, base - 190, 100, 190, 10); outline_fill(cr, (90, 55, 35), 5)
    # flagpole with plain red flag (no emblem)
    cr.set_source_rgb(*INK); cr.set_line_width(8); cr.move_to(540, base - 860); cr.line_to(540, base - 1080); cr.stroke()
    wv = 12 * math.sin(t * 4)
    cr.move_to(544, base - 1075); cr.curve_to(600, base - 1075 - wv, 640, base - 1075 + wv, 700, base - 1070)
    cr.line_to(700, base - 980); cr.curve_to(640, base - 985 + wv, 600, base - 985 - wv, 544, base - 985); cr.close_path()
    outline_fill(cr, (205, 30, 30), 5)
    # iron fence + street
    rgb(cr, (130, 125, 118)); cr.rectangle(-400, base, W + 800, H - base + 900); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(6)
    cr.move_to(-400, base - 60); cr.line_to(W + 400, base - 60); cr.stroke()
    for x in range(-380, W + 400, 45): cr.move_to(x, base); cr.line_to(x, base - 110); cr.stroke()

def tree(cr, x, base, s, t=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    rrect(cr, -25, -260, 50, 260, 12); outline_fill(cr, (110, 75, 45), 5)
    sw = 6 * math.sin(t * 2 + x)
    for dx, dy, r in ((-80, -320, 110), (80, -330, 115), (0, -420, 130), (0, -300, 120)):
        cr.arc(dx + sw, dy, r, 0, 2 * math.pi); outline_fill(cr, (80, 150, 70), 5)
    cr.restore()

def park(cr, W, H, base, t=0.0):
    g = cairo.LinearGradient(0, -600, 0, base)
    g.add_color_stop_rgb(0, 0.50, 0.72, 0.90); g.add_color_stop_rgb(1, 0.90, 0.88, 0.78)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, base + 600); cr.fill()
    for x, s in ((-60, 1.1), (300, 0.8), (760, 0.9), (1120, 1.15)): tree(cr, x, base, s, t)
    rgb(cr, (110, 170, 80)); cr.rectangle(-400, base, W + 800, H - base + 900); cr.fill()
    rgb(cr, (200, 180, 140)); cr.move_to(-400, H + 300); cr.curve_to(300, base + 300, 600, base + 120, W + 400, base + 60)
    cr.line_to(W + 400, base + 200); cr.curve_to(700, base + 300, 500, base + 500, 400, H + 300); cr.close_path(); cr.fill()

def bench(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    for lx in (-150, 150): cr.rectangle(lx - 10, -90, 20, 90); outline_fill(cr, (50, 50, 55), 4)
    rrect(cr, -190, -110, 380, 26, 6); outline_fill(cr, (150, 100, 60), 5)
    for k in range(2): rrect(cr, -190, -200 + k * 40, 380, 24, 6); outline_fill(cr, (150, 100, 60), 5)
    cr.restore()

def spy(cr, x, yg, s, face=1, coat=(120, 105, 85), headphones=False, shock=0.0, point=0.0, sad=0.0, t=0.0, sit=False):
    """Agent in trench coat + fedora (front-ish)."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    if not sit:
        for k in range(2): rrect(cr, -44 + 50 * k, -200, 38, 200, 12); outline_fill(cr, (50, 50, 58), 5)
    cr.move_to(-85, -450); cr.line_to(85, -450); cr.line_to(105, -180 if not sit else -60); cr.line_to(-105, -180 if not sit else -60); cr.close_path(); outline_fill(cr, coat, 6)
    cr.set_source_rgb(*INK); cr.set_line_width(5); cr.move_to(0, -450); cr.line_to(-20, -250); cr.stroke()
    rgb(cr, (60, 40, 30)); cr.rectangle(-90, -300, 180, 22); cr.fill()
    # arms
    cr.save(); cr.translate(-80, -430); cr.rotate(0.15); rrect(cr, -18, 0, 36, 170, 16); outline_fill(cr, coat, 5)
    cr.arc(0, 176, 18, 0, 2 * math.pi); outline_fill(cr, (240, 200, 165), 4); cr.restore()
    cr.save(); cr.translate(80, -430); cr.rotate(-0.15 - point * 1.3); rrect(cr, -18, 0, 36, 170, 16); outline_fill(cr, coat, 5)
    cr.arc(0, 176, 18, 0, 2 * math.pi); outline_fill(cr, (240, 200, 165), 4); cr.restore()
    cr.arc(0, -520, 64, 0, 2 * math.pi); outline_fill(cr, (240, 200, 165), 6)
    cr.set_source_rgb(*INK)
    for ex in (-22, 22):
        if shock > 0: cr.arc(ex, -525, 11, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke(); cr.arc(ex, -525, 4, 0, 2 * math.pi); cr.fill()
        else: ellipse(cr, ex, -525, 6, 8); cr.fill()
    cr.set_line_width(5)
    if shock > 0: ellipse(cr, 0, -484, 12, 15); cr.fill()
    elif sad > 0: cr.move_to(-18, -478); cr.curve_to(-8, -490, 8, -490, 18, -478); cr.stroke()
    else: cr.move_to(-18, -488); cr.curve_to(-8, -478, 8, -478, 18, -488); cr.stroke()
    # fedora
    ellipse(cr, 0, -565, 100, 16); outline_fill(cr, (60, 55, 50), 5)
    cr.move_to(-58, -565); cr.curve_to(-60, -640, 60, -640, 58, -565); cr.close_path(); outline_fill(cr, (60, 55, 50), 5)
    rgb(cr, (30, 28, 26)); cr.rectangle(-58, -590, 116, 16); cr.fill()
    if headphones:
        cr.set_source_rgb(*INK); cr.set_line_width(10); cr.arc(0, -530, 72, math.pi * 1.05, math.pi * 1.95); cr.stroke()
        for ex in (-70, 70): rrect(cr, ex - 16, -548, 32, 50, 10); outline_fill(cr, (40, 40, 46), 4)
    cr.restore()

def taxi(cr, x, yg, s, face=1, t=0.0, wheel=0.0, honk=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    rrect(cr, -330, -200, 660, 130, 30); outline_fill(cr, (250, 200, 40), 7)
    cr.move_to(-190, -200); cr.curve_to(-160, -320, 140, -320, 180, -200); cr.close_path(); outline_fill(cr, (250, 200, 40), 7)
    for wx0, wx1 in ((-160, -20), (10, 150)):
        cr.move_to(wx0, -210); cr.line_to(wx0 + 20, -285); cr.line_to(wx1 - 20, -285); cr.line_to(wx1, -210); cr.close_path(); outline_fill(cr, (170, 210, 235), 5)
    rrect(cr, -50, -345, 100, 40, 8); outline_fill(cr, (250, 245, 230), 5)
    cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(30); cr.move_to(-36, -314); cr.show_text("TAXI")
    for k in range(10):
        rgb(cr, INK if k % 2 == 0 else (250, 245, 230)); cr.rectangle(-300 + k * 60, -160, 60, 22); cr.fill()
    rgb(cr, (255, 250, 200)); ellipse(cr, 315, -150, 18, 22); cr.fill()
    for wx in (-200, 200):
        cr.arc(wx, -70, 62, 0, 2 * math.pi); outline_fill(cr, (40, 40, 44), 6)
        cr.arc(wx, -70, 26, 0, 2 * math.pi); outline_fill(cr, (190, 190, 195), 4)
        cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(wx, -70); cr.line_to(wx + 26 * math.cos(wheel), -70 + 26 * math.sin(wheel)); cr.stroke()
    cr.restore()

def food_bowl(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ellipse(cr, 0, -40, 110, 26); rgb(cr, (170, 110, 60)); cr.fill()
    for k in range(6): ellipse(cr, -60 + k * 24, -48 - (k % 2) * 10, 14, 10); outline_fill(cr, (150, 90, 45), 3)
    cr.move_to(-120, -40); cr.curve_to(-110, 20, 110, 20, 120, -40); cr.close_path(); outline_fill(cr, (60, 110, 200), 6)
    cr.restore()

def fish(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    ellipse(cr, 0, 0, 80, 36); outline_fill(cr, (120, 170, 200), 5)
    cr.move_to(70, 0); cr.line_to(130, -40); cr.line_to(130, 40); cr.close_path(); outline_fill(cr, (120, 170, 200), 5)
    cr.set_source_rgb(*INK); cr.arc(-45, -8, 6, 0, 2 * math.pi); cr.fill()
    cr.restore()

def memo(cr, x, y, s, rot=0.0, stamp=0.0, title="VIEWS ON TRAINED CATS", stamp_txt="NOT PRACTICAL"):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.rectangle(-300, -390, 600, 780); outline_fill(cr, (245, 240, 220), 7)
    cr.set_source_rgb(*INK); cr.select_font_face("Serif", 0, 1); cr.set_font_size(40)
    e = cr.text_extents("SECRET"); cr.move_to(-e[2] / 2, -320); cr.show_text("SECRET")
    cr.set_font_size(34); e = cr.text_extents(title); cr.move_to(-e[2] / 2, -250); cr.show_text(title)
    cr.set_source_rgba(0, 0, 0, 0.3)
    for k in range(10):
        w = 480 if k % 4 else 360
        cr.rectangle(-240, -180 + k * 46, w, 18); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.9)
    for k in (2, 5, 7): cr.rectangle(-240, -184 + k * 46, 300, 26); cr.fill()  # redactions
    if stamp > 0:
        cr.save(); cr.translate(0, 140); cr.rotate(-0.25); cr.scale(stamp, stamp)
        cr.set_source_rgba(0.85, 0.1, 0.1, 0.9); cr.set_line_width(10); rrect(cr, -250, -60, 500, 120, 12); cr.stroke()
        cr.select_font_face("Sans", 0, 1); cr.set_font_size(62); e = cr.text_extents(stamp_txt); cr.move_to(-e[2] / 2, 22); cr.show_text(stamp_txt)
        cr.restore()
    cr.restore()

def kremlin_map(cr, W, H):
    rgb(cr, (30, 40, 55)); cr.rectangle(-400, -600, W + 800, H + 1200); cr.fill()
    cr.set_source_rgba(0.4, 0.9, 1.0, 0.12); cr.set_line_width(2)
    for x in range(-400, W + 400, 80): cr.move_to(x, -600); cr.line_to(x, H + 600); cr.stroke()
    for y in range(-600, H + 600, 80): cr.move_to(-400, y); cr.line_to(W + 400, y); cr.stroke()
