"""Simple flag drawings (cairo) for flag balls. Each draws into a 300x200 box at origin."""
import math
import cairocffi as cairo

def _rgb(cr, c): cr.set_source_rgb(c[0] / 255, c[1] / 255, c[2] / 255)
def _rect(cr, c, x, y, w, h): _rgb(cr, c); cr.rectangle(x, y, w, h); cr.fill()
def _hstripes(cr, cols):
    h = 200 / len(cols)
    for i, c in enumerate(cols): _rect(cr, c, 0, i * h, 300, h + 1)
def _vstripes(cr, cols):
    w = 300 / len(cols)
    for i, c in enumerate(cols): _rect(cr, c, i * w, 0, w + 1, 200)
def _nordic(cr, bg, cross, inner=None):
    _rect(cr, bg, 0, 0, 300, 200)
    _rect(cr, cross, 80, 0, 50, 200); _rect(cr, cross, 0, 75, 300, 50)
    if inner: _rect(cr, inner, 92, 0, 26, 200); _rect(cr, inner, 0, 87, 300, 26)
def _star(cr, x, y, r, c, n=5):
    _rgb(cr, c); cr.move_to(x, y - r)
    for i in range(1, 2 * n):
        a = -math.pi / 2 + i * math.pi / n; rr = r if i % 2 == 0 else r * 0.42
        cr.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    cr.close_path(); cr.fill()
def _disc(cr, x, y, r, c): _rgb(cr, c); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()

RED = (210, 30, 45); WHITE = (250, 250, 250); BLUE = (20, 50, 150); GREEN = (0, 140, 70); YELLOW = (250, 205, 0); BLACK = (20, 20, 20); ORANGE = (245, 130, 30)

def usa(cr):
    for i in range(13): _rect(cr, RED if i % 2 == 0 else WHITE, 0, i * 200 / 13, 300, 200 / 13 + 1)
    _rect(cr, (40, 50, 120), 0, 0, 130, 108)
    for r in range(4):
        for c in range(5): _disc(cr, 14 + c * 25, 14 + r * 26, 4, WHITE)
def japan(cr): _rect(cr, WHITE, 0, 0, 300, 200); _disc(cr, 150, 100, 60, (190, 0, 40))
def brazil(cr):
    _rect(cr, (0, 150, 60), 0, 0, 300, 200)
    _rgb(cr, YELLOW); cr.move_to(150, 20); cr.line_to(280, 100); cr.line_to(150, 180); cr.line_to(20, 100); cr.close_path(); cr.fill()
    _disc(cr, 150, 100, 50, (20, 40, 120))
def mexico(cr): _vstripes(cr, [(0, 104, 71), WHITE, (206, 17, 38)]); _disc(cr, 150, 100, 26, (140, 90, 40))
def canada(cr):
    _vstripes(cr, [RED, WHITE, WHITE, RED]); _star(cr, 150, 100, 55, RED, n=7)
def china(cr):
    _rect(cr, (220, 30, 30), 0, 0, 300, 200); _star(cr, 60, 60, 36, YELLOW)
    for x, y in ((115, 25), (135, 50), (135, 80), (115, 105)): _star(cr, x, y, 11, YELLOW)
def india(cr):
    _hstripes(cr, [(255, 153, 51), WHITE, (19, 136, 8)])
    cr.set_source_rgb(0, 0, 0.5); cr.set_line_width(4); cr.arc(150, 100, 24, 0, 2 * math.pi); cr.stroke()
def turkey(cr):
    _rect(cr, (227, 10, 23), 0, 0, 300, 200); _disc(cr, 120, 100, 50, WHITE); _disc(cr, 133, 100, 40, (227, 10, 23)); _star(cr, 185, 100, 22, WHITE)
def argentina(cr): _hstripes(cr, [(116, 172, 223), WHITE, (116, 172, 223)]); _disc(cr, 150, 100, 20, (246, 180, 14))
def portugal(cr): _rect(cr, (0, 102, 0), 0, 0, 120, 200); _rect(cr, (255, 0, 0), 120, 0, 180, 200); _disc(cr, 120, 100, 34, YELLOW); _disc(cr, 120, 100, 22, RED)
def greece(cr):
    for i in range(9): _rect(cr, (13, 94, 175) if i % 2 == 0 else WHITE, 0, i * 200 / 9, 300, 200 / 9 + 1)
    _rect(cr, (13, 94, 175), 0, 0, 112, 112); _rect(cr, WHITE, 45, 0, 22, 112); _rect(cr, WHITE, 0, 45, 112, 22)
