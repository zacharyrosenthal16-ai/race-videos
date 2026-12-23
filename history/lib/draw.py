import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo

INK = (0.12, 0.09, 0.07)

def rgb(cr, c, a=1.0):
    cr.set_source_rgba(c[0] / 255, c[1] / 255, c[2] / 255, a)

def outline_fill(cr, fill, lw=5, a=1.0):
    rgb(cr, fill, a); cr.fill_preserve()
    cr.set_source_rgba(*INK, a); cr.set_line_width(lw); cr.stroke()

def ellipse(cr, x, y, rx, ry):
    cr.save(); cr.translate(x, y); cr.scale(rx, ry); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()

def rrect(cr, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()

# ---------------- scenery
def sky(cr, W, H, horizon, top=(120, 190, 235), bot=(250, 215, 160)):
    g = cairo.LinearGradient(0, 0, 0, horizon)
    g.add_color_stop_rgb(0, top[0] / 255, top[1] / 255, top[2] / 255)
    g.add_color_stop_rgb(1, bot[0] / 255, bot[1] / 255, bot[2] / 255)
    cr.set_source(g); cr.rectangle(-300, -600, W + 600, horizon + 602); cr.fill()

def sun(cr, x, y, r=90):
    for k, a in ((2.0, 0.12), (1.5, 0.2)):
        cr.set_source_rgba(1, 0.92, 0.6, a); cr.arc(x, y, r * k, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(1, 0.93, 0.62); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()

def cloud(cr, x, y, s):
    cr.set_source_rgba(1, 1, 1, 0.92)
    for dx, dy, r in ((0, 0, 50), (55, -20, 60), (115, 0, 48), (55, 15, 55)):
        cr.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); cr.fill()

def hills(cr, W, horizon, off=0.0):
    rgb(cr, (205, 135, 85))
    cr.move_to(-200, horizon)
    for x in range(-200, W + 241, 40):
        xx = x + off
        cr.line_to(x, horizon - 60 - 40 * math.sin(xx * 0.006) - 25 * math.sin(xx * 0.017 + 1))
    cr.line_to(W + 240, horizon); cr.close_path(); cr.fill()

def ground(cr, W, H, horizon, col=(214, 150, 88)):
    g = cairo.LinearGradient(0, horizon, 0, H)
    g.add_color_stop_rgb(0, col[0] / 255, col[1] / 255, col[2] / 255)
    g.add_color_stop_rgb(1, col[0] / 255 * 0.78, col[1] / 255 * 0.7, col[2] / 255 * 0.62)
    cr.set_source(g); cr.rectangle(-300, horizon, W + 600, H - horizon + 700); cr.fill()

def bush(cr, x, y, s):
    rgb(cr, (120, 135, 70))
    for dx, dy, r in ((0, 0, 28), (25, -10, 30), (50, 0, 26)):
        cr.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
        cr.fill()

def wheat_row(cr, x0, x1, y, h, t, density=18, eaten=None, seed=1, scale=1.0):
    rnd = random.Random(seed)
    xs = []
    x = x0
    while x < x1:
        xs.append((x, rnd.uniform(0.8, 1.15), rnd.uniform(0, 6.28))); x += density * rnd.uniform(0.7, 1.3)
    for x, hk, ph in xs:
        hh = h * hk
        if eaten:
            hh *= eaten(x)
        if hh < 6: continue
        sway = math.sin(t * 2.2 + ph + x * 0.01) * 9 * scale
        cr.set_source_rgb(0.72, 0.58, 0.25); cr.set_line_width(4 * scale)
        cr.move_to(x, y); cr.curve_to(x, y - hh * 0.5, x + sway * 0.5, y - hh * 0.8, x + sway, y - hh); cr.stroke()
        cr.save(); cr.translate(x + sway, y - hh); cr.rotate(sway * 0.02)
        rgb(cr, (238, 196, 92)); ellipse(cr, 0, -16 * scale, 8 * scale, 20 * scale); cr.fill()
        cr.set_source_rgba(*INK, 0.6); cr.set_line_width(2); ellipse(cr, 0, -16 * scale, 8 * scale, 20 * scale); cr.stroke()
        cr.restore()

def dust(cr, x, y, age, s=1.0, seed=0):
    if age < 0 or age > 0.9: return
    rnd = random.Random(seed)
    for i in range(5):
        a = 1 - age / 0.9
        dx = rnd.uniform(-40, 10) * (1 + age * 2); dy = -rnd.uniform(5, 40) * (1 + age)
        r = (18 + rnd.uniform(0, 14)) * (1 + age * 1.5) * s
        cr.set_source_rgba(0.88, 0.75, 0.58, 0.65 * a); cr.arc(x + dx * s, y + dy * s, r, 0, 2 * math.pi); cr.fill()

# ---------------- emu
EMU_BODY = (72, 56, 44)
EMU_DARK = (48, 36, 28)
EMU_NECK = (118, 132, 158)

def emu(cr, x, yg, s, phase=0.0, speed=0.0, face=1, peck=0.0, hat=False, look=0.0, blink=False, squash=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s * (1 - squash));
    bob = -abs(math.sin(phase)) * 18 * speed
    hip = (-5, -205 + bob)
    # legs
    for k, ph in ((1, phase + math.pi), (0, phase)):
        sw = math.sin(ph) * (0.15 + 0.75 * speed)
        lift = max(0, math.cos(ph)) * 40 * speed
        knee = (hip[0] + 40 * math.sin(sw + 0.4), hip[1] + 95)
        foot = (knee[0] - 30 * math.sin(-sw) - 10, -lift)
        col = (150, 130, 110) if k == 1 else (175, 152, 128)
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.set_source_rgb(*INK); cr.set_line_width(19)
        cr.move_to(*hip); cr.line_to(*knee); cr.line_to(*foot); cr.stroke()
        rgb(cr, col); cr.set_line_width(11)
        cr.move_to(*hip); cr.line_to(*knee); cr.line_to(*foot); cr.stroke()
        for ta in (-0.5, 0, 0.5):
            cr.set_source_rgb(*INK); cr.set_line_width(7)
            cr.move_to(*foot); cr.line_to(foot[0] + 30 * math.cos(ta), foot[1] + 4 + 6 * math.sin(ta)); cr.stroke()
    # body
    by = -250 + bob
    ellipse(cr, -15, by, 112, 78); outline_fill(cr, EMU_BODY, 6)
    rnd = random.Random(3)
    cr.set_line_width(5); rgb(cr, EMU_DARK)
    for i in range(22):
        a = rnd.uniform(0.2, 3.0); rr = rnd.uniform(0.25, 0.85)
        px = -15 + math.cos(a + 1.2) * 100 * rr; py = by + math.sin(a + 1.2) * 60 * rr
        cr.move_to(px, py); cr.curve_to(px - 10, py + 10, px - 22, py + 18, px - 30, py + 30 + rnd.uniform(0, 12)); cr.stroke()
    # tail shag
    cr.move_to(-120, by - 10); cr.curve_to(-150, by + 10, -145, by + 40, -125, by + 55); cr.set_line_width(6); rgb(cr, EMU_DARK); cr.stroke()
    # neck + head
    hx = 105 + 60 * peck; hy = -440 + bob + 270 * peck + look * 10
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(60, by - 40); cr.curve_to(110, by - 80, 85 + 40 * peck, hy + 90 - 40 * peck, hx - 5, hy + 15)
    cr.set_source_rgb(*INK); cr.set_line_width(36); cr.stroke_preserve(); rgb(cr, EMU_NECK); cr.set_line_width(26); cr.stroke()
    cr.save(); cr.translate(hx, hy); cr.rotate(0.35 * peck)
    # beak
    cr.move_to(18, -8); cr.line_to(62, 2); cr.line_to(18, 12); cr.close_path(); outline_fill(cr, (70, 58, 50), 4)
    ellipse(cr, 0, 0, 32, 27); outline_fill(cr, EMU_NECK, 5)
    # eye
    if blink:
        cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(-2, -6); cr.line_to(18, -6); cr.stroke()
    else:
        cr.arc(7, -6, 12, 0, 2 * math.pi); outline_fill(cr, (255, 255, 255), 3)
        cr.set_source_rgb(*INK); cr.arc(10 + look * 3, -5, 6, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(1, 1, 1); cr.arc(12, -8, 2, 0, 2 * math.pi); cr.fill()
    # head shag
    rgb(cr, EMU_DARK); cr.set_line_width(4)
    for i in range(4):
        cr.move_to(-18 + i * 7, -24); cr.line_to(-24 + i * 7, -36); cr.stroke()
    if hat:
        cr.save(); cr.translate(-4, -26); cr.rotate(-0.15)
        slouch_hat(cr, 0, 0, 0.62)
        cr.restore()
    cr.restore()
    cr.restore()

# ---------------- soldier
KHAKI = (176, 158, 104)
KHAKI_D = (142, 124, 78)
SKIN = (240, 196, 158)

def slouch_hat(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    # crown
    cr.move_to(-42, 0); cr.curve_to(-40, -50, 40, -50, 42, 0); cr.close_path(); outline_fill(cr, (128, 104, 66), 5)
    rgb(cr, (70, 55, 35)); cr.rectangle(-42, -14, 84, 12); cr.fill()
    # brim with one side pinned up
    cr.move_to(-90, 4); cr.curve_to(-60, 16, 60, 16, 80, 4); cr.line_to(70, -4); cr.curve_to(40, 2, -20, 4, -40, -2)
    cr.curve_to(-60, -60, -80, -70, -92, -40); cr.close_path(); outline_fill(cr, (138, 112, 72), 5)
    cr.restore()

def soldier(cr, x, yg, s, face=1, salute=0.0, major=False, march=0.0, phase=0.0, gun_hold=False, worried=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    sw = math.sin(phase) * 0.35 * march
    for k, a in ((0, sw), (1, -sw)):
        cr.save(); cr.translate(-16 + 32 * k, -165); cr.rotate(a)
        rrect(cr, -17, 0, 34, 130, 14); outline_fill(cr, KHAKI_D if k == 0 else KHAKI, 5)
        rrect(cr, -18, 95, 36, 45, 8); outline_fill(cr, (120, 100, 70), 4)  # puttees
        rrect(cr, -20, 132, 52, 30, 12); outline_fill(cr, (70, 48, 32), 5)  # boot
        cr.restore()
    # torso
    rrect(cr, -55, -330, 110, 180, 30); outline_fill(cr, KHAKI, 6)
    rgb(cr, (95, 72, 42)); cr.rectangle(-55, -200, 110, 18); cr.fill()
    rgb(cr, (210, 180, 90)); cr.rectangle(-8, -199, 16, 16); cr.fill()
    for py in (-300, -255): cr.set_source_rgb(*INK); cr.arc(0, py, 4, 0, 2 * math.pi); cr.fill()
    # arms
    def arm(sx, sy, ex, ey, hx, hy):
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.move_to(sx, sy); cr.line_to(ex, ey); cr.line_to(hx, hy)
        cr.set_source_rgb(*INK); cr.set_line_width(40); cr.stroke_preserve(); rgb(cr, KHAKI); cr.set_line_width(30); cr.stroke()
        cr.arc(hx, hy, 15, 0, 2 * math.pi); outline_fill(cr, SKIN, 4)
    arm(-50, -300, -70 - 10 * march * math.sin(phase), -220, -62, -150)
    if salute > 0:
        e = (70, -340 + 30 * (1 - salute)); h = (30 + 10 * (1 - salute), -420 + 120 * (1 - salute))
        arm(50, -300, e[0], e[1], h[0], h[1])
    elif gun_hold:
        arm(50, -300, 85, -230, 120, -240)
    else:
        arm(50, -300, 70 + 10 * march * math.sin(phase), -220, 62, -150)
    # head
    cr.arc(0, -380, 48, 0, 2 * math.pi); outline_fill(cr, SKIN, 6)
    cr.set_source_rgb(*INK)
    ey = -385 - 4 * worried
    for ex in (-15, 17):
        ellipse(cr, ex + 6, ey, 5, 7 + 2 * worried); cr.fill()
    if worried > 0:
        cr.set_line_width(4)
        cr.move_to(-25, -405); cr.line_to(-5, -400 - 6 * worried); cr.stroke(); cr.move_to(30, -405); cr.line_to(10, -400 - 6 * worried); cr.stroke()
    if major:
        rgb(cr, (80, 52, 32)); cr.move_to(-22, -357); cr.curve_to(-5, -370, 5, -370, 30, -357); cr.curve_to(10, -360, -5, -360, -22, -357); cr.fill()
        cr.set_line_width(14); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(-18, -358); cr.curve_to(0, -368, 10, -368, 30, -358); cr.stroke()
    else:
        cr.set_line_width(4); cr.set_source_rgb(*INK); cr.move_to(-5, -352); cr.curve_to(3, -346 + 6 * worried, 12, -346 + 6 * worried, 20, -352); cr.stroke()
    slouch_hat(cr, 2, -418, 1.0)
    if major:
        rgb(cr, (200, 40, 40)); cr.rectangle(-40, -320, 26, 8); cr.fill()
    cr.restore()

# ---------------- lewis gun on tripod
def lewis(cr, x, yg, s, ang=-0.05, flash=0.0, face=1):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for a in (-0.5, 0.15, 0.6):
        cr.move_to(0, -110); cr.line_to(80 * math.sin(a), 0); cr.set_source_rgb(*INK); cr.set_line_width(14); cr.stroke_preserve()
        rgb(cr, (90, 90, 95)); cr.set_line_width(7); cr.stroke()
    cr.translate(0, -120); cr.rotate(ang)
    # stock
    cr.move_to(-150, -10); cr.line_to(-60, -18); cr.line_to(-60, 18); cr.line_to(-150, 30); cr.close_path(); outline_fill(cr, (120, 80, 45), 5)
    # cooling shroud + barrel
    rrect(cr, -70, -22, 190, 44, 14); outline_fill(cr, (70, 72, 78), 5)
    for i in range(6): cr.set_source_rgba(0, 0, 0, 0.3); cr.rectangle(-55 + i * 28, -20, 6, 40); cr.fill()
    rrect(cr, 118, -8, 60, 16, 6); outline_fill(cr, (55, 55, 60), 4)
    # pan magazine
    ellipse(cr, -30, -34, 58, 14); outline_fill(cr, (60, 62, 66), 5)
    if flash > 0:
        cr.save(); cr.translate(182, 0)
        for r, c in ((55, (1, 0.6, 0.1)), (30, (1, 0.95, 0.5))):
            cr.set_source_rgba(*c, flash)
            cr.move_to(r * 1.4, 0)
            for i in range(1, 9):
                a = i * math.pi / 4; rr = r * (1.4 if i % 2 == 0 else 0.6)
                cr.line_to(rr * math.cos(a), rr * math.sin(a))
            cr.close_path(); cr.fill()
        cr.restore()
    cr.restore()

# ---------------- 1930s truck
def truck(cr, x, yg, s, wheel=0.0, bounce=0.0, face=1, gunner=True, flash=0.0, smoke=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    def wheelf(wx):
        cr.save(); cr.translate(wx, -62)
        cr.arc(0, 0, 62, 0, 2 * math.pi); outline_fill(cr, (40, 38, 38), 6)
        cr.arc(0, 0, 36, 0, 2 * math.pi); outline_fill(cr, (170, 60, 50), 4)
        cr.rotate(wheel)
        cr.set_source_rgb(*INK); cr.set_line_width(5)
        for i in range(6):
            a = i * math.pi / 3; cr.move_to(0, 0); cr.line_to(34 * math.cos(a), 34 * math.sin(a)); cr.stroke()
        cr.arc(0, 0, 9, 0, 2 * math.pi); cr.fill()
        cr.restore()
    cr.translate(0, -bounce)
    # bed
    rrect(cr, -330, -170, 300, 60, 8); outline_fill(cr, (140, 95, 55), 5)
    for i in range(4): cr.set_source_rgba(0, 0, 0, 0.25); cr.rectangle(-320 + i * 75, -168, 4, 56); cr.fill()
    # cab
    cr.move_to(-40, -110); cr.line_to(-40, -300); cr.curve_to(-40, -320, -20, -330, 0, -330); cr.line_to(90, -330)
    cr.curve_to(110, -330, 120, -310, 120, -290); cr.line_to(130, -180); cr.line_to(130, -110); cr.close_path(); outline_fill(cr, (72, 100, 66), 6)
    rrect(cr, -10, -300, 110, 90, 14); outline_fill(cr, (190, 225, 240), 4)
    # hood
    cr.move_to(125, -200); cr.line_to(290, -195); cr.curve_to(305, -195, 310, -180, 310, -165); cr.line_to(310, -110); cr.line_to(125, -110); cr.close_path(); outline_fill(cr, (80, 110, 72), 6)
    for i in range(5): cr.set_source_rgba(0, 0, 0, 0.3); cr.rectangle(150 + i * 22, -185, 8, 50); cr.fill()
    rrect(cr, 300, -190, 22, 80, 6); outline_fill(cr, (120, 120, 120), 4)
    cr.arc(305, -205, 16, 0, 2 * math.pi); outline_fill(cr, (255, 240, 170), 4)
    # fenders
    for wx in (-200, 220):
        cr.arc_negative(wx, -62, 82, 0, math.pi); cr.close_path(); outline_fill(cr, (50, 70, 48), 6)
    wheelf(-200); wheelf(220)
    if gunner:
        cr.save(); cr.translate(-200, -170); cr.rotate(math.sin(bounce * 0.2) * 0.08)
        lewis(cr, 0, 0, 0.9, ang=-0.15 + 0.12 * math.sin(bounce), flash=flash)
        cr.restore()
        soldier(cr, -290, -170, 0.55, 1, gun_hold=True, worried=1.0)
    if smoke > 0:
        for i in range(4):
            a = (smoke * 1.5 + i * 0.25) % 1.0
            cr.set_source_rgba(0.35, 0.33, 0.32, 0.55 * (1 - a)); cr.arc(-360 - a * 160, -120 - a * 120, 20 + a * 50, 0, 2 * math.pi); cr.fill()
    cr.restore()

def tracer(cr, x0, y0, x1, y1, a=1.0):
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(1, 0.85, 0.3, a); cr.set_line_width(6); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()

def crate(cr, x, yg, s):
    cr.save(); cr.translate(x, yg); cr.scale(s, s)
    rrect(cr, -120, -150, 240, 150, 10); outline_fill(cr, (150, 105, 60), 6)
    cr.set_source_rgba(0, 0, 0, 0.25)
    for i in range(3): cr.rectangle(-118, -110 + i * 45, 236, 5); cr.fill()
    cr.restore()

def puff(cr, x, y, r, a):
    cr.set_source_rgba(1, 1, 1, a); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
