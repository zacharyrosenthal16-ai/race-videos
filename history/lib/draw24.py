"""Cardiff Giant drawings: farm, well pit, stone giant, tools, gypsum block, cash bag, tent sign, courtroom."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
from draw import rgb, outline_fill, ellipse, rrect, INK, SKIN, sky, hills, ground, cloud

STONE = (178, 168, 150)
PLASTER = (236, 232, 222)


def farm(cr, W, H, hor, t=0.0, dusk=0.0):
    sky(cr, W, H, hor, top=(110 - 40 * dusk, 170 - 60 * dusk, 220 - 50 * dusk), bot=(245, 215, 170))
    cloud(cr, 200 + 10 * math.sin(t * 0.5), hor - 650, 1.0); cloud(cr, 820, hor - 820, 0.8)
    hills(cr, W, hor)
    ground(cr, W, H, hor, col=(120, 150, 75))
    # fence
    cr.set_source_rgb(*INK); cr.set_line_width(5)
    for k in range(9):
        px = -40 + k * 150
        rrect(cr, px, hor - 110, 18, 120, 3); outline_fill(cr, (150, 110, 70), 4)
    for yy in (hor - 90, hor - 45):
        cr.rectangle(-60, yy, W + 120, 12); outline_fill(cr, (160, 120, 80), 4)
    # barn
    cr.move_to(760, hor - 40); cr.line_to(760, hor - 260); cr.line_to(870, hor - 360); cr.line_to(980, hor - 260); cr.line_to(980, hor - 40); cr.close_path()
    outline_fill(cr, (170, 50, 45), 5)
    cr.rectangle(835, hor - 160, 70, 120); outline_fill(cr, (120, 35, 30), 4)


def pit(cr, x, y, w, h, depth_col=(70, 45, 30)):
    """Open dirt hole seen from above at an angle, with dirt piles."""
    for k, dx in enumerate((-w * 0.62, w * 0.62)):
        cr.move_to(x + dx - 140, y + 10); cr.curve_to(x + dx - 60, y - 120, x + dx + 60, y - 120, x + dx + 140, y + 10); cr.close_path()
        outline_fill(cr, (140, 95, 60), 5)
    ellipse(cr, x, y, w / 2, h / 2); outline_fill(cr, (110, 75, 45), 6)
    ellipse(cr, x, y + h * 0.06, w / 2 - 22, h / 2 - 18); rgb(cr, depth_col); cr.fill()


def giant(cr, x, y, s, rot=0.0, col=STONE, crack=1.0, t=0.0, label=None, eye=0.0):
    """Stone giant lying on its back, head to the left, hand on its belly. ~1000*s long."""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    dark = tuple(max(0, c - 40) for c in col)
    # legs (slightly drawn up)
    for k, (dy, bend) in enumerate(((-40, -30), (40, 10))):
        cr.move_to(80, dy - 50); cr.curve_to(250, dy - 70 + bend, 380, dy - 60 + bend, 470, dy - 40)
        cr.line_to(470, dy + 40); cr.curve_to(380, dy + 50 + bend, 250, dy + 50 + bend, 80, dy + 50); cr.close_path()
        outline_fill(cr, col if k else dark, 7)
        # feet
        ellipse(cr, 490, dy, 40, 55); outline_fill(cr, col, 6)
    # torso
    cr.move_to(-260, -110); cr.curve_to(-100, -150, 60, -140, 120, -90)
    cr.line_to(120, 90); cr.curve_to(60, 140, -100, 150, -260, 110); cr.close_path()
    outline_fill(cr, col, 7)
    # chest lines
    cr.set_source_rgba(*INK, 0.5); cr.set_line_width(4)
    cr.move_to(-200, -60); cr.curve_to(-150, -20, -150, 20, -200, 60); cr.stroke()
    cr.move_to(-30, -80); cr.line_to(-30, 80); cr.stroke()
    # far arm along the side
    rrect(cr, -250, -150, 260, 50, 25); outline_fill(cr, dark, 6)
    # near arm: hand on belly
    cr.move_to(-250, 120); cr.curve_to(-160, 170, -60, 150, 10, 60)
    cr.line_to(50, 85); cr.curve_to(-40, 200, -170, 215, -260, 165); cr.close_path(); outline_fill(cr, col, 6)
    ellipse(cr, 30, 55, 45, 32); outline_fill(cr, col, 5)
    # head
    cr.arc(-360, 0, 115, 0, 2 * math.pi); outline_fill(cr, col, 7)
    ellipse(cr, -470, 0, 22, 40); outline_fill(cr, col, 5)  # nose (profile from above)
    cr.set_source_rgb(*INK); cr.set_line_width(6)
    if eye > 0.5:
        for ey in (-40, 40):
            cr.arc(-400, ey, 16, 0, 2 * math.pi); rgb(cr, (255, 255, 255)); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.stroke()
            cr.arc(-406, ey, 7, 0, 2 * math.pi); cr.fill()
    else:
        for ey in (-40, 40):
            cr.move_to(-400, ey - 18); cr.curve_to(-410, ey - 6, -410, ey + 6, -400, ey + 18); cr.stroke()
    cr.move_to(-430, -25); cr.curve_to(-445, -8, -445, 8, -430, 25); cr.stroke()  # mouth
    # cracks + speckles
    if crack > 0:
        cr.set_source_rgba(*INK, 0.55 * crack); cr.set_line_width(3)
        rnd = random.Random(3)
        for k in range(10):
            px, py = rnd.uniform(-420, 440), rnd.uniform(-90, 90)
            cr.move_to(px, py)
            for j in range(3): px += rnd.uniform(-30, 30); py += rnd.uniform(-25, 25); cr.line_to(px, py)
            cr.stroke()
        for k in range(60):
            px, py = rnd.uniform(-440, 470), rnd.uniform(-110, 110)
            cr.arc(px, py, rnd.uniform(2, 5), 0, 2 * math.pi); cr.fill()
    if label:
        cr.save(); cr.rotate(-rot)
        cr.restore()
    cr.restore()


def shovel(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -8, -260, 16, 260, 6); outline_fill(cr, (150, 105, 60), 4)
    rrect(cr, -30, -290, 60, 34, 10); outline_fill(cr, (150, 105, 60), 4)
    cr.move_to(-50, 0); cr.line_to(50, 0); cr.line_to(42, 90); cr.curve_to(20, 130, -20, 130, -42, 90); cr.close_path()
    outline_fill(cr, (150, 155, 165), 5)
    cr.restore()


def ticket_sign(cr, x, y, s, txt="SEE THE GIANT", price="50\u00a2", rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -12, 0, 24, 260, 6); outline_fill(cr, (130, 90, 55), 4)
    rrect(cr, -200, -170, 400, 190, 14); outline_fill(cr, (250, 235, 190), 6)
    cr.set_source_rgb(0.65, 0.12, 0.12); cr.select_font_face("Serif", 0, 1)
    cr.set_font_size(48); e = cr.text_extents(txt); cr.move_to(-e[2] / 2 - e[0], -100); cr.show_text(txt)
    cr.set_source_rgb(*INK); cr.set_font_size(80); e = cr.text_extents(price); cr.move_to(-e[2] / 2 - e[0], -10); cr.show_text(price)
    cr.restore()


def gypsum_block(cr, x, y, s, carved=0.0):
    """Big white block; carved>0 reveals the giant's head outline."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-260, 0); cr.line_to(260, 0); cr.line_to(300, -60); cr.line_to(300, -300); cr.line_to(-220, -300); cr.line_to(-260, -240); cr.close_path()
    outline_fill(cr, (238, 236, 228), 6)
    cr.move_to(-260, -240); cr.line_to(260, -240); cr.line_to(300, -300); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    cr.move_to(260, -240); cr.line_to(260, 0); cr.stroke()
    if carved > 0:
        cr.set_source_rgba(*INK, min(1, carved)); cr.set_line_width(5)
        cr.arc(-120, -120, 70 * min(1, carved), 0, 2 * math.pi); cr.stroke()
        cr.move_to(-50, -120); cr.line_to(-50 + 260 * min(1, carved), -120); cr.stroke()
    rgb(cr, (240, 240, 235)); 
    rnd = random.Random(1)
    for k in range(int(14 * carved)):
        cr.arc(rnd.uniform(-300, 320), rnd.uniform(0, 60), rnd.uniform(5, 14), 0, 2 * math.pi); outline_fill(cr, (240, 238, 230), 2)
    cr.restore()


