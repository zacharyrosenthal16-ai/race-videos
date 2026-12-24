"""Eiffel Tower con (Victor Lustig) drawings: eiffel, paris, conman (top hat count), hotel, money_box,
sea, liner, jail (bedsheet rope + window washer), island prison, certificate, girders, sold_sign, envelope."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, sky, cloud

SKIN = (238, 198, 162)
IRON = (120, 85, 60)
RUST = (175, 90, 45)

def eiffel(cr, x, base, s, rust=0.0, t=0.0, tilt=0.0, col=IRON):
    """Eiffel Tower, base centre at (x, base); about 1250*s tall."""
    cr.save(); cr.translate(x, base); cr.rotate(tilt); cr.scale(s, s)
    def leg(sign):
        cr.move_to(sign * 330, 0); cr.curve_to(sign * 230, -250, sign * 120, -520, sign * 70, -820)
        cr.line_to(sign * 40, -820); cr.curve_to(sign * 80, -520, sign * 160, -260, sign * 220, 0); cr.close_path()
    for sg in (-1, 1): leg(sg); outline_fill(cr, col, 6)
    # arch between legs
    cr.move_to(-260, -170); cr.curve_to(-150, -330, 150, -330, 260, -170); cr.line_to(270, -200)
    cr.curve_to(150, -370, -150, -370, -270, -200); cr.close_path(); outline_fill(cr, col, 5)
    # lattice crosses
    cr.set_source_rgba(*INK, 0.55); cr.set_line_width(3)
    for sg in (-1, 1):
        for k in range(10):
            y0 = -k * 80; y1 = y0 - 80
            def xi(y, outer):
                f = -y / 820.0
                return sg * ((330 - 260 * f ** 0.8) if outer else (220 - 180 * f ** 0.8))
            cr.move_to(xi(y0, True), y0); cr.line_to(xi(y1, False), y1)
            cr.move_to(xi(y0, False), y0); cr.line_to(xi(y1, True), y1)
        cr.stroke()
    # platforms
    for (y, w, h) in ((-330, 300, 34), (-640, 170, 26), (-1100, 70, 22)):
        rrect(cr, -w, y - h, 2 * w, h, 4); outline_fill(cr, col, 5)
    # upper shaft
    cr.move_to(-70, -820); cr.line_to(-28, -1100); cr.line_to(28, -1100); cr.line_to(70, -820); cr.close_path(); outline_fill(cr, col, 5)
    cr.set_source_rgba(*INK, 0.55); cr.set_line_width(3)
    for k in range(6):
        y0 = -820 - k * 46; y1 = y0 - 46
        w0 = 70 - 42 * (k / 6); w1 = 70 - 42 * ((k + 1) / 6)
        cr.move_to(-w0, y0); cr.line_to(w1, y1); cr.move_to(w0, y0); cr.line_to(-w1, y1)
    cr.stroke()
    cr.move_to(-20, -1122); cr.line_to(0, -1250); cr.line_to(20, -1122); cr.close_path(); outline_fill(cr, col, 4)
    if rust > 0:
        rnd = random.Random(5)
        for k in range(26):
            yy = -rnd.uniform(20, 1050); f = -yy / 820.0
            half = max(30, 300 - 260 * min(1, f) ** 0.8)
            xx = rnd.uniform(-half, half)
            ellipse(cr, xx, yy, rnd.uniform(10, 26), rnd.uniform(6, 14)); rgb(cr, RUST, 0.85 * rust); cr.fill()
    cr.restore()

def paris(cr, W, H, hor, t, dusk=0.0):
    sky(cr, W, H, hor, top=(110 - 50 * dusk, 170 - 80 * dusk, 225 - 60 * dusk), bot=(250, 210 - 40 * dusk, 170 - 40 * dusk))
    cloud(cr, (150 + t * 10) % 1300 - 150, 260, 0.9); cloud(cr, (760 + t * 7) % 1300 - 150, 480, 0.6)
    rnd = random.Random(3); x = -300
    while x < W + 300:
        w = rnd.randint(130, 220); h = rnd.randint(160, 300)
        rgb(cr, (200, 185, 160)); cr.rectangle(x, hor - h, w, h + 5); cr.fill()
        rgb(cr, (95, 105, 125)); cr.move_to(x - 8, hor - h); cr.line_to(x + 20, hor - h - 60); cr.line_to(x + w - 20, hor - h - 60); cr.line_to(x + w + 8, hor - h); cr.close_path(); cr.fill()
        rgb(cr, (70, 80, 100))
        for wx in range(x + 18, x + w - 30, 46):
            for wy in range(hor - h + 30, hor - 40, 70): cr.rectangle(wx, wy, 22, 36); cr.fill()
        x += w + rnd.randint(-10, 10)
    rgb(cr, (150, 140, 125)); cr.rectangle(-400, hor, W + 800, H); cr.fill()

def conman(cr, x, yg, s, face=1, smirk=1.0, point=0.0, t=0.0, wave=0.0, shock=0.0, suit=(40, 40, 60), cane=True, hat=True, sad=0.0):
    """'Count' Lustig: top hat, thin mustache, dark suit, red tie, cane."""
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    for k in range(2):
        rrect(cr, -42 + 48 * k, -210, 36, 210, 12); outline_fill(cr, suit, 5)
        ellipse(cr, -20 + 48 * k + 6, 0, 32, 13); outline_fill(cr, (20, 18, 18), 5)
    cr.move_to(-88, -460); cr.line_to(88, -460); cr.line_to(100, -190); cr.line_to(-100, -190); cr.close_path(); outline_fill(cr, suit, 6)
    rgb(cr, (245, 245, 240)); cr.move_to(-30, -460); cr.line_to(0, -380); cr.line_to(30, -460); cr.close_path(); cr.fill()
    cr.move_to(-9, -455); cr.line_to(9, -455); cr.line_to(14, -330); cr.line_to(0, -310); cr.line_to(-14, -330); cr.close_path(); outline_fill(cr, (200, 30, 40), 3)
    cr.set_source_rgb(0.95, 0.8, 0.2); cr.arc(-50, -400, 7, 0, 2 * math.pi); cr.fill()  # lapel pin
    # back arm with cane
    cr.save(); cr.translate(-78, -440); cr.rotate(0.12)
    rrect(cr, -18, 0, 36, 170, 16); outline_fill(cr, suit, 5); cr.arc(0, 176, 19, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    cr.restore()
    if cane:
        cr.set_source_rgb(*INK); cr.set_line_width(16); cr.move_to(-58, -270); cr.line_to(-70, 0); cr.stroke()
        cr.set_source_rgb(0.25, 0.15, 0.1); cr.set_line_width(9); cr.move_to(-58, -270); cr.line_to(-70, 0); cr.stroke()
        cr.set_source_rgb(0.95, 0.8, 0.2); cr.arc(-58, -275, 12, 0, 2 * math.pi); cr.fill()
    # front arm
    ang = -0.15 - point * 1.4 - wave * (1.9 + 0.3 * math.sin(t * 10))
    cr.save(); cr.translate(78, -440); cr.rotate(ang)
    rrect(cr, -18, 0, 36, 170, 16); outline_fill(cr, suit, 5); cr.arc(0, 176, 19, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    cr.restore()
    # head
    cr.arc(0, -530, 66, 0, 2 * math.pi); outline_fill(cr, SKIN, 6)
    rgb(cr, (40, 30, 25)); cr.arc(0, -548, 66, math.pi * 1.0, math.pi * 2.0); cr.fill()
    cr.set_source_rgb(*INK)
    for ex in (-23, 23):
        if shock > 0:
            cr.arc(ex, -535, 12, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
            cr.arc(ex, -535, 4, 0, 2 * math.pi); cr.fill()
        else:
            ellipse(cr, ex, -535, 6, 7 if smirk < 0.5 else 4); cr.fill()
            cr.set_line_width(5); cr.move_to(ex - 14, -553 + (4 if ex < 0 else -2) * smirk); cr.line_to(ex + 14, -553 - (2 if ex < 0 else -4) * smirk); cr.stroke()
    # mustache
    cr.set_line_width(7); cr.move_to(-30, -500); cr.curve_to(-15, -510, -5, -506, 0, -502); cr.curve_to(5, -506, 15, -510, 30, -500); cr.stroke()
    cr.set_line_width(5)
    if shock > 0: ellipse(cr, 0, -480, 11, 13); cr.fill()
    elif sad > 0: cr.move_to(-16, -478); cr.curve_to(-6, -488, 6, -488, 16, -478); cr.stroke()
    else: cr.move_to(-18, -488 + 4 * (1 - smirk)); cr.curve_to(-4, -480, 10, -478, 22, -492 * 1.0); cr.stroke()
    if hat:
        ellipse(cr, 0, -585, 96, 16); outline_fill(cr, (25, 25, 30), 5)
        rrect(cr, -58, -720, 116, 140, 8); outline_fill(cr, (25, 25, 30), 5)
        rgb(cr, (170, 30, 40)); cr.rectangle(-58, -612, 116, 20); cr.fill()
    cr.restore()

def hotel(cr, W, H, floor=1550, t=0.0):
    """Luxury hotel salon: red walls, gold columns, chandelier, carpet."""
    rgb(cr, (140, 35, 45)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(1, 0.85, 0.5, 0.12)
    for x in range(-300, W + 300, 90):
        cr.rectangle(x, -600, 30, floor + 600); cr.fill()
    for cx in (60, W - 60):
        rgb(cr, (215, 175, 80)); cr.rectangle(cx - 45, -600, 90, floor + 600); cr.fill_preserve()
        cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    # window with view of tower
    cr.save(); rrect(cr, 330, 380, 420, 600, 200); cr.clip()
    rgb(cr, (150, 200, 235)); cr.paint()
    eiffel(cr, 540, 1000, 0.45)
    cr.restore()
    rrect(cr, 330, 380, 420, 600, 200); cr.set_source_rgb(0.85, 0.7, 0.3); cr.set_line_width(18); cr.stroke()
    # chandelier
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(540, -600); cr.line_to(540, 160); cr.stroke()
    ellipse(cr, 540, 190, 160, 34); outline_fill(cr, (230, 190, 90), 5)
    for k in range(7):
        bx = 400 + k * 47
        cr.set_source_rgba(1, 0.95, 0.6, 0.35 + 0.1 * math.sin(t * 7 + k)); cr.arc(bx, 165, 26, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(1, 0.95, 0.75); cr.arc(bx, 165, 8, 0, 2 * math.pi); cr.fill()
    rgb(cr, (90, 20, 30)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()
    rgb(cr, (200, 160, 70)); cr.rectangle(-400, floor, W + 800, 14); cr.fill()

def girders(cr, x, base, s, n=9, seed=2):
    """Pile of scrap iron beams."""
    rnd = random.Random(seed)
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    for k in range(n):
        cr.save(); cr.translate(rnd.uniform(-220, 220), -k * 26 - rnd.uniform(0, 20)); cr.rotate(rnd.uniform(-0.35, 0.35))
        rrect(cr, -170, -16, 340, 32, 4); outline_fill(cr, IRON if k % 2 else RUST, 5)
        cr.set_source_rgba(*INK, 0.5); cr.set_line_width(3)
        for j in range(-150, 160, 50): cr.move_to(j, -16); cr.line_to(j + 30, 16)
        cr.stroke(); cr.restore()
    cr.restore()

def sold_sign(cr, x, y, s, rot=0.0, txt="SOLD!"):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -170, -70, 340, 140, 14); outline_fill(cr, (220, 40, 40), 7)
    cr.select_font_face("DejaVu Sans", 0, 1); cr.set_font_size(92)
    ext = cr.text_extents(txt); cr.move_to(-ext[2] / 2 - ext[0], 34); cr.set_source_rgb(1, 1, 1); cr.show_text(txt)
    cr.restore()

def envelope(cr, x, y, s, rot=0.0, bills=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    if bills > 0:
        for k in range(3):
            cr.save(); cr.translate(-40 + k * 30, -60 - 30 * bills); cr.rotate(-0.15 + k * 0.12)
            rrect(cr, -80, -40, 160, 80, 6); outline_fill(cr, (130, 190, 110), 4)
            cr.set_source_rgb(0.2, 0.45, 0.2); cr.select_font_face("DejaVu Sans", 0, 1); cr.set_font_size(44); cr.move_to(-14, 16); cr.show_text("$")
            cr.restore()
    rrect(cr, -130, -80, 260, 160, 8); outline_fill(cr, (240, 225, 190), 5)
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(-130, -80); cr.line_to(0, 10); cr.line_to(130, -80); cr.stroke()
    cr.restore()

def money_box(cr, x, y, s, t=0.0, out=0.0, crank=0.0):
    """Mahogany 'money printing' box with crank; out = 0..1 bill sliding out of the slot."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -230, -150, 460, 300, 18); outline_fill(cr, (120, 55, 30), 7)
    cr.set_source_rgba(0, 0, 0, 0.15); cr.set_line_width(4)
    for k in range(-200, 220, 40): cr.move_to(k, -140); cr.curve_to(k + 15, -40, k - 15, 40, k + 5, 140)
    cr.stroke()
    for cx in (-200, 200):
        for cy in (-120, 120): cr.set_source_rgb(0.9, 0.75, 0.3); cr.arc(cx, cy, 10, 0, 2 * math.pi); cr.fill()
    rrect(cr, -150, -30, 300, 22, 6); rgb(cr, (30, 20, 15)); cr.fill()
    for k, v in enumerate((0.3, 0.7)):
        cr.arc(-120 + k * 80, 70, 22, 0, 2 * math.pi); outline_fill(cr, (210, 180, 90), 4)
        cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(-120 + k * 80, 70); cr.line_to(-120 + k * 80 + 18 * math.cos(v * 6), 70 + 18 * math.sin(v * 6)); cr.stroke()
    # crank
    cr.save(); cr.translate(230, 0); cr.rotate(crank)
    cr.set_source_rgb(*INK); cr.set_line_width(16); cr.move_to(0, 0); cr.line_to(80, 0); cr.stroke()
    cr.set_source_rgb(0.75, 0.75, 0.8); cr.set_line_width(9); cr.move_to(0, 0); cr.line_to(80, 0); cr.stroke()
    cr.arc(80, 0, 18, 0, 2 * math.pi); outline_fill(cr, (170, 40, 40), 4)
    cr.restore()
    if out > 0:
        cr.save(); cr.translate(0, -30 - 70 * out); rrect(cr, -110, -50, 220, 100, 6); outline_fill(cr, (130, 190, 110), 5)
        cr.set_source_rgb(0.2, 0.45, 0.2); cr.select_font_face("DejaVu Sans", 0, 1); cr.set_font_size(60); cr.move_to(-40, 22); cr.show_text("$100")
        cr.restore()
    cr.restore()

