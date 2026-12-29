"""Great Emu War drawings: outback wheat farm, dam pond, army tank, headline newspaper, parliament desk, farmer."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math, random
import cairocffi as cairo
from draw import rgb, outline_fill, ellipse, rrect, INK, sky, hills, ground, cloud, sun, wheat_row, bush


def outback(cr, W, H, hor, t=0.0, scroll=0.0, wheat=True, eaten=None):
    sky(cr, W, H, hor, top=(95, 170, 230), bot=(250, 220, 165))
    sun(cr, 860, hor - 700, 80)
    cloud(cr, 120 - scroll * 0.05 + 10 * math.sin(t * 0.5), hor - 560, 0.9)
    hills(cr, W, hor, off=scroll * 0.3)
    ground(cr, W, H, hor, col=(214, 160, 90))
    # fence posts
    for k in range(-1, 10):
        px = (k * 140 - scroll * 0.6) % (W + 280) - 140
        rrect(cr, px, hor - 70, 14, 80, 3); outline_fill(cr, (130, 95, 60), 3)
    cr.set_source_rgb(*INK); cr.set_line_width(3)
    for yy in (hor - 55, hor - 25): cr.move_to(-100, yy); cr.line_to(W + 100, yy); cr.stroke()
    if wheat:
        for r, (y, h, sc) in enumerate(((hor + 40, 70, 0.6), (hor + 140, 100, 0.8))):
            off = (scroll * (0.8 + r * 0.3)) % 40
            wheat_row(cr, -100 - off, W + 100, y, h, t, density=22, seed=3 + r, scale=sc, eaten=eaten)
    for bx, by, s in ((80, hor + 330, 1.2), (960, hor + 300, 1.0)):
        bush(cr, (bx - scroll) % (W + 300) - 150, by, s)


def dam(cr, x, y, w, h, t=0.0):
    ellipse(cr, x, y, w / 2 + 30, h / 2 + 16); outline_fill(cr, (160, 120, 75), 5)
    ellipse(cr, x, y, w / 2, h / 2); outline_fill(cr, (90, 150, 185), 5)
    cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(4)
    for k in range(4):
        yy = y - h * 0.25 + k * h * 0.15; ww = w * (0.25 + 0.08 * k)
        dx = 30 * math.sin(t * 1.5 + k)
        cr.move_to(x - ww / 2 + dx, yy); cr.line_to(x + ww / 2 + dx, yy); cr.stroke()


def army_tank(cr, x, yg, s, face=1, t=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    rrect(cr, -260, -110, 520, 110, 55); outline_fill(cr, (70, 75, 60), 6)
    for k in range(6):
        cr.arc(-200 + k * 80, -55, 30, 0, 2 * math.pi); outline_fill(cr, (110, 110, 100), 4)
    cr.move_to(-230, -110); cr.line_to(-200, -200); cr.line_to(210, -200); cr.line_to(250, -110); cr.close_path(); outline_fill(cr, (100, 115, 80), 6)
    rrect(cr, -110, -290, 210, 100, 30); outline_fill(cr, (110, 125, 88), 6)
    rrect(cr, 90, -262, 260, 34, 10); outline_fill(cr, (85, 95, 70), 5)
    cr.arc(-10, -300, 26, math.pi, 2 * math.pi); outline_fill(cr, (90, 100, 75), 4)
    cr.restore()


def ping(cr, x, y, k):
    """Bullet spark bouncing off something, k = 0..1 age."""
    if k < 0 or k > 1: return
    a = 1 - k
    cr.set_source_rgba(1, 0.85, 0.3, a); cr.set_line_width(6)
    for j in range(6):
        ang = j * math.pi / 3 + 0.3
        r0, r1 = 10 + 30 * k, 30 + 50 * k
        cr.move_to(x + r0 * math.cos(ang), y + r0 * math.sin(ang)); cr.line_to(x + r1 * math.cos(ang), y + r1 * math.sin(ang)); cr.stroke()


def headline_paper(cr, x, y, s, rot=0.0, head1="ARMY", head2="RETREATS"):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    cr.rectangle(-380, -470, 760, 940); outline_fill(cr, (245, 240, 225), 8)
    cr.set_source_rgb(*INK); cr.select_font_face("Serif", 0, 1); cr.set_font_size(66)
    e = cr.text_extents("THE DAILY NEWS"); cr.move_to(-e[2] / 2 - e[0], -390); cr.show_text("THE DAILY NEWS")
    cr.set_line_width(5); cr.move_to(-350, -360); cr.line_to(350, -360); cr.stroke()
    cr.select_font_face("sans-serif", 0, 1)
    for k, h in enumerate((head1, head2)):
        cr.set_font_size(120); e = cr.text_extents(h)
        sc = min(1.0, 680 / max(1, e[2]))
        cr.save(); cr.translate(0, -230 + k * 140); cr.scale(sc, sc); cr.move_to(-e[2] / 2 - e[0], 0); cr.show_text(h); cr.restore()
    cr.set_source_rgba(0, 0, 0, 0.25)
    for k in range(7): cr.rectangle(-340, 90 + k * 44, 320 if k % 3 else 280, 18); cr.fill(); cr.rectangle(20, 90 + k * 44, 320, 18); cr.fill()
    cr.restore()


def gov_office(cr, W, H, floor=1500):
    rgb(cr, (120, 90, 70)); cr.rectangle(-400, -600, W + 800, floor + 600); cr.fill()
    rgb(cr, (95, 70, 55))
    for k in range(-1, 8): cr.rectangle(k * 170, -600, 14, floor + 600); cr.fill()
    # window
    rrect(cr, 340, 560, 400, 520, 14); outline_fill(cr, (170, 210, 235), 8)
    cr.set_source_rgb(*INK); cr.set_line_width(8); cr.move_to(540, 560); cr.line_to(540, 1080); cr.stroke(); cr.move_to(340, 820); cr.line_to(740, 820); cr.stroke()
    # flag-like crest
    rgb(cr, (110, 75, 50)); cr.rectangle(-400, floor, W + 800, 1200); cr.fill()
    # desk
    rrect(cr, 150, floor - 240, 780, 60, 10); outline_fill(cr, (130, 80, 45), 6)
    cr.rectangle(190, floor - 180, 700, 180); outline_fill(cr, (110, 65, 38), 6)


def official(cr, x, yg, s, face=1, t=0.0):
    cr.save(); cr.translate(x, yg); cr.scale(s * face, s)
    rrect(cr, -70, -260, 140, 200, 40); outline_fill(cr, (40, 40, 50), 6)
    cr.move_to(-14, -260); cr.line_to(0, -190); cr.line_to(14, -260); cr.close_path(); outline_fill(cr, (180, 30, 40), 3)
    cr.arc(0, -320, 55, 0, 2 * math.pi); outline_fill(cr, (240, 196, 158), 6)
    rgb(cr, (200, 200, 200)); cr.arc(0, -350, 50, math.pi, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*INK)
    for ex in (-18, 18): ellipse(cr, ex, -322, 5, 7); cr.fill()
    cr.set_line_width(5); cr.move_to(-30, -345); cr.line_to(-8, -340); cr.stroke(); cr.move_to(30, -345); cr.line_to(8, -340); cr.stroke()
    cr.move_to(-16, -290); cr.line_to(16, -290); cr.stroke()
    cr.restore()


def calendar_tag(cr, x, y, s, year):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -110, -70, 220, 140, 14); outline_fill(cr, (250, 245, 230), 6)
    rgb(cr, (200, 50, 45)); cr.rectangle(-104, -64, 208, 34); cr.fill()
    cr.set_source_rgb(*INK); cr.select_font_face("sans-serif", 0, 1); cr.set_font_size(64)
    e = cr.text_extents(str(year)); cr.move_to(-e[2] / 2 - e[0], 52); cr.show_text(str(year))
    cr.restore()
