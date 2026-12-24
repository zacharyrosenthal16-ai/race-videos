"""Christmas-ban drawings: puritan (wrapper on draw3.mp with collar + buckle hat), boston (snowy colonial town),
snow, meetinghouse, pie, wreath, gift, coin, scroll (law), bible, calendar, stool/bat/ball (stoolball), schoolhouse,
shop, door_house, plate, banned_stamp, nosign, interior (dark room for secret party)."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK
from draw3 import mp, house
from draw11 import glow

DARK = (45, 45, 55); DARK2 = (30, 30, 36)

def puritan(cr, x, yg, s, face=1, kind="m", stare=0.0, think=0.0, col=DARK, arm_up=0.0):
    mp(cr, x, yg, s, kind=kind, col=col, col2=DARK2, face=face, hat="tall" if kind == "m" else "coif", stare=stare, think=think)
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    # white collar
    cr.move_to(-58, -334); cr.line_to(58, -334); cr.line_to(40, -290); cr.line_to(0, -300); cr.line_to(-40, -290); cr.close_path()
    outline_fill(cr, (250, 250, 245), 4)
    if kind == "m":  # hat band + buckle
        rgb(cr, (20, 20, 20)); cr.rectangle(-40, -440, 80, 16); cr.fill()
        cr.rectangle(-12, -446, 24, 26); outline_fill(cr, (235, 195, 70), 4)
    if arm_up > 0:  # raised pointing arm
        cr.save(); cr.translate(45, -310); cr.rotate(-1.9 * arm_up - 0.4)
        cr.set_line_cap(1); cr.move_to(0, 0); cr.line_to(0, -130); cr.set_source_rgb(*INK); cr.set_line_width(36); cr.stroke_preserve()
        rgb(cr, col); cr.set_line_width(26); cr.stroke(); cr.arc(0, -134, 14, 0, 2 * math.pi); outline_fill(cr, (238, 198, 160), 4)
        cr.restore()
    cr.restore()

def snow(cr, W, H, t, n=70, a=0.9, seed=3):
    rnd = random.Random(seed)
    for k in range(n):
        x0 = rnd.uniform(-300, W + 300); sp = rnd.uniform(60, 160); r = rnd.uniform(4, 11)
        y = (rnd.uniform(-600, 2400) + t * sp) % 3000 - 600
        x = x0 + 30 * math.sin(t * 1.3 + k)
        cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()

def meetinghouse(cr, x, base, s=1.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.rectangle(-170, -300, 340, 300); outline_fill(cr, (235, 230, 215), 6)
    cr.move_to(-190, -300); cr.line_to(0, -430); cr.line_to(190, -300); cr.close_path(); outline_fill(cr, (90, 60, 50), 6)
    cr.rectangle(-45, -560, 90, 150); outline_fill(cr, (235, 230, 215), 6)
    cr.move_to(-55, -560); cr.line_to(0, -700); cr.line_to(55, -560); cr.close_path(); outline_fill(cr, (90, 60, 50), 6)
    rrect(cr, -40, -150, 80, 150, 30); outline_fill(cr, (110, 70, 45), 5)
    for wx in (-115, 115): rrect(cr, wx - 30, -240, 60, 90, 20); outline_fill(cr, (150, 190, 220), 5)
    cr.move_to(-190, -300); cr.line_to(0, -430); cr.line_to(190, -300); cr.line_to(150, -300); cr.line_to(0, -400); cr.line_to(-150, -300); cr.close_path()
    rgb(cr, (250, 250, 255)); cr.fill()
    cr.restore()

def boston(cr, W, H, hor, t, snowing=True):
    g = cairo.LinearGradient(0, 0, 0, hor); g.add_color_stop_rgb(0, 0.55, 0.62, 0.75); g.add_color_stop_rgb(1, 0.86, 0.86, 0.9)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, hor + 600); cr.fill()
    house(cr, 100, hor, 260, 300, (170, 110, 80), (80, 60, 55), seed=1)
    meetinghouse(cr, 540, hor - 10, 0.9)
    house(cr, 960, hor, 280, 340, (150, 140, 120), (70, 55, 50), seed=2)
    for hx in (100, 960):  # snow on roofs
        rgb(cr, (250, 250, 255)); ellipse(cr, hx, hor - 330, 150, 22); cr.fill()
    rgb(cr, (240, 243, 250)); cr.rectangle(-400, hor, W + 800, 2000); cr.fill()
    cr.set_source_rgba(0.6, 0.65, 0.8, 0.25)
    for k in range(6): ellipse(cr, 100 + k * 190, hor + 120 + (k % 2) * 160, 120, 18); cr.fill()
    if snowing: snow(cr, W, H, t)

def pie(cr, x, y, s, steam=0.0, t=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ellipse(cr, 0, 20, 130, 34); outline_fill(cr, (220, 220, 225), 5)
    cr.move_to(-110, 0); cr.line_to(-95, 40); cr.curve_to(-40, 60, 40, 60, 95, 40); cr.line_to(110, 0); cr.close_path(); outline_fill(cr, (200, 130, 60), 5)
    ellipse(cr, 0, 0, 110, 30); outline_fill(cr, (235, 175, 90), 5)
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    for k in (-40, 0, 40): cr.move_to(k - 12, -6); cr.line_to(k + 12, 6); cr.stroke()
    if steam > 0:
        cr.set_source_rgba(1, 1, 1, 0.7 * steam); cr.set_line_width(8); cr.set_line_cap(1)
        for k in (-40, 0, 40):
            cr.move_to(k, -30)
            for j in range(1, 6): cr.line_to(k + 12 * math.sin(t * 4 + j + k), -30 - j * 24)
            cr.stroke()
    cr.restore()

def wreath(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for k in range(18):
        a = k / 18 * 2 * math.pi
        ellipse(cr, 110 * math.cos(a), 110 * math.sin(a), 46, 34); outline_fill(cr, (40, 140, 70) if k % 2 else (30, 110, 55), 4)
    for k in range(6):
        a = k / 6 * 2 * math.pi + 0.3
        cr.arc(110 * math.cos(a), 110 * math.sin(a), 14, 0, 2 * math.pi); outline_fill(cr, (220, 40, 40), 3)
    cr.move_to(0, 90); cr.line_to(-60, 60); cr.line_to(-60, 130); cr.close_path(); outline_fill(cr, (210, 30, 40), 4)
    cr.move_to(0, 90); cr.line_to(60, 60); cr.line_to(60, 130); cr.close_path(); outline_fill(cr, (210, 30, 40), 4)
    cr.restore()

def gift(cr, x, y, s, col=(210, 40, 50), rib=(250, 210, 70)):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -80, -70, 160, 140, 8); outline_fill(cr, col, 5)
    rgb(cr, rib); cr.rectangle(-14, -70, 28, 140); cr.fill(); cr.rectangle(-80, -14, 160, 28); cr.fill()
    ellipse(cr, -26, -84, 26, 16); outline_fill(cr, rib, 4); ellipse(cr, 26, -84, 26, 16); outline_fill(cr, rib, 4)
    cr.restore()

def coin(cr, x, y, s, rot=0.0):
    cr.new_path(); cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s * max(0.15, abs(math.cos(rot * 2))), s)
    cr.arc(0, 0, 60, 0, 2 * math.pi); outline_fill(cr, (215, 215, 225), 6)
    cr.arc(0, 0, 44, 0, 2 * math.pi); cr.set_source_rgba(0, 0, 0, 0.25); cr.set_line_width(4); cr.stroke()
    cr.set_source_rgb(*INK); cr.select_font_face("serif", 0, 1); cr.set_font_size(48)
    e = cr.text_extents("5"); cr.move_to(-e[2] / 2 - e[0], e[3] / 2); cr.show_text("5")
    cr.new_path(); cr.restore()

def scroll(cr, x, y, s, lines=5, torn=0.0, title=None):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    if torn > 0:
        for side, ang in ((-1, -0.25), (1, 0.3)):
            cr.save(); cr.translate(side * 70 * torn, 40 * torn); cr.rotate(ang * torn)
            cr.move_to(0 if side > 0 else -220, -260); cr.line_to(220 if side > 0 else 0, -260)
            cr.line_to(220 if side > 0 else 0, 260); cr.line_to(0 if side > 0 else -220, 260)
            for k in range(8): cr.line_to((14 if k % 2 else -14), 260 - k * 65) if True else None
            cr.close_path(); outline_fill(cr, (245, 232, 195), 6)
            cr.restore()
        cr.restore(); return
    cr.rectangle(-220, -260, 440, 520); outline_fill(cr, (245, 232, 195), 6)
    for yy in (-260, 260):
        rrect(cr, -250, yy - 28, 500, 56, 28); outline_fill(cr, (210, 185, 135), 6)
    if title:
        cr.set_source_rgb(*INK); cr.select_font_face("serif", 0, 1); cr.set_font_size(46)
        e = cr.text_extents(title); cr.move_to(-e[2] / 2 - e[0], -170); cr.show_text(title)
    cr.set_source_rgba(0.2, 0.15, 0.1, 0.55); cr.set_line_width(8)
    for k in range(lines): cr.move_to(-170, -100 + k * 60); cr.line_to(170 - (k % 3) * 40, -100 + k * 60); cr.stroke()
    cr.restore()

def bible(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for side in (-1, 1):
        cr.move_to(0, 0); cr.curve_to(side * 80, -30, side * 180, -20, side * 230, 0); cr.line_to(side * 230, 260)
        cr.curve_to(side * 180, 240, side * 80, 230, 0, 260); cr.close_path(); outline_fill(cr, (250, 245, 230), 6)
        cr.set_source_rgba(0.2, 0.15, 0.1, 0.4); cr.set_line_width(6)
        for k in range(6): cr.move_to(side * 40, 40 + k * 32); cr.line_to(side * 200, 40 + k * 32); cr.stroke()
    rgb(cr, (110, 40, 30)); cr.rectangle(-240, 255, 480, 22); cr.fill()
    cr.restore()

def calendar(cr, x, y, s, top="DEC", num="25", col=(200, 40, 40)):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -150, -170, 300, 340, 20); outline_fill(cr, (252, 252, 250), 6)
    cr.save(); rrect(cr, -150, -170, 300, 100, 20); cr.clip(); rgb(cr, col); cr.paint(); cr.restore()
    rrect(cr, -150, -170, 300, 340, 20); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    cr.select_font_face("sans-serif", 0, 1)
    cr.set_source_rgb(1, 1, 1); cr.set_font_size(64); e = cr.text_extents(top); cr.move_to(-e[2] / 2 - e[0], -95); cr.show_text(top)
    cr.set_source_rgb(*INK); cr.set_font_size(170); e = cr.text_extents(num); cr.move_to(-e[2] / 2 - e[0], 120); cr.show_text(num)
    cr.restore()

def stool(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    for lx, a in ((-60, -0.15), (60, 0.15), (0, 0)):
        cr.save(); cr.translate(lx * 0.8, -150); cr.rotate(a); rrect(cr, -10, 0, 20, 150, 6); outline_fill(cr, (120, 80, 45), 4); cr.restore()
    ellipse(cr, 0, -155, 85, 24); outline_fill(cr, (160, 110, 60), 5)
    cr.restore()

def bat(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-8, 0); cr.line_to(8, 0); cr.line_to(30, -230); cr.curve_to(30, -260, -30, -260, -30, -230); cr.close_path(); outline_fill(cr, (200, 150, 90), 5)
    rrect(cr, -10, -10, 20, 60, 6); outline_fill(cr, (110, 70, 40), 4)
    cr.restore()

def ball(cr, x, y, s):
    cr.arc(x, y, 22 * s, 0, 2 * math.pi); outline_fill(cr, (235, 225, 200), 4)
    cr.set_source_rgba(0.7, 0.2, 0.2, 0.9); cr.set_line_width(3); cr.arc(x - 8 * s, y, 18 * s, -1, 1); cr.stroke()

def schoolhouse(cr, x, base, s, bell=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.rectangle(-260, -320, 520, 320); outline_fill(cr, (180, 50, 45), 6)
    cr.move_to(-290, -320); cr.line_to(0, -480); cr.line_to(290, -320); cr.close_path(); outline_fill(cr, (70, 60, 60), 6)
    cr.rectangle(-50, -600, 100, 130); outline_fill(cr, (235, 230, 215), 5)
    cr.move_to(-65, -600); cr.line_to(0, -680); cr.line_to(65, -600); cr.close_path(); outline_fill(cr, (70, 60, 60), 5)
    cr.save(); cr.translate(0, -580); cr.rotate(0.4 * math.sin(bell))
    cr.move_to(-30, 70); cr.curve_to(-30, 0, 30, 0, 30, 70); cr.close_path(); outline_fill(cr, (230, 190, 70), 4); cr.restore()
    rrect(cr, -55, -190, 110, 190, 8); outline_fill(cr, (110, 70, 45), 5)
    for wx in (-170, 170): cr.rectangle(wx - 50, -250, 100, 110); outline_fill(cr, (250, 225, 140), 5)
    rgb(cr, (250, 250, 255)); cr.move_to(-290, -320); cr.line_to(0, -480); cr.line_to(290, -320); cr.line_to(240, -320); cr.line_to(0, -450); cr.line_to(-240, -320); cr.close_path(); cr.fill()
    cr.restore()

def shop(cr, x, base, s, sign="OPEN"):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.rectangle(-220, -380, 440, 380); outline_fill(cr, (120, 140, 110), 6)
    cr.move_to(-250, -380); cr.line_to(0, -500); cr.line_to(250, -380); cr.close_path(); outline_fill(cr, (80, 55, 45), 6)
    cr.rectangle(-180, -280, 200, 150); outline_fill(cr, (250, 225, 140), 5)
    rrect(cr, 60, -220, 110, 220, 6); outline_fill(cr, (110, 70, 45), 5)
    rrect(cr, -150, -360, 300, 70, 8); outline_fill(cr, (245, 235, 200), 5)
    cr.set_source_rgb(0.1, 0.5, 0.2); cr.select_font_face("sans-serif", 0, 1); cr.set_font_size(54)
    e = cr.text_extents(sign); cr.move_to(-e[2] / 2 - e[0], -305); cr.show_text(sign)
    cr.restore()

def door_house(cr, x, base, s, light=1.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.rectangle(-260, -520, 520, 520); outline_fill(cr, (150, 105, 75), 6)
    rrect(cr, -80, -300, 160, 300, 10); outline_fill(cr, (90, 55, 35), 6)
    cr.arc(50, -150, 10, 0, 2 * math.pi); outline_fill(cr, (230, 190, 70), 3)
    cr.rectangle(130, -430, 100, 110); outline_fill(cr, (250, 220, 130) if light else (60, 70, 90), 5)
    cr.rectangle(-230, -430, 100, 110); outline_fill(cr, (250, 220, 130) if light else (60, 70, 90), 5)
    cr.restore()

def plate(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ellipse(cr, 0, 0, 150, 44); outline_fill(cr, (245, 245, 245), 5)
    ellipse(cr, 0, 0, 100, 28); cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(4); cr.stroke()
    cr.restore()

def banned_stamp(cr, x, y, s, rot=-0.25, txt="BANNED"):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.select_font_face("sans-serif", 0, 1); cr.set_font_size(120)
    e = cr.text_extents(txt); w = e[2] + 80
    rrect(cr, -w / 2, -95, w, 190, 18); cr.set_source_rgba(0.85, 0.1, 0.1, 0.92); cr.set_line_width(16); cr.stroke()
    cr.move_to(-e[2] / 2 - e[0], e[3] / 2 - 5); cr.set_source_rgba(0.85, 0.1, 0.1, 0.92); cr.show_text(txt)
    cr.restore()

def nosign(cr, x, y, r, a=1.0):
    cr.set_source_rgba(0.9, 0.12, 0.12, a); cr.set_line_width(r * 0.16)
    cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
    cr.move_to(x - r * 0.7, y + r * 0.7); cr.line_to(x + r * 0.7, y - r * 0.7); cr.stroke()

def interior(cr, W, H, floor=1550, dark=0.6):
    rgb(cr, (120, 85, 60)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(5)
    for x in range(-400, W + 400, 110): cr.move_to(x, -600); cr.line_to(x, floor); cr.stroke()
    rgb(cr, (80, 55, 40)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    cr.set_source_rgba(0.05, 0.05, 0.12, dark); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
