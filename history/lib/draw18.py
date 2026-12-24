"""Great Moon Hoax (1835) drawings: moonscape, man_bat, unigoat, beaver, hut, temple, telescope,
observatory, flames, sun_paper, pamphlet, journal, lens_view, street_1835, qmark."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK

FUR = (120, 85, 60)
WING = (90, 60, 50)


def starfield(cr, W, H, t=0.0, seed=11, n=90):
    rnd = random.Random(seed)
    for k in range(n):
        x = rnd.uniform(-200, W + 200); y = rnd.uniform(-300, H * 0.75); r = rnd.uniform(1.5, 4.5)
        a = 0.5 + 0.5 * math.sin(t * rnd.uniform(1, 4) + k)
        cr.set_source_rgba(1, 1, 0.95, 0.4 + 0.6 * a); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()


def night(cr, W, H, t=0.0, top=(12, 14, 40), bot=(50, 40, 90)):
    g = cairo.LinearGradient(0, -400, 0, H)
    g.add_color_stop_rgb(0, *[c / 255 for c in top]); g.add_color_stop_rgb(1, *[c / 255 for c in bot])
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, H + 1200); cr.fill()
    starfield(cr, W, H, t)


def earth(cr, x, y, r):
    cr.arc(x, y, r, 0, 2 * math.pi); outline_fill(cr, (60, 120, 210), 5)
    cr.save(); cr.arc(x, y, r - 3, 0, 2 * math.pi); cr.clip()
    rgb(cr, (80, 170, 90))
    for (dx, dy, rx, ry) in ((-0.3, -0.2, 0.35, 0.25), (0.35, 0.25, 0.3, 0.35), (0.1, -0.55, 0.25, 0.12)):
        ellipse(cr, x + dx * r, y + dy * r, rx * r, ry * r); cr.fill()
    cr.restore()


def crystal(cr, x, base, s, col=(170, 90, 210)):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    for (dx, h, w, a) in ((-30, 160, 36, -0.3), (0, 230, 44, 0.0), (32, 140, 34, 0.35)):
        cr.save(); cr.rotate(a); cr.move_to(dx - w / 2, 0); cr.line_to(dx - w / 2, -h * 0.8); cr.line_to(dx, -h)
        cr.line_to(dx + w / 2, -h * 0.8); cr.line_to(dx + w / 2, 0); cr.close_path(); outline_fill(cr, col, 5)
        cr.set_source_rgba(1, 1, 1, 0.35); cr.rectangle(dx - w / 2 + 6, -h * 0.75, 8, h * 0.6); cr.fill(); cr.restore()
    cr.restore()


def moon_tree(cr, x, base, s, t=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    rrect(cr, -14, -200, 28, 200, 8); outline_fill(cr, (90, 60, 90), 5)
    for (dx, dy, r) in ((0, -260, 90), (-60, -210, 60), (60, -215, 60)):
        cr.arc(dx + 4 * math.sin(t * 2 + dx), dy, r, 0, 2 * math.pi); outline_fill(cr, (60, 160, 120), 5)
    cr.restore()


def moonscape(cr, W, H, hor, t=0.0, show_earth=True, trees=True, lake=True, crystals=True):
    night(cr, W, H, t)
    if show_earth: earth(cr, 880, 720, 95)
    # far mountains
    rgb(cr, (95, 85, 120)); cr.move_to(-400, hor)
    for k in range(12): cr.line_to(-400 + k * 180, hor - (150 if k % 2 else 60) - (k % 3) * 40)
    cr.line_to(W + 400, hor); cr.close_path(); cr.fill()
    g = cairo.LinearGradient(0, hor, 0, H)
    g.add_color_stop_rgb(0, 0.62, 0.6, 0.66); g.add_color_stop_rgb(1, 0.42, 0.4, 0.48)
    cr.set_source(g); cr.rectangle(-400, hor, W + 800, H + 600); cr.fill()
    rnd = random.Random(4)
    for k in range(9):
        cx = rnd.uniform(-200, W + 200); cy = rnd.uniform(hor + 60, H + 100); r = rnd.uniform(40, 110)
        ellipse(cr, cx, cy, r, r * 0.3); rgb(cr, (80, 78, 92)); cr.fill()
        ellipse(cr, cx, cy - 4, r * 0.85, r * 0.22); rgb(cr, (120, 118, 132)); cr.fill()
    if lake:
        ellipse(cr, 260, hor + 90, 300, 50); outline_fill(cr, (60, 110, 200), 4)
        cr.set_source_rgba(1, 1, 1, 0.3); cr.set_line_width(4)
        for k in range(3): cr.move_to(150 + k * 70 + 10 * math.sin(t * 2 + k), hor + 80 + k * 12); cr.rel_line_to(50, 0); cr.stroke()
    if trees:
        for (x, s) in ((-40, 0.8), (90, 0.6), (620, 0.55), (980, 0.85)): moon_tree(cr, x, hor + 30, s, t)
    if crystals:
        crystal(cr, 480, hor + 60, 0.6); crystal(cr, 1050, hor + 120, 0.8, col=(200, 80, 160))


def man_bat(cr, x, y, s, t=0.0, flap=1.0, face=1, wave=0.0, phase=0.0):
    """Winged furry 'Vespertilio-homo'. (x, y) = chest centre."""
    cr.save(); cr.translate(x, y); cr.scale(s * face, s)
    f = math.sin(t * 9 + phase) * flap
    for sg in (-1, 1):
        cr.save(); cr.scale(sg, 1); cr.rotate(-0.25 * f)
        cr.move_to(30, -40); cr.curve_to(140, -170, 260, -160, 330, -110)
        cr.line_to(280, -40); cr.line_to(300, 20); cr.line_to(230, 10); cr.line_to(220, 80); cr.line_to(150, 50); cr.line_to(40, 80); cr.close_path()
        outline_fill(cr, WING, 5)
        cr.set_source_rgba(*INK, 0.6); cr.set_line_width(4)
        for (ex, ey) in ((280, -40), (230, 10), (150, 50)): cr.move_to(40, -30); cr.line_to(ex, ey); cr.stroke()
        cr.restore()
    # legs
    for k in (-1, 1):
        rrect(cr, k * 22 - 12, 70, 24, 110, 10); outline_fill(cr, FUR, 5)
        ellipse(cr, k * 22 + 4, 182, 22, 10); outline_fill(cr, (70, 50, 40), 4)
    ellipse(cr, 0, 20, 62, 95); outline_fill(cr, FUR, 6)
    ellipse(cr, 0, 30, 36, 60); rgb(cr, (160, 125, 95)); cr.fill()
    if wave > 0:
        cr.save(); cr.translate(50, -40); cr.rotate(-2.4 + 0.3 * math.sin(t * 10))
        rrect(cr, -12, 0, 24, 100, 10); outline_fill(cr, FUR, 4); cr.restore()
    # head
    cr.arc(0, -110, 54, 0, 2 * math.pi); outline_fill(cr, FUR, 6)
    for sg in (-1, 1):
        cr.move_to(sg * 20, -150); cr.line_to(sg * 46, -205); cr.line_to(sg * 52, -135); cr.close_path(); outline_fill(cr, FUR, 5)
    ellipse(cr, 0, -100, 40, 34); rgb(cr, (225, 190, 155)); cr.fill()
    cr.set_source_rgb(*INK)
    for ex in (-16, 16): cr.arc(ex, -112, 6, 0, 2 * math.pi); cr.fill()
    cr.set_line_width(4); cr.move_to(-12, -86); cr.curve_to(-4, -78, 4, -78, 12, -86); cr.stroke()
    cr.restore()


def unigoat(cr, x, yg, s, t=0.0, face=1, phase=0.0, walk=1.0):
    """Bluish one-horned goat ('lunar unicorn')."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    col = (120, 150, 210)
    for k, lx in enumerate((-70, -40, 50, 80)):
        a = 0.3 * math.sin(t * 8 + phase + k * math.pi) * walk
        cr.save(); cr.translate(lx, -120); cr.rotate(a); rrect(cr, -11, 0, 22, 120, 8); outline_fill(cr, col, 4)
        rgb(cr, (40, 40, 60)); cr.rectangle(-11, 108, 22, 14); cr.fill(); cr.restore()
    ellipse(cr, 0, -150, 115, 55); outline_fill(cr, col, 6)
    cr.move_to(-110, -160); cr.line_to(-145, -140); cr.line_to(-112, -135); outline_fill(cr, col, 4)  # tail
    cr.save(); cr.translate(100, -190); cr.rotate(-0.4)
    rrect(cr, -20, -60, 40, 80, 14); outline_fill(cr, col, 5); cr.restore()
    ellipse(cr, 140, -250, 48, 32); outline_fill(cr, col, 5)
    cr.move_to(140, -275); cr.line_to(185, -390); cr.line_to(158, -272); cr.close_path(); outline_fill(cr, (250, 225, 120), 4)
    cr.move_to(118, -270); cr.line_to(100, -300); cr.line_to(128, -280); outline_fill(cr, col, 3)
    cr.move_to(160, -222); cr.curve_to(158, -195, 168, -190, 172, -186); cr.set_source_rgb(0.95, 0.95, 1); cr.set_line_width(9); cr.stroke()
    cr.set_source_rgb(*INK); cr.arc(152, -258, 6, 0, 2 * math.pi); cr.fill()
    cr.restore()


