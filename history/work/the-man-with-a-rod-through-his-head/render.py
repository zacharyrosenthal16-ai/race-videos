import sys, os, math, json, random, subprocess, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
from PIL import Image, ImageDraw
from textkit import text_layer, put, ANTON, ARCHIVO
from draw import *
from draw2 import person
from draw3 import house
from draw10 import doctor
from draw11 import glow
from draw15 import interior
from draw18 import qmark
from draw19 import *

W, H, FPS = 1080, 1920, 30
HOR = 1150
VO = json.load(open("vo.json")); LINES = list(VO["text"]); DURS = list(VO["dur"])
AUD = [f"l{k}.wav" for k in range(len(LINES))]
SPLIT = {}
def scene_end(i): return ST[i + 1] if i + 1 < len(ST) else END
def char_t(i, k):
    txt = LINES[i]
    if i in SPLIT:
        c, a, p = SPLIT[i]
        if k < c: return ST[i] + a * k / c
        return ST[i] + a + p + (DURS[i] - a - p - 0.1) * (k - c) / max(1, len(txt) - c)
    return ST[i] + (DURS[i] - 0.1) * k / len(txt)
def word_t(i, word): return char_t(i, LINES[i].find(word))

GAP_AFTER = [0.3] + [0.5] * 5 + [0.6] + [0.5] * 7 + [0.0]
ST = []; t = 0.0
for d, g in zip(DURS, GAP_AFTER): ST.append(t); t += d + g
END = ST[-1] + DURS[-1] + 1.6
NF = int(END * FPS)
CAPS = LINES
CH = []
for i, txt in enumerate(CAPS):
    # split captions at a dramatic beat so the punchline word never shows early
    segs = [(0, txt)] if i not in SPLIT else [(0, txt[:SPLIT[i][0]]), (SPLIT[i][0], txt[SPLIT[i][0]:])]
    for off, seg in segs:
        words = seg.split(); pos = 0
        for j in range(0, len(words), 3):
            chunk = " ".join(words[j:j + 3]); k = seg.find(words[j], pos); pos = k + len(chunk)
            CH.append((char_t(i, off + k), i, chunk.upper()))
def caption_at(t):
    cur = None
    for (ct, i, c) in CH:
        if ct <= t and t < scene_end(i) - 0.02: cur = (ct, c)
    return cur

TL = {}
def tl(txt, size, col=(255, 255, 255), font=ANTON, stroke=8, maxw=960):
    k = (txt, size, col, font, stroke, maxw)
    if k not in TL: TL[k] = text_layer(txt, size, col, font, maxw=maxw, stroke=stroke)
    return TL[k]

def pop(u, dur=0.25):
    if u <= 0: return 0.001
    if u >= dur: return 1.0
    x = u / dur; return 1 + 0.35 * math.sin(x * math.pi) * (1 - x) * 2 - (1 - x) ** 3

def T(i, w): return word_t(i, w)
def appear(t, at, d=0.25): return pop(t - at, d) if t > at - 0.01 else 0.001
Y = (255, 215, 90); WH = (255, 255, 255); RD = (255, 100, 100)

def gage_head_rod(t, t0):
    # rod sweeps up through the head, then sits mid-exit
    k = min(1.0, max(0.0, (t - t0) / 0.45))
    return 0.5 + 0.22 * (1 - (1 - k) ** 3)

def fpill(cr, ov, t, tf):
    if t > tf:
        cr.save(); cr.translate(860, 760); s_ = appear(t, tf, 0.3); cr.scale(s_, s_); cr.rotate(0.12)
        rrect(cr, -150, -55, 300, 110, 28); outline_fill(cr, (235, 40, 80), 6); cr.restore()
        ov.append((tl("+ FOLLOW", 70, WH, stroke=6), 860, 760, appear(t, tf, 0.3), 1))

def s0(cr, t, u, ov):
    rock_cut(cr, W, H, 1500, t, smoke=0.6)
    blast(cr, 540, 1820, 0.7, min(1.0, 0.25 + t * 0.9), t)
    gage(cr, 540, 1880, 1.75, rod=gage_head_rod(t, 0.0), shock=1.0)
    ov.append((tl("AN IRON BAR SHOT", 100, WH, stroke=10), 540, 200, 1, 1))
    ov.append((tl("THROUGH HIS HEAD", 118, Y, stroke=12, maxw=1040), 540, 330, 1.0 + 0.04 * math.sin(t * 6), 1))
    if t > 0.9: ov.append((tl("...AND HE LIVED", 84, RD, stroke=9), 540, 460, appear(t, 0.9), 1))