def sea(cr, W, H, hor, t, col=(40, 110, 160)):
    rgb(cr, col); cr.rectangle(-400, hor, W + 800, H); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(5)
    for row in range(8):
        y = hor + 40 + row * 90
        for k in range(-2, 9):
            x = k * 170 + (t * 40 * (1 + row % 3)) % 170 + (row % 2) * 85
            cr.move_to(x, y); cr.curve_to(x + 25, y - 12, x + 50, y - 12, x + 75, y); cr.stroke()

def liner(cr, x, y, s, t=0.0):
    """Ocean liner, waterline centre at (x, y), facing right."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for k in range(3):
        fx = -170 + k * 150
        rrect(cr, fx - 34, -330, 68, 140, 6); outline_fill(cr, (220, 90, 40), 5)
        rgb(cr, (30, 30, 30)); cr.rectangle(fx - 34, -330, 68, 34); cr.fill()
        for j in range(3):
            cr.set_source_rgba(0.5, 0.5, 0.55, 0.5 - j * 0.12); cr.arc(fx - 30 - j * 50 - (t * 30) % 50, -380 - j * 40, 30 + j * 10, 0, 2 * math.pi); cr.fill()
    rrect(cr, -300, -200, 560, 70, 6); outline_fill(cr, (245, 245, 240), 5)
    cr.move_to(-420, -130); cr.line_to(430, -130); cr.line_to(330, 40); cr.line_to(-380, 40); cr.close_path(); outline_fill(cr, (30, 32, 40), 6)
    rgb(cr, (190, 30, 40)); cr.rectangle(-385, 10, 720, 30); cr.fill()
    cr.set_source_rgb(1, 0.95, 0.7)
    for k in range(-360, 360, 50): cr.arc(k, -80, 10, 0, 2 * math.pi); cr.fill()
    cr.restore()

def jail(cr, W, H, base=1700, t=0.0):
    """Tall grey jail facade with barred windows."""
    rgb(cr, (95, 110, 130)); cr.rectangle(-400, -600, W + 800, base + 600); cr.fill()
    rgb(cr, (150, 150, 145)); cr.rectangle(-400, -600, W + 800, base + 600); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(4)
    for y in range(-600, base, 60):
        cr.move_to(-400, y); cr.line_to(W + 400, y)
        off = 0 if (y // 60) % 2 else 60
        for x in range(-400 + off, W + 400, 120): cr.move_to(x, y); cr.line_to(x, y + 60)
    cr.stroke()
    for wx in (180, 540, 900):
        for wy in (100, 520, 940):
            rrect(cr, wx - 70, wy, 140, 200, 8); outline_fill(cr, (30, 32, 40), 6)
            cr.set_source_rgb(0.55, 0.55, 0.6); cr.set_line_width(10)
            for bx in range(-45, 50, 30): cr.move_to(wx + bx, wy); cr.line_to(wx + bx, wy + 200)
            cr.stroke()
    rgb(cr, (90, 90, 95)); cr.rectangle(-400, base, W + 800, 2000); cr.fill()

def sheet_rope(cr, x, y0, y1, t=0.0):
    """Knotted bedsheet rope hanging from (x, y0) down to y1."""
    n = int((y1 - y0) / 110) + 1
    for k in range(n):
        yy = y0 + k * 110; sw = 6 * math.sin(t * 3 + k)
        cr.move_to(x - 22 + sw, yy); cr.line_to(x + 22 + sw, yy); cr.line_to(x + 16 + sw, yy + 100); cr.line_to(x - 16 + sw, yy + 100); cr.close_path()
        outline_fill(cr, (245, 245, 250), 4)
        ellipse(cr, x + sw, yy + 104, 22, 14); outline_fill(cr, (230, 230, 240), 4)

def washer(cr, x, y, s, t=0.0, face=1):
    """Little climber on a rope in overalls with a bucket and squeegee (hands at y)."""
    cr.save(); cr.translate(x, y); cr.scale(s * face, s)
    for sg in (-1, 1):
        cr.save(); cr.translate(sg * 30, 20); cr.rotate(sg * 0.5 + 0.2 * math.sin(t * 8)); rrect(cr, -14, 0, 28, 120, 12); outline_fill(cr, (70, 110, 170), 4); cr.restore()
    rrect(cr, -60, 0, 120, 160, 30); outline_fill(cr, (70, 110, 170), 5)
    for sg in (-1, 1):
        cr.save(); cr.translate(sg * 50, 150); cr.rotate(sg * 0.2); rrect(cr, -16, 0, 32, 140, 12); outline_fill(cr, (70, 110, 170), 4)
        ellipse(cr, 0, 145, 24, 12); outline_fill(cr, (30, 25, 25), 4); cr.restore()
    cr.arc(0, -50, 52, 0, 2 * math.pi); outline_fill(cr, SKIN, 5)
    rgb(cr, (200, 60, 40)); cr.arc(0, -66, 54, math.pi, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK)
    for ex in (-17, 17): ellipse(cr, ex, -52, 5, 6); cr.fill()
    cr.set_line_width(5); cr.move_to(-25, -26); cr.curve_to(-10, -32, 10, -32, 25, -26); cr.stroke()
    cr.move_to(-16, -18); cr.curve_to(-4, -10, 8, -10, 18, -20); cr.stroke()
    # bucket
    cr.move_to(70, 90); cr.line_to(130, 90); cr.line_to(122, 160); cr.line_to(78, 160); cr.close_path(); outline_fill(cr, (170, 170, 180), 4)
    cr.restore()

def island(cr, W, H, hor, t, dusk=0.6):
    sky(cr, W, H, hor, top=(60, 70, 110), bot=(230, 150, 120))
    sea(cr, W, H, hor, t, col=(30, 70, 110))
    cr.move_to(80, hor + 30); cr.curve_to(200, hor - 160, 880, hor - 180, 1010, hor + 30); cr.close_path(); outline_fill(cr, (90, 80, 70), 6)
    rgb(cr, (200, 195, 180)); cr.rectangle(300, hor - 330, 420, 200); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    cr.set_source_rgb(0.2, 0.2, 0.25)
    for wx in range(320, 700, 40): cr.rectangle(wx, hor - 300, 16, 30); cr.rectangle(wx, hor - 230, 16, 30)
    cr.fill()
    rgb(cr, (220, 215, 200)); cr.rectangle(760, hor - 400, 50, 260); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.stroke()
    ang = t * 1.5
    cr.set_source_rgba(1, 0.95, 0.6, 0.35); cr.move_to(785, hor - 410)
    cr.line_to(785 + 900 * math.cos(ang - 0.08), hor - 410 + 200 * math.sin(ang - 0.08)); cr.line_to(785 + 900 * math.cos(ang + 0.08), hor - 410 + 200 * math.sin(ang + 0.08)); cr.close_path(); cr.fill()
    cr.set_source_rgb(1, 0.95, 0.6); cr.arc(785, hor - 410, 18, 0, 2 * math.pi); cr.fill()

def certificate(cr, x, y, s, rot=0.0, stamp=0.0, job=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -300, -380, 600, 760, 10); outline_fill(cr, (245, 238, 215), 6)
    cr.set_source_rgb(0.3, 0.25, 0.2); cr.select_font_face("DejaVu Serif", 0, 1)
    cr.set_font_size(40); e = cr.text_extents("CERTIFICATE"); cr.move_to(-e[2] / 2, -300); cr.show_text("CERTIFICATE")
    cr.set_font_size(30); e = cr.text_extents("OF DEATH"); cr.move_to(-e[2] / 2, -255); cr.show_text("OF DEATH")
    cr.set_source_rgba(0.3, 0.25, 0.2, 0.35); cr.set_line_width(5)
    for k in range(7): cr.move_to(-240, -190 + k * 50); cr.line_to(240 - (k % 3) * 60, -190 + k * 50)
    cr.stroke()
    cr.set_source_rgb(0.3, 0.25, 0.2); cr.select_font_face("DejaVu Sans", 0, 1); cr.set_font_size(30)
    cr.move_to(-240, 200); cr.show_text("OCCUPATION:")
    if job > 0:
        cr.set_source_rgba(0.1, 0.15, 0.5, min(1.0, job)); cr.select_font_face("DejaVu Serif", 1, 1); cr.set_font_size(42)
        cr.move_to(-240, 260); cr.show_text("Apprentice"); cr.move_to(-240, 310); cr.show_text("Salesman")
    if stamp > 0:
        cr.save(); cr.translate(150, -40); cr.rotate(-0.3); cr.scale(stamp, stamp)
        cr.set_source_rgba(0.8, 0.1, 0.1, 0.8); cr.set_line_width(8); rrect(cr, -130, -50, 260, 100, 10); cr.stroke()
        cr.select_font_face("DejaVu Sans", 0, 1); cr.set_font_size(46); cr.move_to(-112, 16); cr.show_text("FILED")
        cr.restore()
    cr.restore()
