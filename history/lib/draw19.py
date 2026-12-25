"""Phineas Gage drawings: gage (rod through head), iron_rod, rock_cut (railroad cut), blast, ox_cart,
brain_side (frontal lobe damage), skull_rod, museum_case, barnum (American Museum facade),
stagecoach (six horses), andes, dist_marker."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, sky, cloud, sun

SKIN = (238, 198, 162)
IRONC = (95, 98, 108)
ROD_DIR = (0.26, -0.966)   # rod path: in under the cheek, out the top of the head

def iron_rod(cr, x, y, s, rot=0.0, blood=0.0):
    """Tamping iron centred at (x, y), lying along angle rot (0 = pointing up). Length 420*s, tapered top."""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-9, 210); cr.line_to(9, 210); cr.line_to(8, -120); cr.line_to(2, -210); cr.line_to(-2, -210); cr.line_to(-8, -120); cr.close_path()
    outline_fill(cr, IRONC, 4)
    cr.set_source_rgba(1, 1, 1, 0.45); cr.set_line_width(3); cr.move_to(-3, 200); cr.line_to(-3, -120); cr.stroke()
    if blood:
        cr.set_source_rgba(0.75, 0.08, 0.08, 0.8 * blood)
        for k, yy in enumerate((-160, -90, -20, 60)): ellipse(cr, 0, yy, 9, 14 + 6 * (k % 2)); cr.fill()
    cr.restore()

def gage(cr, x, yg, s, face=1, rod=-1.0, shock=0.0, patch=False, t=0.0, hold_rod=False, walk=0.0, phase=0.0,
         talk=0.0, smile=0.0, rude=0.0, hat=True, shirt=(190, 60, 50), sit=False):
    """Phineas Gage, railroad foreman. rod in [0,1] = iron passing through the head (0.5 = centred), -1 = none."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    sw = math.sin(phase) * 0.35 * walk
    if not sit:
        for k, a in ((0, sw), (1, -sw)):
            cr.save(); cr.translate(-22 + 44 * k, -210); cr.rotate(a)
            rrect(cr, -20, 0, 40, 210, 12); outline_fill(cr, (70, 80, 110), 5)
            ellipse(cr, 8, 210, 32, 13); outline_fill(cr, (45, 30, 22), 5)
            cr.restore()
    # torso: work shirt + suspenders
    cr.move_to(-85, -460); cr.line_to(85, -460); cr.line_to(95, -190); cr.line_to(-95, -190); cr.close_path(); outline_fill(cr, shirt, 6)
    cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(4)
    for yy in range(-430, -200, 40): cr.move_to(-80, yy); cr.line_to(85, yy); cr.stroke()
    cr.set_source_rgb(0.3, 0.2, 0.12); cr.set_line_width(12)
    for sx in (-40, 40): cr.move_to(sx, -458); cr.line_to(sx * 1.1, -195); cr.stroke()
    rrect(cr, -95, -215, 190, 30, 6); outline_fill(cr, (70, 80, 110), 4)
    # back arm
    cr.save(); cr.translate(-76, -440); cr.rotate(0.15 + (0.2 * math.sin(phase) * walk))
    rrect(cr, -18, 0, 36, 170, 16); outline_fill(cr, shirt, 5); cr.arc(0, 176, 19, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    cr.restore()
    # front arm (holds rod upright if hold_rod)
    ang = -0.15 - (0.6 if hold_rod else 0.0) - talk * (0.9 + 0.25 * math.sin(t * 8)) - rude * 1.5
    cr.save(); cr.translate(76, -440); cr.rotate(ang)
    rrect(cr, -18, 0, 36, 170, 16); outline_fill(cr, shirt, 5)
    cr.arc(0, 176, 19, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    if rude:  # shaking fist
        cr.arc(0, 180, 24, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    cr.restore()
    if hold_rod:
        hx = 76 + math.sin(-ang) * 176; hy = -440 + math.cos(-ang) * 176
        iron_rod(cr, hx, hy - 120, 1.0, 0.0)
        cr.arc(hx, hy, 21, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    # head
    cr.arc(0, -530, 66, 0, 2 * math.pi); outline_fill(cr, SKIN, 6)
    rgb(cr, (95, 60, 35)); cr.arc(0, -545, 66, math.pi * 1.05, math.pi * 1.95); cr.fill()
    cr.move_to(-62, -548); cr.curve_to(-70, -500, -60, -480, -55, -470); cr.line_to(-48, -500); cr.close_path(); cr.fill()
    cr.set_source_rgb(*INK)
    for ex in (-22, 24):
        if patch and ex < 0:
            cr.set_line_width(5); cr.move_to(-64, -575); cr.line_to(40, -520); cr.stroke()
            ellipse(cr, ex, -535, 17, 15); cr.fill(); continue
        if shock > 0:
            cr.arc(ex, -535, 13, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
            cr.arc(ex, -535, 4.5, 0, 2 * math.pi); cr.fill()
        else:
            ellipse(cr, ex, -535, 6, 8); cr.fill()
        if rude:
            cr.set_line_width(6); cr.move_to(ex - 15, -560 + (-6 if ex < 0 else 6) * -1); cr.line_to(ex + 15, -556 + (6 if ex < 0 else -6) * -1); cr.stroke()
    cr.set_line_width(5)
    if shock > 0 or talk > 0 and math.sin(t * 14) > 0:
        ellipse(cr, 4, -484, 12, 13 if shock > 0 else 8); cr.fill()
    elif rude: cr.move_to(-18, -478); cr.curve_to(-6, -490, 10, -490, 22, -478); cr.stroke()
    elif smile: cr.move_to(-20, -492); cr.curve_to(-6, -474, 12, -474, 26, -492); cr.stroke()
    else: cr.move_to(-14, -486); cr.line_to(18, -486); cr.stroke()
    if hat:
        rgb(cr, (70, 55, 40)); ellipse(cr, 0, -585, 88, 14); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
        cr.move_to(-55, -585); cr.curve_to(-55, -650, 55, -650, 55, -585); cr.close_path(); outline_fill(cr, (70, 55, 40), 5)
    if rod >= 0:
        cx = (rod - 0.5) * 900 * ROD_DIR[0] + 10; cy = -500 + (rod - 0.5) * 900 * ROD_DIR[1]
        iron_rod(cr, cx, cy, 1.0, math.atan2(ROD_DIR[0], -ROD_DIR[1]), blood=1.0 if rod > 0.5 else 0.0)
        if 0.25 < rod < 1.2:
            cr.set_source_rgba(1, 0.85, 0.3, 0.7); cr.set_line_width(6)
            for k in range(-1, 2):
                ox = k * 26; cr.move_to(cx + ox - 30 * ROD_DIR[0], cy + 260 + 40); cr.line_to(cx + ox - 30 * ROD_DIR[0] - 20, cy + 420); cr.stroke()
    cr.restore()

def rock_cut(cr, W, H, floor=1550, t=0.0, smoke=0.0):
    """Railroad cut through grey rock in green Vermont hills, rails on the floor."""
    sky(cr, W, H, floor - 300)
    cloud(cr, (150 + t * 10) % 1300 - 150, 260, 0.9)
    rgb(cr, (95, 150, 80))
    cr.move_to(-400, floor - 500); cr.curve_to(100, floor - 700, 500, floor - 520, W + 400, floor - 650); cr.line_to(W + 400, floor); cr.line_to(-400, floor); cr.close_path(); cr.fill()
    for side in (-1, 1):
        x0 = -400 if side < 0 else W + 400; x1 = 260 if side < 0 else W - 260
        cr.move_to(x0, floor - 620); cr.line_to(x1 - side * 60, floor - 560); cr.line_to(x1, floor - 300); cr.line_to(x1 + side * 40, floor); cr.line_to(x0, floor); cr.close_path()
        outline_fill(cr, (140, 135, 125), 6)
        cr.set_source_rgba(0, 0, 0, 0.18); cr.set_line_width(4)
        rnd = random.Random(3 if side < 0 else 5)
        for k in range(9):
            xx = x1 + side * rnd.uniform(20, 300); yy = floor - rnd.uniform(40, 560)
            cr.move_to(xx, yy); cr.line_to(xx + side * rnd.uniform(40, 120), yy + rnd.uniform(-20, 40)); cr.stroke()
    rgb(cr, (150, 120, 85)); cr.rectangle(-400, floor, W + 800, 1200); cr.fill()
    for k in range(-6, 16):
        y = floor + 40 + k * 0 ; xx = 80 + k * 80
        cr.save(); cr.translate(W / 2, floor);
        rgb(cr, (95, 65, 40)); cr.rectangle(-300 - 0, 30 + k * 70, 600, 26); cr.fill()
        cr.restore()
    cr.set_source_rgb(0.35, 0.35, 0.38); cr.set_line_width(14)
    for sx in (-200, 200): cr.move_to(W / 2 + sx, floor + 20); cr.line_to(W / 2 + sx * 2.6, H + 300); cr.stroke()
    if smoke:
        for k in range(7):
            cr.set_source_rgba(0.85, 0.85, 0.85, 0.5 * smoke); cr.arc(300 + k * 90, floor - 350 - 40 * math.sin(k + t), 120, 0, 2 * math.pi); cr.fill()

def powder_hole(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ellipse(cr, 0, 0, 120, 40); outline_fill(cr, (120, 115, 105), 5)
    ellipse(cr, 0, 0, 26, 12); rgb(cr, (20, 15, 15)); cr.fill()
    cr.restore()

def powder_keg(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.move_to(-70, 0); cr.curve_to(-95, -80, -95, -150, -70, -220); cr.line_to(70, -220); cr.curve_to(95, -150, 95, -80, 70, 0); cr.close_path()
    outline_fill(cr, (150, 100, 60), 6)
    cr.set_source_rgb(*INK); cr.set_line_width(6)
    for yy in (-40, -180): cr.move_to(-82, yy); cr.line_to(82, yy); cr.stroke()
    cr.select_font_face("Sans", 0, 1); cr.set_font_size(52); cr.move_to(-62, -95); cr.show_text("POW")
    cr.move_to(-62, -45); cr.set_font_size(40); cr.show_text("DER")
    cr.restore()

def blast(cr, x, y, s, k, t=0.0):
    """Explosion burst, k in [0,1] grows then fades."""
    if k <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    a = max(0.0, 1.2 - k)
    rnd = random.Random(4)
    for col, r0 in (((1, 0.55, 0.1), 1.0), ((1, 0.85, 0.2), 0.7), ((1, 1, 0.85), 0.4)):
        cr.set_source_rgba(*col, min(1, a)); n = 14
        for i in range(n * 2 + 1):
            ang = i * math.pi / n; r = (300 if i % 2 == 0 else 160) * r0 * (0.5 + k)
            r *= 1 + 0.1 * math.sin(t * 30 + i)
            (cr.move_to if i == 0 else cr.line_to)(math.cos(ang) * r, math.sin(ang) * r)
        cr.close_path(); cr.fill()
    cr.set_source_rgba(0.3, 0.25, 0.2, min(1, a))
    for i in range(10):
        ang = rnd.uniform(0, 2 * math.pi); d = 200 + 500 * k * rnd.uniform(0.6, 1.2)
        cr.arc(math.cos(ang) * d, math.sin(ang) * d, 18, 0, 2 * math.pi); cr.fill()
    cr.restore()

def ox(cr, x, yg, s, face=1, t=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    for lx in (-110, -70, 70, 110):
        rrect(cr, lx - 16, -190, 32, 190, 10); outline_fill(cr, (130, 95, 70), 5)
    ellipse(cr, 0, -240, 180, 95); outline_fill(cr, (150, 110, 80), 6)
    rgb(cr, (240, 235, 225)); ellipse(cr, -60, -250, 50, 40); cr.fill()
    cr.save(); cr.translate(185, -260 + 6 * math.sin(t * 3))
    ellipse(cr, 0, 0, 70, 58); outline_fill(cr, (150, 110, 80), 6)
    ellipse(cr, 40, 22, 38, 28); outline_fill(cr, (215, 160, 140), 4)
    cr.set_source_rgb(*INK); cr.arc(10, -18, 8, 0, 2 * math.pi); cr.fill()
    for sx in (-1, 1):
        cr.move_to(-20, -40); cr.curve_to(-40 + 10 * sx, -100, -80 + 30 * sx, -110, -100 + 50 * sx, -90); cr.set_line_width(14); cr.set_source_rgb(*INK); cr.stroke_preserve()
        cr.set_source_rgb(0.95, 0.92, 0.82); cr.set_line_width(8); cr.stroke()
    cr.restore()
    cr.restore()

def cart(cr, x, yg, s, t=0.0, wheel=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s, s)
    rrect(cr, -230, -260, 460, 120, 8); outline_fill(cr, (160, 110, 65), 6)
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    for xx in range(-200, 230, 70): cr.move_to(xx, -260); cr.line_to(xx, -140); cr.stroke()
    cr.set_line_width(12); cr.move_to(230, -170); cr.line_to(400, -190); cr.stroke()
    for wx in (-130, 130):
        cr.arc(wx, -100, 100, 0, 2 * math.pi); outline_fill(cr, (120, 80, 45), 7)
        cr.set_source_rgb(*INK); cr.set_line_width(6)
        for k in range(6):
            a = wheel + k * math.pi / 3; cr.move_to(wx, -100); cr.line_to(wx + 90 * math.cos(a), -100 + 90 * math.sin(a)); cr.stroke()
    cr.restore()

def brain_side(cr, x, y, s, dmg=0.0, rod=0.0, t=0.0):
    """Side-view head outline with brain; dmg reddens the front lobe, rod draws the path."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -380, -420, 760, 820, 30); outline_fill(cr, (20, 30, 45), 8)
    cr.set_source_rgba(0.75, 0.9, 1.0, 0.9); cr.set_line_width(9)
    cr.move_to(-180, 300); cr.curve_to(-260, 150, -300, -60, -240, -200); cr.curve_to(-140, -360, 160, -380, 250, -200)
    cr.curve_to(290, -120, 290, -40, 280, 20); cr.line_to(320, 110); cr.line_to(280, 130); cr.curve_to(290, 200, 260, 250, 200, 260)
    cr.line_to(60, 300); cr.stroke()
    # brain
    cr.move_to(-210, 60); cr.curve_to(-280, -60, -220, -300, 0, -300); cr.curve_to(200, -300, 270, -160, 240, -40)
    cr.curve_to(230, 40, 120, 80, 0, 70); cr.curve_to(-80, 120, -170, 120, -210, 60); cr.close_path()
    rgb(cr, (235, 160, 170)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    cr.set_source_rgba(0.5, 0.2, 0.25, 0.6); cr.set_line_width(5)
    for k in range(6):
        cr.move_to(-180 + k * 70, -250 + 10 * (k % 2)); cr.curve_to(-160 + k * 70, -150, -200 + k * 70, -50, -150 + k * 70, 40); cr.stroke()
    if dmg:
        cr.set_source_rgba(0.9, 0.1, 0.1, 0.55 * dmg + 0.15 * dmg * math.sin(t * 8))
        ellipse(cr, 150, -140, 110, 130); cr.fill()
    # brain stem (safe)
    rrect(cr, -110, 60, 60, 160, 25); rgb(cr, (225, 150, 160)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    # eye socket
    cr.set_source_rgba(0.75, 0.9, 1.0, 0.9); cr.set_line_width(8); ellipse(cr, 215, 60, 40, 32); cr.stroke()
    if rod:
        L = 900 * rod
        cr.set_source_rgba(1, 0.85, 0.2, 0.9); cr.set_line_width(26); cr.set_line_cap(1)
        x0, y0 = 220, 420; dx, dy = -0.12, -0.99
        cr.move_to(x0, y0); cr.line_to(x0 + dx * L, y0 + dy * L); cr.stroke()
        cr.set_line_cap(0)
    cr.restore()

def skull_rod(cr, x, y, s, rod=True):
    """Pale skull with the iron passing through it (museum piece)."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    if rod: iron_rod(cr, 35, -60, 1.45, 0.18)
    cr.move_to(-150, 60); cr.curve_to(-200, -60, -170, -250, 0, -260); cr.curve_to(170, -250, 200, -60, 150, 60)
    cr.curve_to(140, 110, 110, 130, 90, 140); cr.line_to(80, 210); cr.line_to(-80, 210); cr.line_to(-90, 140); cr.curve_to(-110, 130, -140, 110, -150, 60); cr.close_path()
    outline_fill(cr, (238, 230, 205), 7)
    rgb(cr, (40, 30, 30))
    for ex in (-65, 65): ellipse(cr, ex, 10, 45, 40); cr.fill()
    cr.move_to(0, 60); cr.line_to(-20, 110); cr.line_to(20, 110); cr.close_path(); cr.fill()
    cr.set_source_rgb(*INK); cr.set_line_width(4)
    for k in range(6): cr.move_to(-60 + k * 24, 160); cr.line_to(-60 + k * 24, 205); cr.stroke()
    # exit hole on top
    rgb(cr, (40, 30, 30)); ellipse(cr, 10, -225, 30, 16); cr.fill()
    if rod:
        cr.save(); cr.rectangle(-300, -600, 600, 380); cr.clip(); iron_rod(cr, 35, -60, 1.45, 0.18); cr.restore()
    cr.restore()

def museum_case(cr, x, base, s, label="HARVARD"):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    rrect(cr, -260, -260, 520, 260, 10); outline_fill(cr, (110, 70, 45), 6)
    rgb(cr, (240, 230, 200)); cr.rectangle(-150, -180, 300, 70); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    cr.select_font_face("Sans", 0, 1); cr.set_font_size(48); ext = cr.text_extents(label); cr.move_to(-ext[2] / 2, -128); cr.show_text(label)
    skull_rod(cr, -60, -480, 0.75)
    iron_rod(cr, 150, -560, 1.05, 0.0)
    cr.set_source_rgba(0.75, 0.9, 1.0, 0.18); cr.rectangle(-250, -1000, 500, 740); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.7); cr.set_line_width(6); cr.rectangle(-250, -1000, 500, 740); cr.stroke()
    cr.set_line_width(10); cr.move_to(-200, -950); cr.line_to(-120, -870); cr.stroke(); cr.move_to(-200, -880); cr.line_to(-170, -850); cr.stroke()
    cr.restore()

def museum_hall(cr, W, H, floor=1550):
    rgb(cr, (75, 60, 70)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    for cx in (40, W - 40):
        rgb(cr, (200, 190, 170)); cr.rectangle(cx - 55, -600, 110, floor + 600); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    cr.set_source_rgba(1, 0.95, 0.8, 0.12); cr.move_to(380, -600); cr.line_to(700, -600); cr.line_to(900, floor); cr.line_to(180, floor); cr.close_path(); cr.fill()
    rgb(cr, (120, 85, 60)); cr.rectangle(-400, floor, W + 800, 1200); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.2); cr.set_line_width(4)
    for k in range(12): cr.move_to(-400 + k * 160, floor); cr.line_to(-900 + k * 260, H + 400); cr.stroke()

def barnum(cr, W, H, base, t=0.0):
    """Barnum's American Museum, New York: big banner facade with flags."""
    rgb(cr, (160, 200, 230)); cr.rectangle(-400, -600, W + 800, base + 600); cr.fill()
    rrect(cr, 30, base - 1150, W - 60, 1150, 6); outline_fill(cr, (215, 200, 170), 7)
    rgb(cr, (190, 40, 45)); cr.rectangle(30, base - 1150, W - 60, 140); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    cr.set_source_rgb(1, 0.92, 0.6); cr.select_font_face("Serif", 0, 1); cr.set_font_size(78)
    txt = "AMERICAN MUSEUM"; e = cr.text_extents(txt); cr.move_to(W / 2 - e[2] / 2, base - 1050); cr.show_text(txt)
    cols = [(60, 110, 190), (230, 190, 60), (90, 160, 90), (200, 80, 140)]
    for k in range(4):
        px = 80 + k * 240
        rgb(cr, cols[k]); cr.rectangle(px, base - 980, 200, 300); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
        cr.set_source_rgb(1, 1, 1); cr.set_font_size(54); cr.move_to(px + 60, base - 800); cr.show_text("?!" if k % 2 else "!")
    for k in range(5):
        px = 90 + k * 225
        rgb(cr, (60, 50, 60)); rrect(cr, px, base - 600, 130, 220, 60); cr.fill()
        rgb(cr, (255, 220, 140)); rrect(cr, px + 12, base - 588, 106, 196, 52); cr.fill()
    for k in range(6):
        fx = 60 + k * 190; cr.set_source_rgb(*INK); cr.set_line_width(5); cr.move_to(fx, base - 1150); cr.line_to(fx, base - 1300); cr.stroke()
        w = 6 * math.sin(t * 6 + k)
        rgb(cr, (200, 40, 45) if k % 2 else (40, 70, 160)); cr.move_to(fx, base - 1300); cr.line_to(fx + 90, base - 1275 + w); cr.line_to(fx, base - 1250); cr.close_path(); cr.fill()
    rgb(cr, (130, 125, 120)); cr.rectangle(-400, base, W + 800, 1200); cr.fill()

def andes(cr, W, H, hor, t=0.0):
    g = cairo.LinearGradient(0, 0, 0, hor); g.add_color_stop_rgb(0, 0.35, 0.6, 0.9); g.add_color_stop_rgb(1, 0.85, 0.9, 0.95)
    cr.set_source(g); cr.rectangle(-400, -600, W + 800, hor + 600); cr.fill()
    sun(cr, 200, 380, 80)
    for k, (cx, h, w, col) in enumerate(((150, 700, 520, (120, 110, 140)), (650, 850, 600, (105, 95, 125)), (1100, 650, 480, (125, 115, 145)))):
        cr.move_to(cx - w, hor); cr.line_to(cx, hor - h); cr.line_to(cx + w, hor); cr.close_path(); outline_fill(cr, col, 6)
        rgb(cr, (250, 250, 255)); cr.move_to(cx - w * 0.28, hor - h * 0.72); cr.line_to(cx, hor - h); cr.line_to(cx + w * 0.28, hor - h * 0.72)
        cr.line_to(cx + w * 0.1, hor - h * 0.66); cr.line_to(cx, hor - h * 0.74); cr.line_to(cx - w * 0.12, hor - h * 0.65); cr.close_path(); cr.fill()
    rgb(cr, (190, 160, 110)); cr.rectangle(-400, hor, W + 800, 1500); cr.fill()
    rgb(cr, (165, 135, 90)); cr.move_to(-400, hor + 120); cr.curve_to(300, hor + 60, 700, hor + 200, W + 400, hor + 110); cr.line_to(W + 400, hor + 260); cr.curve_to(600, hor + 340, 300, hor + 200, -400, hor + 280); cr.close_path(); cr.fill()

def stagecoach(cr, x, yg, s, t=0.0, horses=6, driver=None):
    """Red stagecoach pulled by up to six small horses to the right; driver(cr, x, y) draws the driver on top."""
    cr.save(); cr.translate(x, yg); cr.scale(s, s)
    b = 6 * abs(math.sin(t * 9))
    for k in range(horses // 2):
        for row in (0, 1):
            hx = 420 + k * 300 + row * 40; hy = -20 * row
            _horse(cr, hx, hy - b * (k % 2), 0.9, t + k * 0.4 + row * 0.2)
    cr.set_source_rgb(*INK); cr.set_line_width(5); cr.move_to(240, -260); cr.line_to(420 + (horses // 2) * 300, -230); cr.stroke()
    cr.move_to(-250, -560 - b); cr.curve_to(-280, -380, -260, -200, -220, -160); cr.line_to(220, -160); cr.curve_to(260, -200, 280, -380, 250, -560 - b); cr.close_path()
    outline_fill(cr, (180, 45, 40), 7)
    rgb(cr, (240, 200, 110)); rrect(cr, -160, -500 - b, 320, 160, 14); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    rgb(cr, (80, 60, 50)); rrect(cr, -130, -480 - b, 110, 120, 10); cr.fill(); rrect(cr, 20, -480 - b, 110, 120, 10); cr.fill()
    rrect(cr, 150, -640 - b, 120, 90, 8); outline_fill(cr, (120, 80, 50), 5)
    if driver: driver(cr, 210, -620 - b)
    for wx, r in ((-170, 110), (180, 90)):
        cr.arc(wx, -110 + (110 - r), r, 0, 2 * math.pi); outline_fill(cr, (230, 190, 70), 7)
        cr.set_source_rgb(*INK); cr.set_line_width(6)
        for k in range(8):
            a = t * 8 + k * math.pi / 4; cr.move_to(wx, -110 + (110 - r)); cr.line_to(wx + r * 0.9 * math.cos(a), -110 + (110 - r) + r * 0.9 * math.sin(a)); cr.stroke()
    cr.restore()

def _horse(cr, x, yg, s, t):
    cr.save(); cr.translate(x, yg); cr.scale(s, s)
    for k, lx in enumerate((-80, -50, 60, 90)):
        a = 0.4 * math.sin(t * 12 + k * 1.6)
        cr.save(); cr.translate(lx, -150); cr.rotate(a); rrect(cr, -11, 0, 22, 150, 8); outline_fill(cr, (110, 75, 50), 4); cr.restore()
    ellipse(cr, 0, -190, 130, 60); outline_fill(cr, (130, 85, 55), 5)
    cr.move_to(90, -220); cr.line_to(150, -320); cr.line_to(200, -300); cr.line_to(130, -190); cr.close_path(); outline_fill(cr, (130, 85, 55), 5)
    ellipse(cr, 190, -300, 45, 25); outline_fill(cr, (130, 85, 55), 5)
    rgb(cr, (50, 35, 25)); cr.move_to(95, -235); cr.line_to(150, -330); cr.line_to(135, -300); cr.line_to(85, -210); cr.close_path(); cr.fill()
    cr.move_to(-125, -200); cr.curve_to(-170, -180, -170, -120, -150, -100); cr.set_line_width(14); cr.stroke()
    cr.restore()

def dist_marker(cr, x0, x1, y, k, label_fn=None):
    """Dashed arc from x0 to x1 drawn to fraction k."""
    cr.save(); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(8); cr.set_dash([26, 18])
    n = 40; m = max(1, int(n * k))
    for i in range(m + 1):
        f = i / n; xx = x0 + (x1 - x0) * f; yy = y - 500 * math.sin(math.pi * f)
        (cr.move_to if i == 0 else cr.line_to)(xx, yy)
    cr.stroke(); cr.restore()