def switzerland(cr): _rect(cr, (255, 0, 0), 0, 0, 300, 200); _rect(cr, WHITE, 130, 45, 40, 110); _rect(cr, WHITE, 95, 80, 110, 40)
def southkorea(cr):
    _rect(cr, WHITE, 0, 0, 300, 200); _disc(cr, 150, 100, 45, (205, 46, 58))
    _rgb(cr, (0, 71, 160)); cr.arc(150, 100, 45, 0, math.pi); cr.fill()
def nigeria(cr): _vstripes(cr, [(0, 135, 81), WHITE, (0, 135, 81)])
def colombia(cr): _rect(cr, YELLOW, 0, 0, 300, 100); _rect(cr, (0, 56, 147), 0, 100, 300, 50); _rect(cr, (206, 17, 38), 0, 150, 300, 50)
def uk(cr):
    _rect(cr, (1, 33, 105), 0, 0, 300, 200)
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(40); cr.move_to(0, 0); cr.line_to(300, 200); cr.move_to(300, 0); cr.line_to(0, 200); cr.stroke()
    cr.set_source_rgb(0.78, 0.06, 0.18); cr.set_line_width(14); cr.move_to(0, 0); cr.line_to(300, 200); cr.move_to(300, 0); cr.line_to(0, 200); cr.stroke()
    _rect(cr, WHITE, 120, 0, 60, 200); _rect(cr, WHITE, 0, 70, 300, 60)
    _rect(cr, (200, 16, 46), 132, 0, 36, 200); _rect(cr, (200, 16, 46), 0, 82, 300, 36)
def egypt(cr): _hstripes(cr, [(206, 17, 38), WHITE, BLACK]); _disc(cr, 150, 100, 16, (192, 147, 0))
def australia(cr):
    _rect(cr, (1, 33, 105), 0, 0, 300, 200)
    for x, y, r in ((225, 50, 14), (190, 95, 12), (260, 95, 12), (225, 155, 14), (75, 150, 22)): _star(cr, x, y, r, WHITE, n=7)
    _rect(cr, WHITE, 0, 40, 150, 20); _rect(cr, WHITE, 65, 0, 20, 100); _rect(cr, (200, 16, 46), 0, 45, 150, 10); _rect(cr, (200, 16, 46), 70, 0, 10, 100)
def vietnam(cr): _rect(cr, (218, 37, 29), 0, 0, 300, 200); _star(cr, 150, 100, 55, (255, 255, 0))
def philippines(cr):
    _rect(cr, (0, 56, 168), 0, 0, 300, 100); _rect(cr, (206, 17, 38), 0, 100, 300, 100)
    _rgb(cr, WHITE); cr.move_to(0, 0); cr.line_to(170, 100); cr.line_to(0, 200); cr.close_path(); cr.fill(); _disc(cr, 55, 100, 18, (252, 209, 22))
def pakistan(cr):
    _rect(cr, (1, 65, 28), 0, 0, 300, 200); _rect(cr, WHITE, 0, 0, 75, 200)
    _disc(cr, 190, 100, 50, WHITE); _disc(cr, 205, 88, 44, (1, 65, 28)); _star(cr, 215, 80, 16, WHITE)

