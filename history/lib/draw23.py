import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math
from draw import rgb, outline_fill, ellipse, rrect, INK
from draw11 import glow

SKIN = (240, 212, 190)
PALE = (232, 220, 210)
HAIR = (235, 232, 225)
BLOOD = (175, 20, 30)

def bedroom(cr, W, H, floor=1550, dark=0.0):
    rgb(cr, (95, 140, 135)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.06); cr.set_line_width(4)
    for x in range(-400, W + 400, 120): cr.move_to(x, -600); cr.line_to(x, floor); cr.stroke()
    rgb(cr, (240, 235, 220)); cr.rectangle(-400, floor - 120, W + 800, 30); cr.fill()
    rgb(cr, (240, 235, 220)); cr.rectangle(-400, 150, W + 800, 26); cr.fill()
    # window with night
    rrect(cr, 120, 560, 230, 330, 6); outline_fill(cr, (30, 40, 80) if dark else (170, 205, 235), 10)
    cr.set_source_rgb(*INK); cr.set_line_width(7); cr.move_to(235, 560); cr.line_to(235, 890); cr.move_to(120, 725); cr.line_to(350, 725); cr.stroke()
    rgb(cr, (120, 80, 50)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.15); cr.set_line_width(4)
    for x in range(-400, W + 400, 110): cr.move_to(x, floor); cr.line_to(x, 2400); cr.stroke()
    if dark:
        cr.set_source_rgba(0.02, 0.02, 0.08, 0.55 * dark); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()

def gw_head(cr, x, y, s, face=1, sick=0.0, sleep=False, pale=0.0, talk=0.0, hand_up=0.0, t=0.0):
    """Washington's head (grey-white hair rolled at the sides, ribbon queue)"""
    cr.save(); cr.translate(x, y); cr.scale(s * face, s)
    sk = tuple(SKIN[k] + (PALE[k] - SKIN[k]) * pale for k in range(3))
    # queue + ribbon behind
    ellipse(cr, -70, 30, 30, 60); outline_fill(cr, HAIR, 5)
    cr.move_to(-80, -10); cr.line_to(-110, 20); cr.line_to(-95, -20); cr.close_path(); outline_fill(cr, (20, 20, 25), 4)
    ellipse(cr, 0, 0, 72, 84); outline_fill(cr, sk, 6)
    # hair top + side rolls
    cr.arc(0, -18, 76, math.pi * 1.03, math.pi * 1.97); cr.close_path(); outline_fill(cr, HAIR, 5)
    for sy in (-10, 26):
        for sx in (-1, 1):
            ellipse(cr, sx * 74, sy, 22, 15); outline_fill(cr, HAIR, 4)
    # nose
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    cr.move_to(8, 0); cr.curve_to(24, 22, 20, 30, 6, 30); cr.stroke()
    for ex in (-22, 26):
        if sleep:
            cr.arc(ex, -6, 10, 0.2, math.pi - 0.2); cr.stroke()
        else:
            cr.arc(ex, -8, 10, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
            cr.arc(ex + 2, -7, 5, 0, 2 * math.pi); cr.fill()
            if sick:
                cr.set_line_width(4); cr.move_to(ex - 13, -26 + (5 if ex < 0 else -5)); cr.line_to(ex + 13, -26 - (5 if ex < 0 else -5)); cr.stroke()
    cr.set_line_width(4)
    if talk:
        ellipse(cr, 6, 52, 14, 10 + 6 * abs(math.sin(t * 14))); cr.fill()
    elif sick:
        cr.move_to(-16, 58); cr.curve_to(0, 46, 14, 46, 28, 58); cr.stroke()
    else:
        cr.move_to(-14, 52); cr.line_to(26, 52); cr.stroke()
    if sick:
        cr.set_source_rgba(0.3, 0.6, 0.3, 0.07 * sick); ellipse(cr, 0, 0, 70, 82); cr.fill()
    cr.restore()

def gw_in_bed(cr, x, base, s, **kw):
    """bed with Washington tucked in; reuses the bed shape with a white coverlet"""
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    rrect(cr, -330, -460, 50, 460, 10); outline_fill(cr, (90, 55, 30), 6)
    rrect(cr, 280, -320, 50, 320, 10); outline_fill(cr, (90, 55, 30), 6)
    rrect(cr, -300, -220, 600, 110, 20); outline_fill(cr, (235, 235, 225), 6)
    ellipse(cr, -200, -250, 95, 45); outline_fill(cr, (255, 255, 250), 5)
    cr.restore()
    gw_head(cr, x - 200 * s, base - 300 * s, s * 0.9, **kw)
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.move_to(-150, -235); cr.curve_to(-60, -310, 160, -300, 300, -230); cr.line_to(300, -110); cr.line_to(-150, -110); cr.close_path()
    outline_fill(cr, (245, 245, 238), 6)
    cr.set_source_rgba(0, 0, 0, 0.1); cr.set_line_width(4)
    for k in range(4): cr.move_to(-110 + k * 100, -260); cr.line_to(-90 + k * 100, -120); cr.stroke()
    cr.restore()

def gw_arm(cr, x, y, s, rot=0.0, blisters=0.0, cut=False):
    """bare forearm sticking out from the covers, palm up"""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, 0, -26, 260, 52, 24); outline_fill(cr, SKIN, 5)
    ellipse(cr, 275, 0, 34, 30); outline_fill(cr, SKIN, 5)
    rgb(cr, (245, 245, 238)); rrect(cr, -40, -36, 70, 72, 14); outline_fill(cr, (245, 245, 238), 5)
    if cut:
        cr.set_source_rgb(*BLOOD); cr.set_line_width(7); cr.move_to(150, -14); cr.line_to(170, 8); cr.stroke()
    n = int(blisters * 5 + 0.001)
    for k in range(n):
        bx = 60 + k * 42; by = -6 + (k % 2) * 12
        cr.arc(bx, by, 15, 0, 2 * math.pi); cr.set_source_rgba(0.95, 0.35, 0.3, 0.85); cr.fill()
        cr.arc(bx - 4, by - 4, 5, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.7); cr.fill()
    cr.restore()