def hammer_chisel(cr, x, y, s, hit=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.save(); cr.rotate(0.5)
    rrect(cr, -10, -10, 20, 150, 4); outline_fill(cr, (170, 170, 180), 4)
    cr.move_to(-10, 140); cr.line_to(10, 140); cr.line_to(0, 175); cr.close_path(); outline_fill(cr, (190, 190, 200), 3)
    cr.restore()
    cr.save(); cr.translate(-40, -60 - 50 * hit); cr.rotate(-0.6 - 0.5 * hit)
    rrect(cr, -8, -10, 16, 180, 5); outline_fill(cr, (150, 105, 60), 4)
    rrect(cr, -45, -40, 90, 45, 8); outline_fill(cr, (90, 90, 100), 4)
    cr.restore()
    cr.restore()


def cash_bag(cr, x, y, s, txt="$50,000", rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.move_to(-40, -150); cr.curve_to(-160, -60, -170, 110, 0, 120); cr.curve_to(170, 110, 160, -60, 40, -150); cr.close_path()
    outline_fill(cr, (200, 175, 110), 6)
    cr.move_to(-50, -150); cr.line_to(50, -150); cr.line_to(70, -190); cr.line_to(-70, -190); cr.close_path(); outline_fill(cr, (200, 175, 110), 5)
    cr.set_source_rgb(0.15, 0.4, 0.15); cr.select_font_face("Serif", 0, 1); cr.set_font_size(54)
    e = cr.text_extents(txt); cr.move_to(-e[2] / 2 - e[0], 30); cr.show_text(txt)
    cr.restore()


def courtroom(cr, W, H, floor=1550):
    rgb(cr, (125, 90, 60)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.12); cr.set_line_width(5)
    for xx in range(-400, W + 400, 120): cr.move_to(xx, -600); cr.line_to(xx, floor); cr.stroke()
    # seal
    cr.arc(W / 2, 640, 120, 0, 2 * math.pi); outline_fill(cr, (220, 180, 80), 6)
    cr.arc(W / 2, 640, 85, 0, 2 * math.pi); outline_fill(cr, (190, 150, 60), 4)
    rgb(cr, (85, 58, 40)); cr.rectangle(-400, floor, W + 800, 2000); cr.fill()


def bench(cr, x, base, s):
    """Judge's high desk."""
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.rectangle(-260, -330, 520, 330); outline_fill(cr, (110, 70, 45), 7)
    cr.rectangle(-290, -360, 580, 40); outline_fill(cr, (90, 58, 38), 6)
    for k in range(3):
        rrect(cr, -220 + k * 160, -280, 120, 220, 8); outline_fill(cr, (125, 82, 52), 4)
    cr.restore()


def witness_box(cr, x, base, s):
    cr.save(); cr.translate(x, base); cr.scale(s, s)
    cr.rectangle(-170, -230, 340, 230); outline_fill(cr, (120, 78, 50), 7)
    cr.rectangle(-190, -255, 380, 34); outline_fill(cr, (95, 60, 40), 6)
    cr.restore()


def hand_up(cr, x, y, s, col=STONE):
    """Raised stone hand (swearing in)."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -30, 0, 60, 160, 24); outline_fill(cr, col, 6)
    rrect(cr, -45, -90, 90, 110, 30); outline_fill(cr, col, 6)
    for k in range(4):
        rrect(cr, -42 + k * 22, -150, 20, 80, 10); outline_fill(cr, col, 4)
    cr.save(); cr.translate(-50, -40); cr.rotate(-0.7); rrect(cr, -10, -55, 22, 60, 10); outline_fill(cr, col, 4); cr.restore()
    cr.restore()


def end_card_hint(cr, W, H):
    pass