def beaver(cr, x, yg, s, t=0.0, face=1, phase=0.0, walk=1.0, baby=True):
    """Beaver walking upright, carrying its baby."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    col = (130, 85, 50)
    ellipse(cr, -70, -40, 70, 26); outline_fill(cr, (70, 55, 50), 5)  # flat tail
    cr.set_source_rgba(*INK, 0.35); cr.set_line_width(3)
    for k in range(4): cr.move_to(-125 + k * 30, -55); cr.line_to(-120 + k * 30, -25); cr.stroke()
    for k in (-1, 1):
        a = 0.35 * math.sin(t * 8 + phase + (k + 1) * math.pi / 2) * walk
        cr.save(); cr.translate(k * 25, -80); cr.rotate(a); rrect(cr, -14, 0, 28, 80, 10); outline_fill(cr, col, 4)
        ellipse(cr, 10, 82, 24, 10); outline_fill(cr, (60, 45, 35), 4); cr.restore()
    ellipse(cr, 0, -170, 70, 105); outline_fill(cr, col, 6)
    ellipse(cr, 8, -160, 40, 70); rgb(cr, (175, 130, 90)); cr.fill()
    if baby:
        cr.arc(40, -180, 34, 0, 2 * math.pi); outline_fill(cr, col, 4)
        cr.set_source_rgb(*INK); cr.arc(56, -190, 4, 0, 2 * math.pi); cr.fill()
    rrect(cr, 10, -200, 70, 22, 10); outline_fill(cr, col, 4)
    cr.arc(10, -300, 52, 0, 2 * math.pi); outline_fill(cr, col, 6)
    for ex in (-25, 40): cr.arc(ex, -345, 13, 0, 2 * math.pi); outline_fill(cr, col, 4)
    ellipse(cr, 50, -288, 24, 18); rgb(cr, (175, 130, 90)); cr.fill()
    rgb(cr, (250, 245, 230)); cr.rectangle(48, -274, 18, 22); cr.fill()
    cr.set_source_rgb(*INK); cr.arc(30, -312, 6, 0, 2 * math.pi); cr.fill(); cr.arc(66, -296, 6, 0, 2 * math.pi); cr.fill()
    cr.restore()


def puffs(cr, x, y, t, s=1.0, n=6):
    for k in range(n):
        kk = (t * 0.6 + k / n) % 1.0
        cr.set_source_rgba(0.85, 0.85, 0.9, 0.55 * (1 - kk)); cr.arc(x + 40 * kk * s + 10 * math.sin(k + t), y - 260 * kk * s, (16 + 40 * kk) * s, 0, 2 * math.pi); cr.fill()


def hut(cr, x, base, s, t=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    rrect(cr, -150, -170, 300, 170, 14); outline_fill(cr, (140, 100, 60), 6)
    cr.set_source_rgba(*INK, 0.4); cr.set_line_width(4)
    for k in range(4): cr.move_to(-150, -40 - k * 40); cr.line_to(150, -40 - k * 40); cr.stroke()
    cr.move_to(-190, -160); cr.line_to(0, -320); cr.line_to(190, -160); cr.close_path(); outline_fill(cr, (110, 80, 45), 6)
    rrect(cr, 70, -330, 46, 110, 4); outline_fill(cr, (120, 70, 55), 5)
    rrect(cr, -40, -110, 80, 110, 30); outline_fill(cr, (50, 35, 25), 5)
    cr.restore()
    puffs(cr, x + 93 * s, base - 340 * s, t, s)


def temple(cr, x, base, s, col=(60, 90, 200)):
    """Sapphire temple with gold roof."""
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    rrect(cr, -330, -60, 660, 60, 6); outline_fill(cr, (120, 140, 220), 6)
    for k in range(6):
        cx = -270 + k * 108; rrect(cr, cx - 24, -480, 48, 420, 6); outline_fill(cr, col, 5)
        cr.set_source_rgba(1, 1, 1, 0.3); cr.rectangle(cx - 14, -470, 8, 400); cr.fill()
    rrect(cr, -340, -530, 680, 52, 6); outline_fill(cr, (230, 190, 80), 6)
    cr.move_to(-360, -530); cr.line_to(0, -760); cr.line_to(360, -530); cr.close_path(); outline_fill(cr, (240, 200, 90), 6)
    cr.arc(0, -620, 40, 0, 2 * math.pi); outline_fill(cr, (200, 60, 70), 4)
    cr.restore()


def telescope(cr, x, base, s, aim=-0.7, glow_a=0.0):
    """Huge brass telescope on a wooden mount. aim = tube angle (radians, negative = up-right)."""
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.move_to(-160, 0); cr.line_to(-20, -420); cr.line_to(20, -420); cr.line_to(160, 0); cr.line_to(110, 0); cr.line_to(0, -330); cr.line_to(-110, 0); cr.close_path(); outline_fill(cr, (120, 80, 45), 6)
    cr.save(); cr.translate(0, -430); cr.rotate(aim)
    rrect(cr, -260, -60, 760, 120, 20); outline_fill(cr, (190, 150, 70), 7)
    for bx in (-180, 60, 300): rrect(cr, bx, -66, 30, 132, 6); outline_fill(cr, (140, 100, 40), 4)
    ellipse(cr, 500, 0, 26, 78); outline_fill(cr, (200, 220, 255), 6)
    if glow_a > 0:
        g = cairo.RadialGradient(520, 0, 0, 520, 0, 260); g.add_color_stop_rgba(0, 1, 1, 0.8, 0.8 * glow_a); g.add_color_stop_rgba(1, 1, 1, 0.8, 0)
        cr.set_source(g); cr.arc(520, 0, 260, 0, 2 * math.pi); cr.fill()
    rrect(cr, -320, -24, 70, 48, 8); outline_fill(cr, (150, 110, 50), 5)
    cr.restore()
    cr.arc(0, -430, 30, 0, 2 * math.pi); outline_fill(cr, (90, 60, 35), 5)
    cr.restore()


def observatory(cr, x, base, s, fire=0.0, t=0.0):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    rrect(cr, -260, -360, 520, 360, 8); outline_fill(cr, (215, 205, 190), 6)
    cr.arc(0, -360, 250, math.pi, 2 * math.pi); cr.close_path(); outline_fill(cr, (170, 175, 185), 6)
    cr.rectangle(-40, -600, 80, 240); outline_fill(cr, (60, 60, 75), 5)
    rrect(cr, -60, -170, 120, 170, 50); outline_fill(cr, (90, 60, 40), 5)
    cr.restore()
    if fire > 0:
        flames(cr, x - 120 * s, base - 300 * s, s * fire, t); flames(cr, x + 130 * s, base - 380 * s, s * 1.2 * fire, t + 0.7)
        flames(cr, x, base - 600 * s, s * 0.9 * fire, t + 1.3)


def flames(cr, x, y, s, t=0.0):
    if s <= 0.01: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for (col, sc) in (((240, 90, 30), 1.0), ((255, 180, 40), 0.7), ((255, 240, 150), 0.4)):
        cr.save(); cr.scale(sc, sc)
        cr.move_to(-110, 0)
        for k in range(5):
            xx = -110 + k * 55; hh = 200 + 70 * math.sin(t * 9 + k * 1.7)
            cr.curve_to(xx + 10, -hh * 0.5, xx + 15, -hh, xx + 27, -hh); cr.curve_to(xx + 40, -hh * 0.6, xx + 50, -40, xx + 55, 0)
        cr.close_path(); rgb(cr, col); cr.fill(); cr.restore()
    cr.restore()


def sun_paper(cr, x, y, s, rot=0.0, head1="DISCOVERIES", head2="IN THE MOON"):
    """Front page of 'THE SUN' (New York, 1835)."""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.rectangle(-330, -440, 660, 880); outline_fill(cr, (245, 238, 220), 8)
    cr.set_source_rgb(*INK); cr.select_font_face("Serif", 0, 1)
    cr.set_font_size(110); e = cr.text_extents("THE SUN"); cr.move_to(-e[2] / 2 - e[0], -310); cr.show_text("THE SUN")
    cr.set_line_width(5); cr.move_to(-300, -285); cr.line_to(300, -285); cr.stroke(); cr.move_to(-300, -270); cr.line_to(300, -270); cr.stroke()
    cr.set_font_size(26); e = cr.text_extents("NEW YORK  -  ONE CENT"); cr.move_to(-e[2] / 2 - e[0], -240); cr.show_text("NEW YORK  -  ONE CENT")
    for k, h in enumerate((head1, head2)):
        cr.set_font_size(62); e = cr.text_extents(h)
        f = min(1.0, 590 / max(1, e[2])); cr.save(); cr.translate(0, -160 + k * 72); cr.scale(f, f); cr.move_to(-e[2] / 2 - e[0], 0); cr.show_text(h); cr.restore()
    # little man-bat engraving
    cr.save(); cr.rectangle(-280, -60, 560, 290); outline_fill(cr, (225, 215, 195), 4); cr.restore()
    man_bat(cr, 0, 90, 0.42, 0.3, flap=0.0)
    cr.set_source_rgba(*INK, 0.5); cr.set_line_width(5)
    for row in range(5):
        for col in range(2): cr.move_to(-290 + col * 300, 270 + row * 34); cr.line_to(-20 + col * 300, 270 + row * 34); cr.stroke()
    cr.restore()


def pamphlet(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.rectangle(-150, -200, 300, 400); outline_fill(cr, (235, 220, 190), 5)
    cr.set_source_rgb(*INK); cr.select_font_face("Serif", 0, 1); cr.set_font_size(40)
    for k, w in enumerate(("GREAT", "LUNAR", "DISCOVERIES")):
        cr.set_font_size(40 if k < 2 else 34); e = cr.text_extents(w); cr.move_to(-e[2] / 2 - e[0], -110 + k * 50); cr.show_text(w)
    cr.arc(0, 90, 70, 0, 2 * math.pi); outline_fill(cr, (210, 210, 220), 4)
    cr.restore()


def journal(cr, x, y, s, rot=0.0, stamp=0.0):
    """'Edinburgh Journal of Science' with a CLOSED stamp."""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -300, -400, 600, 800, 12); outline_fill(cr, (120, 40, 45), 8)
    rrect(cr, -250, -330, 500, 300, 6); outline_fill(cr, (235, 220, 180), 5)
    cr.set_source_rgb(*INK); cr.select_font_face("Serif", 0, 1)
    for k, w in enumerate(("THE EDINBURGH", "JOURNAL", "OF SCIENCE")):
        cr.set_font_size(52 if k != 1 else 70); e = cr.text_extents(w); cr.move_to(-e[2] / 2 - e[0], -250 + k * 85); cr.show_text(w)
    cr.set_source_rgb(0.9, 0.75, 0.3); cr.set_line_width(6); cr.rectangle(-270, -370, 540, 740); cr.stroke()
    if stamp > 0:
        cr.save(); cr.translate(0, 170); cr.rotate(-0.25); cr.scale(stamp, stamp)
        cr.set_source_rgba(0.85, 0.1, 0.1, 0.9); cr.set_line_width(14); rrect(cr, -250, -75, 500, 150, 16); cr.stroke()
        cr.select_font_face("Sans", 0, 1); cr.set_font_size(96); e = cr.text_extents("CLOSED"); cr.move_to(-e[2] / 2 - e[0], 35); cr.show_text("CLOSED")
        cr.restore()
    cr.restore()


def lens_view(cr, cx, cy, r, draw_fn, a=1.0):
    """Draw draw_fn() inside a circular telescope view; black vignette outside."""
    if a <= 0.01: return
    cr.save(); cr.set_source_rgba(0, 0, 0, 0.85 * a); cr.rectangle(-400, -600, 2000, 3200); cr.fill(); cr.restore()
    cr.save(); cr.arc(cx, cy, r * a, 0, 2 * math.pi); cr.clip(); draw_fn(); cr.restore()
    cr.set_source_rgb(*INK); cr.set_line_width(22); cr.arc(cx, cy, r * a, 0, 2 * math.pi); cr.stroke()
    cr.set_source_rgb(0.75, 0.6, 0.3); cr.set_line_width(10); cr.arc(cx, cy, r * a, 0, 2 * math.pi); cr.stroke()


def street_1835(cr, W, H, base, t=0.0):
    """Old New York street: brick fronts, gas lamps, cobbles."""
    rgb(cr, (170, 200, 225)); cr.rectangle(-400, -600, W + 800, base + 600); cr.fill()
    rnd = random.Random(8); x = -300
    while x < W + 300:
        w = rnd.randint(170, 240); h = rnd.randint(700, 1000)
        rgb(cr, rnd.choice(((160, 80, 60), (140, 70, 55), (175, 100, 70)))); cr.rectangle(x, base - h, w, h); cr.fill()
        rgb(cr, (40, 45, 60))
        for wy in range(base - h + 60, base - 200, 120):
            for wx in range(x + 25, x + w - 40, 70): cr.rectangle(wx, wy, 34, 60); cr.fill()
        rgb(cr, (90, 60, 50)); cr.rectangle(x, base - h - 20, w, 24); cr.fill()
        x += w + 6
    rgb(cr, (120, 115, 110)); cr.rectangle(-400, base, W + 800, H + 600); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.18); cr.set_line_width(3)
    for k in range(10): cr.move_to(-400, base + 30 + k * 40); cr.line_to(W + 400, base + 30 + k * 40); cr.stroke()


def qmark(cr, x, y, s, a=1.0, col=(255, 230, 90)):
    if s <= 0.01: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.select_font_face("Sans", 0, 1); cr.set_font_size(160); cr.move_to(-45, 55); cr.text_path("?")
    cr.set_source_rgba(*INK, a); cr.set_line_width(14); cr.stroke_preserve(); rgb(cr, col, a); cr.fill()
    cr.restore()