def basin(cr, x, y, s, level=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-120, -60); cr.curve_to(-110, 40, 110, 40, 120, -60); cr.close_path(); outline_fill(cr, (235, 235, 240), 6)
    if level > 0:
        h = 70 * min(1, level)
        cr.save(); cr.move_to(-120, -60); cr.curve_to(-110, 40, 110, 40, 120, -60); cr.close_path(); cr.clip()
        rgb(cr, BLOOD); cr.rectangle(-130, 10 - h, 260, h + 40); cr.fill(); cr.restore()
    ellipse(cr, 0, -60, 122, 18); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    cr.set_source_rgba(0.3, 0.4, 0.8, 0.8); cr.set_line_width(5)
    cr.move_to(-90, -30); cr.curve_to(-60, -10, -30, -40, 0, -20); cr.stroke()
    cr.restore()

def stream(cr, x0, y0, x1, y1, t, w=12):
    cr.set_source_rgb(*BLOOD); cr.set_line_width(w); cr.set_line_cap(1)
    cr.move_to(x0, y0); cr.curve_to(x0 + 30, y0 + 40, x1, y1 - 80, x1, y1); cr.stroke()
    for k in range(3):
        f = (t * 2.2 + k / 3) % 1
        cr.arc(x1 + 8 * math.sin(k * 3), y0 + (y1 - y0) * f + 30 * f, 8, 0, 2 * math.pi); cr.fill()