def s1(cr, t, u, ov):
    rock_cut(cr, W, H, 1500, t)
    iron_rod(cr, 860, 1720, 0.9, 1.45)
    gage(cr, 470, 1880, 1.6, talk=1.0 if t > T(1, "talking") - 0.2 else 0.0, t=t, shock=0.0 if t > T(1, "talking") - 0.2 else 1.0)
    ov.append((tl("PHINEAS GAGE", 140, Y, stroke=12), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("GOT UP AND TALKED", 96, WH, stroke=10), 540, 350, appear(t, T(1, "got up") - 0.2), 1))

def s2(cr, t, u, ov):
    rock_cut(cr, W, H, 1500, t)
    powder_keg(cr, 820, 1760, 1.2)
    gage(cr, 400, 1850, 1.4, talk=0.6, t=t)
    person(cr, 120, 1950, 0.95, coat=(80, 90, 70), hat="cap")
    ov.append((tl("RAILROAD FOREMAN", 112, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("VERMONT, 1848", 100, Y, stroke=10), 540, 345, appear(t, T(2, "Vermont") - 0.3), 1))
    if t > T(2, "gunpowder") - 0.3: ov.append((tl("BLASTING ROCK", 80, RD, stroke=9), 540, 465, appear(t, T(2, "gunpowder") - 0.3), 1))

def s3(cr, t, u, ov):
    rock_cut(cr, W, H, 1500, t)
    powder_hole(cr, 740, 1640, 1.0)
    gage(cr, 380, 1850, 1.45, t=t)
    k = appear(t, T(3, "iron") - 0.2, 0.3)
    iron_rod(cr, 760, 1330, 1.55 * k, 0.0)
    if t > T(3, "three") - 0.3:
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(6)
        cr.move_to(880, 1005); cr.line_to(880, 1655); cr.stroke()
        for yy in (1005, 1655): cr.move_to(855, yy); cr.line_to(905, yy); cr.stroke()
        ov.append((tl("3 FT 7 IN", 74, WH, stroke=8), 900, 1240, appear(t, T(3, "three") - 0.3), 1))
    ov.append((tl("A TAMPING IRON", 112, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    if t > T(3, "thirteen") - 0.3: ov.append((tl("13 POUNDS", 120, Y, stroke=11), 540, 345, appear(t, T(3, "thirteen") - 0.3), 1))

def s4(cr, t, u, ov):
    rock_cut(cr, W, H, 1500, t)
    tb = T(4, "blast") - 0.15
    powder_hole(cr, 540, 1700, 1.4)
    if t < tb:
        iron_rod(cr, 540, 1500, 1.2, 0.0)
        for k in range(6):
            a = t * 20 + k; cr.set_source_rgba(1, 0.8, 0.2, 0.9); cr.arc(540 + 60 * math.cos(a), 1700 + 30 * math.sin(a), 8, 0, 2 * math.pi); cr.fill()
    else:
        kk = t - tb
        blast(cr, 540, 1650, 1.0, min(1.0, kk * 1.5), t)
        iron_rod(cr, 540, 1500 - kk * 2600, 1.2, 0.0)
        cr.set_source_rgba(1, 0.9, 0.5, 0.7); cr.set_line_width(8)
        for dx in (-30, 0, 30): cr.move_to(540 + dx, 1500 - kk * 2600 + 260); cr.line_to(540 + dx, 1500 - kk * 2600 + 600); cr.stroke()
    ov.append((tl("ONE SPARK", 130, WH, stroke=12), 540, 210, pop(u, 0.25), 1))
    if t > tb: ov.append((tl("FIRED LIKE A ROCKET", 100, RD, stroke=10), 540, 350, appear(t, tb), 1))

def s5(cr, t, u, ov):
    rgb(cr, (25, 28, 38)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    k = min(1.0, max(0.0, (t - ST[5] - 0.2) / max(0.5, DURS[5] - 0.8)))
    brain_side(cr, 540, 1150, 1.15, dmg=k, rod=k, t=t)
    ov.append((tl("IN UNDER HIS CHEEK", 100, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    if t > T(5, "out the top") - 0.3: ov.append((tl("OUT THE TOP OF HIS SKULL", 86, Y, stroke=9, maxw=1020), 540, 345, appear(t, T(5, "out the top") - 0.3), 1))

def s6(cr, t, u, ov):
    rock_cut(cr, W, H, 1500, t, smoke=0.4)
    gage(cr, 170, 1800, 0.8, shock=1.0)
    k = min(1.0, max(0.0, (t - ST[6]) / max(0.6, DURS[6] - 0.6)))
    dist_marker(cr, 200, 960, 1640, k)
    f = k; xx = 200 + 760 * f; yy = 1640 - 500 * math.sin(math.pi * f)
    ang = math.atan2(760, -500 * math.pi * math.cos(math.pi * f)) if f < 1 else 2.6
    iron_rod(cr, xx, yy - (0 if f < 1 else -30), 0.8, ang)
    ov.append((tl("IT LANDED", 120, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    if t > T(6, "eighty") - 0.3: ov.append((tl("80 FEET AWAY", 140, Y, stroke=13), 540, 350, appear(t, T(6, "eighty") - 0.3), 1))

def s7(cr, t, u, ov):
    rgb(cr, (30, 25, 35)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    glow(cr, 540, 1300, 650, 0.45, col=(1.0, 0.8, 0.4))
    gage(cr, 540, 1900, 1.7, patch=False, smile=1.0 if t > T(7, "next") - 0.3 else 0.0, shock=0.0 if t > T(7, "next") - 0.3 else 1.0)
    qmark(cr, 870, 1150, 1.2, a=appear(t, ST[7] + 0.4))
    ov.append((tl("THE STRANGEST PART", 104, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("WASN'T THAT HE LIVED", 96, Y, stroke=10), 540, 340, appear(t, T(7, "wasn't") - 0.3), 1))
    fpill(cr, ov, t, ST[7] + 1.0)

def s8(cr, t, u, ov):
    td = T(8, "calmly") - 0.2
    if t < td:
        sky(cr, W, H, 1300); cloud(cr, (200 + t * 10) % 1300 - 150, 380, 0.9); hills(cr, W, 1300, t * 20); ground(cr, W, H, 1300)
        house(cr, 820, 1350, 260, 250, (200, 190, 170), (90, 60, 50), seed=2)
        x = 260 + (t - ST[8]) * 60
        cart(cr, x, 1820, 0.85, t, wheel=t * 3)
        gage(cr, x, 1640, 0.85, sit=True, smile=0.0, talk=0.0)
        ox(cr, x + 470, 1820, 0.85, t=t)
        ov.append((tl("HE RODE INTO TOWN", 106, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
        ov.append((tl("SITTING UP IN AN OX CART", 82, Y, stroke=9, maxw=1020), 540, 340, appear(t, T(8, "sitting") - 0.3), 1))
    else:
        interior(cr, W, H, 1550, dark=0.3)
        doctor(cr, 800, 1880, 1.2, face=-1, sweat=1.0, grin=0.0)
        gage(cr, 330, 1880, 1.4, talk=1.0, t=t, smile=0.5)
        ov.append((tl("HE TOLD THE DOCTOR:", 90, WH, stroke=9), 540, 210, pop(t - td, 0.25), 1))
        ov.append((tl("\u201cHERE IS BUSINESS", 104, Y, stroke=10), 540, 340, appear(t, T(8, "here") - 0.3), 1))
        ov.append((tl("ENOUGH FOR YOU\u201d", 104, Y, stroke=10), 540, 460, appear(t, T(8, "enough") - 0.3), 1))

def s9(cr, t, u, ov):
    te = T(9, "He only") - 0.2
    if t < te:
        rgb(cr, (25, 28, 38)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
        brain_side(cr, 540, 1150, 1.15, dmg=1.0, rod=1.0, t=t)
        tm = T(9, "missed") - 0.3
        if t > tm:
            cr.set_source_rgba(0.3, 1, 0.4, 0.9); cr.set_line_width(10); cr.arc(540 - 92, 1150 + 160, 130 * appear(t, tm, 0.3), 0, 2 * math.pi); cr.stroke()
        ov.append((tl("FRONT OF BRAIN: WRECKED", 84, RD, stroke=9, maxw=1020), 540, 210, pop(u, 0.25), 1))
        if t > tm: ov.append((tl("BREATHING PARTS: MISSED", 84, (130, 255, 150), stroke=9, maxw=1020), 540, 340, appear(t, tm), 1))
    else:
        rock_cut(cr, W, H, 1500, t)
        gage(cr, 540, 1880, 1.7, patch=True, smile=1.0)
        ov.append((tl("ONLY LOST", 120, WH, stroke=11), 540, 210, pop(t - te, 0.25), 1))
        ov.append((tl("HIS LEFT EYE", 130, Y, stroke=12), 540, 345, appear(t, T(9, "left eye") - 0.3), 1))

def s10(cr, t, u, ov):
    interior(cr, W, H, 1550, dark=0.2)
    tr = T(10, "Rude") - 0.2
    gage(cr, 540, 1880, 1.5, patch=True, rude=1.0 if t > tr else 0.0, t=t)
    person(cr, 150, 1900, 1.0, face=1, coat=(70, 90, 120), hat="cap", look_up=0.3)
    person(cr, 940, 1900, 1.0, face=-1, coat=(110, 70, 60), hat="bowler", look_up=0.3)
    ov.append((tl("A DIFFERENT MAN", 120, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    if t > tr: ov.append((tl("RUDE. RESTLESS.", 100, RD, stroke=10), 540, 345, appear(t, tr), 1))
    if t > T(10, "No longer") - 0.3: ov.append((tl("\u201cNO LONGER GAGE\u201d", 96, Y, stroke=10), 540, 470, appear(t, T(10, "No longer") - 0.3), 1))

def s11(cr, t, u, ov):
    barnum(cr, W, H, 1600, t)
    gage(cr, 540, 1880, 1.35, patch=True, hold_rod=True, smile=1.0)
    for k, x in enumerate((130, 950)):
        person(cr, x, 1950, 0.9, face=1 if k == 0 else -1, coat=[(60, 70, 110), (100, 60, 60)][k], hat=["bowler", "cap"][k], look_up=0.4)
    ov.append((tl("ON TOUR WITH HIS ROD", 98, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    if t > T(11, "Barnum") - 0.5: ov.append((tl("AT P.T. BARNUM'S?", 100, Y, stroke=10), 540, 345, appear(t, T(11, "Barnum") - 0.5), 1))
    if t > T(11, "Barnum") - 0.5: ov.append((tl("(REPORTEDLY)", 64, WH, stroke=7), 540, 455, appear(t, T(11, "Barnum") - 0.3), 1))

def s12(cr, t, u, ov):
    andes(cr, W, H, 1250, t)
    x = 120 + (t - ST[12]) * 60
    stagecoach(cr, x, 1800, 0.7, t, driver=lambda c, xx, yy: gage(c, xx, yy + 330, 0.5, patch=True, hat=True))
    ov.append((tl("THEN: CHILE", 130, WH, stroke=12), 540, 210, pop(u, 0.25), 1))
    if t > T(12, "stagecoach") - 0.4: ov.append((tl("6-HORSE STAGECOACH", 96, Y, stroke=10), 540, 345, appear(t, T(12, "stagecoach") - 0.4), 1))
    if t > T(12, "seven") - 0.3: ov.append((tl("FOR ~7 YEARS", 90, WH, stroke=9), 540, 465, appear(t, T(12, "seven") - 0.3), 1))

def s13(cr, t, u, ov):
    museum_hall(cr, W, H, 1550)
    museum_case(cr, 540, 1960, 1.3)
    ov.append((tl("DIED 12 YEARS LATER", 96, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    if t > T(13, "skull") - 0.3: ov.append((tl("SKULL + ROD", 120, Y, stroke=11), 540, 345, appear(t, T(13, "skull") - 0.3), 1))
    if t > T(13, "Harvard") - 0.3: ov.append((tl("NOW AT HARVARD", 84, WH, stroke=9), 540, 465, appear(t, T(13, "Harvard") - 0.3), 1))

def s14(cr, t, u, ov):
    rock_cut(cr, W, H, 1500, t)
    gage(cr, 540, 1880, 1.6, patch=True, hold_rod=True, smile=1.0)
    ov.append((tl("COULD YOU GO BACK", 100, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("TO WORK AFTER THAT?", 104, Y, stroke=10), 540, 340, pop(u - 0.15, 0.25), 1))
    tf = T(14, "Follow")
    if t > tf - 0.2: ov.append((tl("FOLLOW FOR MORE", 96, (255, 120, 150), stroke=10), 540, 480, appear(t, tf - 0.2), 1))

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]
CAM_STYLE = {0: "shake", 4: "shake", 6: "shake", 7: "punch", 9: "push", 10: "punch"}

# Camera: every scene gets movement. Styles cycle per scene unless CAM_STYLE[i] is set.
# "punch" = quick zoom-in that settles, "push" = slow push-in, "pull" = slow pull-out,
# "panl"/"panr" = slow sideways drift, "shake" = punch + short shake (for impacts).
CAM_CYCLE = ["punch", "panr", "push", "panl", "pull", "punch", "push"]
CAM_STYLE = globals().get('CAM_STYLE', {})
def cam(cr, i, u):
    dur = max(0.6, scene_end(i) - ST[i]); k = min(1.0, max(0.0, u / dur))
    e = 1 - (1 - k) ** 2
    st = CAM_STYLE.get(i, CAM_CYCLE[i % len(CAM_CYCLE)])
    z, dx, dy = 1.04, 0.0, 0.0
    if st in ("punch", "shake"):
        p = min(1.0, u / 0.35); z = 1.04 + 0.10 * (1 - (1 - p) ** 3) - 0.04 * e
        if st == "shake" and u < 0.5:
            amp = 14 * (1 - u / 0.5); dx = amp * math.sin(u * 90); dy = amp * math.cos(u * 77)
    elif st == "push": z = 1.03 + 0.09 * e
    elif st == "pull": z = 1.12 - 0.08 * e
    elif st == "panl": z = 1.08; dx = 40 - 80 * e
    elif st == "panr": z = 1.08; dx = -40 + 80 * e
    cr.translate(W / 2 + dx, H / 2 + dy); cr.scale(z, z); cr.translate(-W / 2, -H / 2)

def scene_at(t):
    i = 0
    for k in range(len(ST)):
        if t >= ST[k] - 0.12: i = k
    return i

def frame(fi):
    t = fi / FPS; i = scene_at(t); u = t - (ST[i] - 0.12)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    cam(cr, i, u)
    ov = []
    SCENES[i](cr, t, u, ov)
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    img = Image.fromarray(a[:, :, [2, 1, 0, 3]], "RGBA")
    for lay, x, y, sc, al in ov:
        if sc > 0.01 and al > 0.01: put(img, lay, x, y, sc, al)
    c = caption_at(t)
    if c:
        ct, txt = c
        put(img, tl(txt, 96, (255, 255, 255), stroke=9), 540, 1480, 1.0 + 0.12 * max(0, 1 - (t - ct) / 0.1))
    if u < 0.08 and i > 0:
        img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.5 * (1 - u / 0.08))
    return np.asarray(img.convert("RGB"))

def audio():
    SR = 44100; N = int(END * SR) + SR; vo = np.zeros(N, np.float32); fx = np.zeros(N, np.float32); mu = np.zeros(N, np.float32)
    rng = np.random.default_rng(1)
    def add(buf, s, at, g=1.0):
        i = int(at * SR)
        if i < 0 or i >= N: return
        j = min(N, i + len(s)); buf[i:j] += s[:j - i] * g
    for k in range(len(LINES)):
        a, sr = sf.read(AUD[k], dtype="float32")
        if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
        add(vo, a, ST[k], 1.0)
    def tt(d): return np.arange(int(d * SR)) / SR
    def whoosh():
        x = tt(0.35); n = np.convolve(rng.normal(0, 1, len(x)), np.ones(30) / 30, "same"); return n * np.sin(np.pi * x / 0.35) * 0.9
    def boom():
        x = tt(0.9); return np.sin(2 * np.pi * (70 * np.exp(-x * 3)) * x) * np.exp(-x * 5) * 1.4 + rng.normal(0, 1, len(x)) * np.exp(-x * 30) * 0.4
    def clang():
        x = tt(0.5); return (np.sin(2*np.pi*620*x)+0.6*np.sin(2*np.pi*1460*x)+0.3*np.sin(2*np.pi*2310*x))*np.exp(-x*9)*0.5
    for k in range(1, len(ST)): add(fx, whoosh(), ST[k] - 0.2, 0.3)
    x = tt(0.6); ching = (np.sin(2*np.pi*2093*x)+np.sin(2*np.pi*2637*x))*np.exp(-x*5)*0.25
    add(fx, boom(), 0.05, 0.8)
    add(fx, clang(), 0.3, 0.6)
    add(fx, clang(), T(3, "iron"), 0.5)
    x = tt(0.4); fizz = rng.normal(0, 1, len(x)) * np.exp(-x * 4) * 0.25
    add(fx, fizz, T(4, "spark"), 0.6)
    add(fx, boom(), T(4, "blast") - 0.1, 0.9)
    add(fx, whoosh(), T(4, "rocket"), 0.6)
    add(fx, whoosh(), ST[6] + 0.2, 0.5)
    add(fx, clang(), T(6, "landed"), 0.7)
    add(fx, boom(), ST[7], 0.5)
    add(fx, ching, ST[7] + 1.0, 0.6)
    add(fx, ching, T(9, "missed"), 0.5)
    add(fx, boom(), T(10, "Rude"), 0.5)
    add(fx, ching, T(11, "Barnum"), 0.5)
    add(fx, clang(), T(13, "skull"), 0.5)
    def mt(m): return 440 * 2 ** ((m - 69) / 12)
    mel = [64, 67, 71, 67, 69, 66, 62, 66, 64, 67, 71, 74, 72, 69, 66, 63]
    bass = [40, 47, 38, 45, 43, 50, 47, 42]
    tm = 0.0; i = 0
    while tm < END:
        e8 = 0.19 if i % 2 == 0 else 0.13
        x = tt(0.22); f = mt(mel[i % len(mel)])
        add(mu, (np.sin(2*np.pi*f*x) + 0.4*np.sin(4*np.pi*f*x) + 0.15*np.sin(6*np.pi*f*x)) * np.exp(-x*14) * 0.3, tm)
        if i % 2 == 0:
            x = tt(0.3); add(mu, np.sin(2*np.pi*mt(bass[(i//2) % len(bass)])*x) * np.exp(-x*7) * 0.55, tm)
            if i % 4 == 0: x = tt(0.15); add(mu, np.sin(2*np.pi*(80-150*x)*x)*np.exp(-x*25)*0.6, tm)
        tm += e8; i += 1
    env = np.abs(vo); win = int(0.15 * SR); env = np.convolve(env, np.ones(win) / win, "same")
    duck = 1 - 0.65 * np.clip(env / 0.05, 0, 1)
    mix = vo * 1.0 + fx * 0.8 + mu * 0.35 * duck
    fade = np.clip((END - np.arange(N) / SR) / 0.5, 0, 1); mix *= fade
    mix = np.tanh(mix * 1.2) * 0.85
    pcm = (mix[:int(END * SR)] * 32767).astype(np.int16)
    import wave as wavmod
    with wavmod.open("a.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "audio": audio()
    elif m == "nf": print(NF, END, [round(s, 2) for s in ST])
    elif m == "sheet":
        ts = [float(v) for v in sys.argv[2].split(",")]
        ims = [Image.fromarray(frame(int(v * FPS))).resize((270, 480)) for v in ts]
        S = Image.new("RGB", (270 * len(ims), 480)); [S.paste(im, (k * 270, 0)) for k, im in enumerate(ims)]; S.save("sheet.jpg")
    elif m == "frames":
        a, b = int(sys.argv[2]), min(int(sys.argv[3]), NF)
        tmp = f"c{a}.tmp.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for fi in range(a, b): ff.stdin.write(frame(fi).tobytes())
        ff.stdin.close(); ff.wait()
        if ff.returncode == 0: os.rename(tmp, f"c{a}.mp4")