FLAGS = {
    "USA": usa, "JAPAN": japan, "BRAZIL": brazil, "MEXICO": mexico, "CANADA": canada, "CHINA": china, "INDIA": india,
    "TURKEY": turkey, "ARGENTINA": argentina, "PORTUGAL": portugal, "GREECE": greece, "SWITZERLAND": switzerland,
    "SOUTH KOREA": southkorea, "NIGERIA": nigeria, "COLOMBIA": colombia, "UK": uk, "EGYPT": egypt, "AUSTRALIA": australia,
    "VIETNAM": vietnam, "PHILIPPINES": philippines, "PAKISTAN": pakistan,
    "FRANCE": lambda cr: _vstripes(cr, [(0, 35, 149), WHITE, (237, 41, 57)]),
    "ITALY": lambda cr: _vstripes(cr, [(0, 146, 70), WHITE, (206, 43, 55)]),
    "IRELAND": lambda cr: _vstripes(cr, [(22, 155, 98), WHITE, (255, 136, 62)]),
    "BELGIUM": lambda cr: _vstripes(cr, [BLACK, (253, 218, 36), (239, 51, 64)]),
    "GERMANY": lambda cr: _hstripes(cr, [BLACK, (221, 0, 0), (255, 206, 0)]),
    "NETHERLANDS": lambda cr: _hstripes(cr, [(174, 28, 40), WHITE, (33, 70, 139)]),
    "RUSSIA": lambda cr: _hstripes(cr, [WHITE, (0, 57, 166), (213, 43, 30)]),
    "POLAND": lambda cr: _hstripes(cr, [WHITE, (220, 20, 60)]),
    "UKRAINE": lambda cr: _hstripes(cr, [(0, 87, 183), (255, 215, 0)]),
    "SPAIN": lambda cr: (_hstripes(cr, [(198, 11, 30), (255, 196, 0), (255, 196, 0), (198, 11, 30)])),
    "SWEDEN": lambda cr: _nordic(cr, (0, 106, 167), (254, 204, 0)),
    "NORWAY": lambda cr: _nordic(cr, (186, 12, 47), WHITE, (0, 32, 91)),
    "DENMARK": lambda cr: _nordic(cr, (200, 16, 46), WHITE),
    "FINLAND": lambda cr: _nordic(cr, WHITE, (0, 47, 108)),
}

TEAMS = {  # NFL team colors only (no logos): name -> (primary, secondary, abbreviation)
    "CHIEFS": ((227, 24, 55), (255, 184, 28), "KC"), "CHARGERS": ((0, 128, 198), (255, 194, 14), "LAC"),
    "LIONS": ((0, 118, 182), (176, 183, 188), "DET"), "BEARS": ((11, 22, 42), (200, 56, 3), "CHI"),
    "EAGLES": ((0, 76, 84), (165, 172, 175), "PHI"), "49ERS": ((170, 0, 0), (173, 153, 93), "SF"),
    "COWBOYS": ((0, 34, 68), (134, 147, 151), "DAL"), "GIANTS": ((1, 35, 82), (163, 13, 45), "NYG"),
    "BILLS": ((0, 51, 141), (198, 12, 48), "BUF"), "DOLPHINS": ((0, 142, 151), (252, 76, 2), "MIA"),
    "RAVENS": ((26, 25, 95), (158, 124, 12), "BAL"), "BENGALS": ((251, 79, 20), (0, 0, 0), "CIN"),
    "PACKERS": ((24, 48, 40), (255, 184, 28), "GB"), "TEXANS": ((3, 32, 47), (167, 25, 48), "HOU"),
    "BRONCOS": ((251, 79, 20), (0, 34, 68), "DEN"), "PATRIOTS": ((0, 34, 68), (198, 12, 48), "NE"),
    "STEELERS": ((16, 24, 32), (255, 182, 18), "PIT"), "VIKINGS": ((79, 38, 131), (255, 198, 47), "MIN"),
    "RAMS": ((0, 53, 148), (255, 163, 0), "LAR"), "SEAHAWKS": ((0, 34, 68), (105, 190, 40), "SEA"),
}
def team_flag(name):
    p, s2, ab = TEAMS[name]
    def draw(cr):
        _rect(cr, p, 0, 0, 300, 200)
        _rgb(cr, s2); cr.move_to(0, 150); cr.line_to(300, 120); cr.line_to(300, 165); cr.line_to(0, 195); cr.close_path(); cr.fill()
        cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        fs = 92 if len(ab) <= 2 else 70; cr.set_font_size(fs)
        e = cr.text_extents(ab); x = 150 - e[2] / 2 - e[0]; y = 100 - e[3] / 2 - e[1] - 8
        cr.move_to(x, y); cr.text_path(ab); cr.set_source_rgb(0, 0, 0); cr.set_line_width(8); cr.stroke_preserve(); cr.set_source_rgb(1, 1, 1); cr.fill()
    return draw

def flag_surface(name, size=128):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size); cr = cairo.Context(s)
    cr.arc(size / 2, size / 2, size / 2, 0, 2 * math.pi); cr.clip()
    sc = size / 200.0
    cr.translate(size / 2 - 150 * sc, 0); cr.scale(sc, sc)
    base = name.split('#')[0]
    (team_flag(base) if base in TEAMS else FLAGS[base])(cr)
    s.flush(); return s