def gauge(cr, x, y, s, frac, label=True):
    """vertical blood meter with percentage"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -55, -300, 110, 600, 50); outline_fill(cr, (250, 245, 240), 7)
    h = 560 * max(0, min(1, frac))
    cr.save(); rrect(cr, -45, -290, 90, 580, 42); cr.clip()
    rgb(cr, BLOOD); cr.rectangle(-60, 290 - h, 120, h); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.25); cr.rectangle(-35, -290, 18, 580); cr.fill()
    cr.restore()
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    for k in range(1, 10): cr.move_to(30, 290 - 56 * k); cr.line_to(55, 290 - 56 * k); cr.stroke()
    ellipse(cr, 0, -330, 30, 30); outline_fill(cr, (250, 245, 240), 6)
    cr.restore()

def beetle(cr, x, y, s, rot=0.0, t=0.0, crushed=False):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.set_source_rgb(*INK); cr.set_line_width(5)
    for k in (-1, 0, 1):
        wig = 0.25 * math.sin(t * 20 + k * 2)
        for sx in (-1, 1):
            cr.move_to(sx * 20, k * 22); cr.line_to(sx * 52, k * 26 + sx * 14 * wig + 10); cr.stroke()
    if crushed:
        ellipse(cr, 0, 0, 44, 30); outline_fill(cr, (40, 140, 70), 5)
    else:
        ellipse(cr, 0, 8, 30, 46); outline_fill(cr, (30, 150, 80), 5)
        cr.set_source_rgb(*INK); cr.move_to(0, -30); cr.line_to(0, 52); cr.stroke()
        cr.set_source_rgba(1, 1, 1, 0.35); ellipse(cr, -12, -4, 7, 16); cr.fill()
        ellipse(cr, 0, -44, 20, 15); outline_fill(cr, (20, 70, 40), 5)
        cr.set_source_rgb(*INK); cr.move_to(-8, -56); cr.line_to(-18, -80); cr.move_to(8, -56); cr.line_to(18, -80); cr.stroke()
    cr.restore()

def mortar(cr, x, base, s, t=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.move_to(-110, -140); cr.line_to(110, -140); cr.curve_to(100, -20, 60, 0, 0, 0); cr.curve_to(-60, 0, -100, -20, -110, -140); cr.close_path()
    outline_fill(cr, (200, 195, 185), 6)
    ellipse(cr, 0, -140, 110, 20); outline_fill(cr, (40, 120, 60), 5)
    cr.save(); cr.translate(40, -150); cr.rotate(0.5 + 0.25 * math.sin(t * 12))
    rrect(cr, -18, -200, 36, 220, 18); outline_fill(cr, (215, 210, 200), 5); cr.restore()
    cr.restore()

def purge_bottle(cr, x, y, s, rot=0.0, label="PURGE"):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -22, -170, 44, 50, 6); outline_fill(cr, (150, 110, 70), 5)
    cr.move_to(-30, -120); cr.line_to(30, -120); cr.curve_to(80, -90, 80, -60, 80, -30); cr.line_to(80, 60); cr.curve_to(80, 80, 60, 90, 40, 90)
    cr.line_to(-40, 90); cr.curve_to(-60, 90, -80, 80, -80, 60); cr.line_to(-80, -30); cr.curve_to(-80, -60, -80, -90, -30, -120); cr.close_path()
    outline_fill(cr, (90, 150, 80), 6)
    rrect(cr, -62, -20, 124, 70, 8); outline_fill(cr, (245, 235, 205), 4)
    cr.set_source_rgb(*INK); cr.select_font_face("Sans", 0, 1); cr.set_font_size(28)
    e = cr.text_extents(label); cr.move_to(-e[2] / 2 - e[0], 26); cr.show_text(label)
    cr.restore()

def stop_hand(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -30, 60, 60, 160, 26); outline_fill(cr, (245, 245, 238), 5)
    rrect(cr, -55, -40, 110, 120, 40); outline_fill(cr, SKIN, 5)
    for k, (fx, fh) in enumerate(((-42, 80), (-14, 100), (14, 104), (40, 86))):
        rrect(cr, fx - 13, -40 - fh, 26, fh + 20, 13); outline_fill(cr, SKIN, 4)
    cr.save(); cr.translate(-55, 20); cr.rotate(-0.7); rrect(cr, -14, -60, 28, 70, 14); outline_fill(cr, SKIN, 4); cr.restore()
    cr.restore()

def candle_out(cr, x, base, s, t=0.0, lit=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    ellipse(cr, 0, 0, 80, 18); outline_fill(cr, (190, 150, 60), 5)
    rrect(cr, -26, -200, 52, 200, 6); outline_fill(cr, (250, 245, 225), 5)
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(0, -200); cr.line_to(0, -222); cr.stroke()
    if lit > 0:
        glow(cr, 0, -250, 120, 0.5 * lit, col=(1, 0.8, 0.4))
        cr.move_to(0, -290); cr.curve_to(22, -250, 16, -226, 0, -222); cr.curve_to(-16, -226, -22, -250, 0, -290); rgb(cr, (255, 190, 60)); cr.fill()
    else:
        for k in range(3):
            f = (t * 0.8 + k / 3) % 1
            cr.set_source_rgba(0.85, 0.85, 0.9, 0.5 * (1 - f)); cr.arc(10 * math.sin(f * 6 + k), -230 - f * 200, 14 + 20 * f, 0, 2 * math.pi); cr.fill()
    cr.restore()

def capitol(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    st = (245, 242, 232)
    rrect(cr, -420, -240, 840, 240, 4); outline_fill(cr, st, 6)
    cr.move_to(-150, -240); cr.line_to(0, -330); cr.line_to(150, -240); cr.close_path(); outline_fill(cr, st, 6)
    rrect(cr, -150, -300, 300, 60, 2)
    cr.arc(0, -330, 150, math.pi, 2 * math.pi); cr.close_path(); outline_fill(cr, st, 6)
    rrect(cr, -18, -520, 36, 50, 4); outline_fill(cr, st, 5)
    cr.set_source_rgba(0, 0, 0, 0.18); cr.set_line_width(4)
    for k in range(-7, 8):
        cr.move_to(k * 30, -230); cr.line_to(k * 30, -10); cr.stroke()
    for k in range(-3, 4):
        if k == 0: continue
        rrect(cr, k * 110 - 25 + (40 if k < 0 else -40) * 0, -180, 50, 90, 4); rgb(cr, (120, 140, 170)); cr.fill()
    for sx in (-1, 1):
        for k in range(3):
            rrect(cr, sx * (250 + k * 55) - 18, -190, 36, 80, 4); rgb(cr, (120, 140, 170)); cr.fill()
    cr.restore()

def blueprint(cr, x, y, s, rot=0.0, k=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -150, -110, 300, 220, 8); outline_fill(cr, (40, 90, 170), 5)
    cr.set_source_rgba(1, 1, 1, 0.8); cr.set_line_width(4)
    cr.move_to(-110, 60); cr.line_to(110, 60); cr.move_to(-110, 60); cr.line_to(-110, -10); cr.line_to(110, -10); cr.line_to(110, 60)
    cr.move_to(-50, -10); cr.arc(0, -10, 50, math.pi, 2 * math.pi); cr.stroke()
    cr.restore()

def tub(cr, x, base, s, t=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.move_to(-150, -130); cr.line_to(150, -130); cr.line_to(120, 0); cr.line_to(-120, 0); cr.close_path(); outline_fill(cr, (150, 105, 60), 6)
    cr.set_source_rgb(*INK); cr.set_line_width(5)
    for yy in (-95, -35): cr.move_to(-145, yy); cr.line_to(145, yy); cr.stroke()
    ellipse(cr, 0, -130, 150, 22); rgb(cr, (140, 200, 235)); cr.fill()
    for k in range(4):
        f = (t * 0.7 + k / 4) % 1
        cr.set_source_rgba(1, 1, 1, 0.5 * (1 - f)); cr.set_line_width(4); ellipse(cr, -60 + k * 40, -130, 20 + 40 * f, 5 + 8 * f); cr.stroke()
    cr.restore()

def windpipe(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -30, -140, 60, 280, 28); outline_fill(cr, (240, 170, 170), 5)
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    for k in range(7): cr.move_to(-30, -110 + k * 38); cr.curve_to(-10, -100 + k * 38, 10, -100 + k * 38, 30, -110 + k * 38); cr.stroke()
    cr.restore()

def check_item(cr, x, y, s, k):
    """checkbox; k 0..1 draws the tick"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -36, -36, 72, 72, 10); outline_fill(cr, (250, 250, 245), 5)
    if k > 0:
        cr.set_source_rgb(0.1, 0.65, 0.25); cr.set_line_width(12); cr.set_line_cap(1)
        cr.move_to(-22, 0); cr.line_to(-6, 18)
        if k > 0.4: cr.line_to(-6 + 34 * min(1, (k - 0.4) / 0.6), 18 - 46 * min(1, (k - 0.4) / 0.6))
        cr.stroke()
    cr.restore()

def lamb(cr, x, yg, s, face=1, t=0.0, bleat=0.0, worry=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    cr.set_source_rgb(*INK)
    for lx in (-60, -25, 30, 62):
        rrect(cr, lx - 10, -70, 20, 72, 8); cr.fill()
    import random
    rnd = random.Random(4)
    for k in range(14):
        a = k / 14 * 2 * math.pi
        cr.arc(math.cos(a) * 90, -120 + math.sin(a) * 55, 34, 0, 2 * math.pi); outline_fill(cr, (250, 248, 240), 4)
    ellipse(cr, 0, -120, 92, 56); rgb(cr, (250, 248, 240)); cr.fill()
    cr.save(); cr.translate(110, -170); cr.rotate(0.1 * math.sin(t * 3))
    ellipse(cr, 0, 0, 44, 36); outline_fill(cr, (60, 50, 50), 5)
    for sx in (-1, 1):
        ellipse(cr, sx * 46, -6, 22, 10); outline_fill(cr, (60, 50, 50), 4)
    for k in range(4): cr.arc(-24 + k * 16, -34, 13, 0, 2 * math.pi); outline_fill(cr, (250, 248, 240), 3)
    for ex in (-12, 14):
        cr.arc(ex, -4, 8 + 4 * worry, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill()
        cr.arc(ex + 2, -3, 4, 0, 2 * math.pi); cr.set_source_rgb(*INK); cr.fill()
    if bleat:
        ellipse(cr, 4, 20, 10, 6 + 6 * abs(math.sin(t * 10))); rgb(cr, (30, 10, 10)); cr.fill()
    cr.restore()
    cr.restore()

def tube(cr, pts, t=0.0, fill=1.0):
    cr.set_line_cap(1)
    cr.set_source_rgba(0.9, 0.9, 0.95, 0.9); cr.set_line_width(20)
    cr.move_to(*pts[0]); cr.curve_to(*pts[1], *pts[2], *pts[3]); cr.stroke_preserve()
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    cr.set_source_rgb(*BLOOD); cr.set_line_width(9)
    cr.set_dash([40, 26], -t * 160); cr.move_to(*pts[0]); cr.curve_to(*pts[1], *pts[2], *pts[3]); cr.stroke(); cr.set_dash([])

def end_card(cr, W, H, t=0.0):
    rgb(cr, (25, 18, 22)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    for k in range(10):
        a = t * 0.4 + k * math.pi / 5
        cr.set_source_rgba(0.6, 0.08, 0.1, 0.35); cr.move_to(W / 2, H / 2)
        cr.arc(W / 2, H / 2, 1600, a, a + 0.2); cr.close_path(); cr.fill()
