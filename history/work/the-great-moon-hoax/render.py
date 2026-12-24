import sys, os, math, json, random, subprocess, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
from PIL import Image, ImageDraw
from textkit import text_layer, put, ANTON, ARCHIVO
from draw import *
from draw2 import person
from draw11 import glow
from draw12 import table
from draw16 import old_major
from draw17 import conman
from draw18 import *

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

GAP_AFTER = [0.2] + [0.3] * 5 + [0.5] + [0.3] * 7 + [0.0]
ST = []; t = 0.0
for d, g in zip(DURS, GAP_AFTER): ST.append(t); t += d + g
END = ST[-1] + DURS[-1] + 1.2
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

def bats_fly(cr, t, t0, n=4, seed=3, s=0.55):
    rnd = random.Random(seed)
    for k in range(n):
        at = t0 + k * 0.25
        if t > at:
            kk = t - at; d = 1 if k % 2 == 0 else -1
            x0 = -250 if d > 0 else W + 250
            man_bat(cr, x0 + d * kk * rnd.uniform(220, 320), rnd.uniform(680, 1100) + 40 * math.sin(kk * 2 + k), s * rnd.uniform(0.7, 1.1), t, face=d, phase=k)

def s0(cr, t, u, ov):
    moonscape(cr, W, H, 1250, t, trees=False)
    temple(cr, 300, 1300, 0.55)
    man_bat(cr, 600, 1050 + 30 * math.sin(t * 2), 1.4, t)
    bats_fly(cr, t, 0.8, 3, s=0.6)
    if t > 0.9:
        sun_paper(cr, 250, 1640, 0.45 * appear(t, 0.9, 0.3), rot=-0.15, head1="BAT PEOPLE", head2="ON THE MOON")
    ov.append((tl("BAT PEOPLE", 150, Y, stroke=13), 540, 230, 1.0 + 0.04 * math.sin(t * 6), 1))
    ov.append((tl("FOUND ON THE MOON", 96, WH, stroke=10), 540, 370, 1, 1))
    if t > 0.9: ov.append((tl("(SAID A NEWSPAPER)", 72, RD, stroke=8), 540, 475, appear(t, 0.9), 1))

def s1(cr, t, u, ov):
    night(cr, W, H, t)
    cr.set_source_rgb(0.9, 0.9, 0.85); cr.arc(850, 380, 120, 0, 2 * math.pi); cr.fill()
    rgb(cr, (50, 60, 50)); cr.rectangle(-400, 1600, W + 800, 1200); cr.fill()
    observatory(cr, 560, 1620, 0.8)
    telescope(cr, 330, 1620, 0.75, aim=-0.6)
    old_major(cr, 930, 1900, 1.0, face=-1, point=0.7 if t > T(1, "telescope") - 0.4 else 0.2)
    ov.append((tl("THE NEW YORK SUN", 110, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("SIR JOHN HERSCHEL", 100, Y, stroke=10), 540, 340, appear(t, T(1, "John") - 0.3), 1))
    if t > T(1, "telescope") - 0.3: ov.append((tl("+ A GIANT TELESCOPE", 76, (150, 210, 255), stroke=8), 540, 460, appear(t, T(1, "telescope") - 0.3), 1))

def s2(cr, t, u, ov):
    night(cr, W, H, t)
    cr.set_source_rgb(0.9, 0.9, 0.85); cr.arc(900, 300, 150, 0, 2 * math.pi); cr.fill()
    rgb(cr, (50, 60, 50)); cr.rectangle(-400, 1700, W + 800, 1200); cr.fill()
    telescope(cr, 380, 1720, 1.25, aim=-0.55, glow_a=0.6 + 0.4 * math.sin(t * 5))
    ta = T(2, "animals")
    def view():
        moonscape(cr, W, H, 1150, t, show_earth=False, lake=False, crystals=True)
        unigoat(cr, 300 + (t - ta) * 60, 1450, 0.9, t, phase=0); beaver(cr, 760, 1480, 0.8, t)
    lens_view(cr, 540, 1050, 380, view, appear(t, ta - 0.2, 0.35) if t > ta - 0.2 else 0)
    ov.append((tl("A 24-FOOT LENS", 130, Y, stroke=12), 540, 210, pop(u, 0.25), 1))
    if t > ta - 0.3: ov.append((tl("IT COULD SEE ANIMALS", 86, WH, stroke=9), 540, 340, appear(t, ta - 0.3), 1))

def s3(cr, t, u, ov):
    tg = T(3, "goats")
    def view():
        moonscape(cr, W, H, 1150, t, show_earth=True)
        if t > tg - 0.3:
            for k, (x, s, ph) in enumerate(((320, 1.1, 0), (720, 0.9, 1.5), (520, 0.7, 3))):
                unigoat(cr, x + (t - tg) * 70 * (1 if k != 1 else -1), 1500 + k * 80, s, t, face=1 if k != 1 else -1, phase=ph)
    lens_view(cr, 540, 1080, 560, view, 1.0)
    ov.append((tl("FORESTS & OCEANS", 110, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    if t > tg - 0.3: ov.append((tl("ONE-HORNED BLUE GOATS", 84, (150, 190, 255), stroke=9), 540, 340, appear(t, tg - 0.3), 1))
    if t > T(3, "unicorns") - 0.3: ov.append((tl("\u201cMOON UNICORNS\u201d", 90, Y, stroke=9), 540, 460, appear(t, T(3, "unicorns") - 0.3), 1))

def s4(cr, t, u, ov):
    moonscape(cr, W, H, 1250, t, crystals=False)
    th = T(4, "huts")
    hut(cr, 820, 1460, 0.9, t if t > th - 0.5 else 0.0)
    for k, (x, ph) in enumerate(((180, 0), (430, 1.6))):
        beaver(cr, x + (t - ST[4]) * 50, 1720 + k * 60, 1.25 - 0.2 * k, t, phase=ph, baby=(k == 0))
    ov.append((tl("BEAVERS THAT WALKED", 104, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("ON TWO LEGS", 120, Y, stroke=11), 540, 345, appear(t, T(4, "two") - 0.3), 1))
    if t > th - 0.3: ov.append((tl("AND LIVED IN HUTS", 76, (150, 210, 255), stroke=8), 540, 465, appear(t, th - 0.3), 1))

def s5(cr, t, u, ov):
    moonscape(cr, W, H, 1300, t, trees=False, lake=False)
    temple(cr, 540, 1420, 0.9)
    tw = T(5, "winged")
    if t > tw - 0.4:
        man_bat(cr, 540, 1080 + 30 * math.sin(t * 2), 1.3 * appear(t, tw - 0.4, 0.35), t)
        bats_fly(cr, t, tw, 4, seed=7, s=0.55)
    ov.append((tl("THE BIG REVEAL:", 104, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    if t > tw - 0.3: ov.append((tl("WINGED MAN-BATS", 120, Y, stroke=11), 540, 345, appear(t, tw - 0.3), 1))
    if t > T(5, "four") - 0.3: ov.append((tl("ABOUT 4 FEET TALL", 76, (150, 210, 255), stroke=8), 540, 465, appear(t, T(5, "four") - 0.3), 1))

def s6(cr, t, u, ov):
    rgb(cr, (20, 18, 40)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    starfield(cr, W, H, t)
    glow(cr, 540, 1250, 650, 0.45, col=(0.6, 0.6, 1.0))
    man_bat(cr, 540, 1250, 1.7, t, flap=0.6)
    ov.append((tl("BUT THE WILDEST PART", 96, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("WAS WHO BELIEVED IT", 100, Y, stroke=11), 540, 340, appear(t, T(6, "believed") - 0.6), 1))
    tf = ST[6] + 1.0
    if t > tf:
        cr.save(); cr.translate(860, 760); s_ = appear(t, tf, 0.3); cr.scale(s_, s_); cr.rotate(0.12)
        rrect(cr, -150, -55, 300, 110, 28); outline_fill(cr, (235, 40, 80), 6); cr.restore()
        ov.append((tl("+ FOLLOW", 70, WH, stroke=6), 860, 760, appear(t, tf, 0.3), 1))

def s7(cr, t, u, ov):
    street_1835(cr, W, H, 1500, t)
    cols = [(60, 70, 110), (110, 60, 60), (60, 100, 70), (90, 80, 60), (70, 70, 80)]
    for k, x in enumerate((120, 330, 560, 780, 980)):
        person(cr, x, 1880 + (k % 2) * 30, 0.95, face=1 if k % 2 else -1, coat=cols[k], hat="bowler" if k % 2 else "cap", look_up=0.6)
    for k in range(6):
        at = ST[7] + 0.3 + k * 0.3
        if t > at:
            kk = t - at
            sun_paper(cr, 100 + k * 170 + 30 * math.sin(kk * 3), -200 + kk * 420, 0.35, rot=kk * 1.2 * (1 if k % 2 else -1))
    ov.append((tl("REPRINTED ACROSS", 100, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("AMERICA & EUROPE", 110, Y, stroke=11), 540, 340, appear(t, T(7, "America") - 0.3), 1))

def s8(cr, t, u, ov):
    street_1835(cr, W, H, 1500, t)
    cr.set_source_rgba(0, 0, 0, 0.35); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    ts = T(8, "sixty")
    n = int(min(18, max(0, (t - ST[8]) * 9)))
    rnd = random.Random(2)
    for k in range(n):
        pamphlet(cr, 540 + rnd.uniform(-330, 330), 1700 - (k // 4) * 90 + rnd.uniform(-20, 20), 0.85, rot=rnd.uniform(-0.4, 0.4))
    ov.append((tl("A PAMPHLET VERSION", 96, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    if t > ts - 0.3: ov.append((tl("60,000 COPIES", 140, (140, 230, 120), stroke=12), 540, 350, appear(t, ts - 0.3), 1))
    if t > T(8, "month") - 0.3: ov.append((tl("IN ABOUT A MONTH", 80, Y, stroke=9), 540, 480, appear(t, T(8, "month") - 0.3), 1))

def s9(cr, t, u, ov):
    rgb(cr, (60, 45, 40)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    glow(cr, 540, 1100, 700, 0.35, col=(1, 0.85, 0.5))
    tj = T(9, "journal"); tsd = T(9, "shut")
    journal(cr, 540, 1150, 1.05 * appear(t, ST[9] + 0.1, 0.3), rot=0.04, stamp=appear(t, tsd - 0.1, 0.2) if t > tsd - 0.1 else 0)
    ov.append((tl("ITS \u201cSOURCE\u201d?", 120, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    if t > tj - 0.3: ov.append((tl("A SCOTTISH JOURNAL", 92, Y, stroke=10), 540, 340, appear(t, tj - 0.3), 1))
    if t > tsd - 0.2: ov.append((tl("THAT HAD SHUT DOWN", 80, RD, stroke=9), 540, 460, appear(t, tsd - 0.2), 1))

def s10(cr, t, u, ov):
    th = T(10, "Herschel")
    if t < th - 0.2:
        rgb(cr, (95, 75, 60)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
        glow(cr, 700, 1100, 500, 0.5, col=(1, 0.85, 0.5))
        conman(cr, 380, 1880, 1.2, smirk=1.0, point=0.6 + 0.1 * math.sin(t * 12), t=t, cane=False)
        table(cr, 620, 1880, 1.1)
        sun_paper(cr, 640, 1500, 0.33, rot=0.1, head1="DISCOVERIES", head2="IN THE MOON")
        ov.append((tl("THE REAL AUTHOR:", 100, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
        ov.append((tl("RICHARD ADAMS LOCKE", 92, Y, stroke=10), 540, 340, appear(t, T(10, "Richard") - 0.3), 1))
    else:
        night(cr, W, H, t)
        rgb(cr, (50, 60, 50)); cr.rectangle(-400, 1600, W + 800, 1200); cr.fill()
        telescope(cr, 300, 1620, 0.75, aim=-0.6)
        old_major(cr, 880, 1900, 1.1, face=-1, point=0.0)
        qmark(cr, 700, 1050, appear(t, th, 0.3))
        ov.append((tl("HERSCHEL", 140, WH, stroke=12), 540, 210, appear(t, th - 0.2), 1))
        ov.append((tl("HAD NO IDEA", 120, Y, stroke=11), 540, 345, appear(t, T(10, "idea") - 0.3), 1))

def s11(cr, t, u, ov):
    tu = T(11, "until")
    night(cr, W, H, t)
    rgb(cr, (50, 60, 50)); cr.rectangle(-400, 1600, W + 800, 1200); cr.fill()
    old_major(cr, 540, 1880, 1.25, point=0.3 if t < tu else 0.9)
    if t > tu - 0.2:
        cols = [(60, 70, 110), (110, 60, 60), (60, 100, 70), (90, 80, 60)]
        for k, (x, f) in enumerate(((120, 1), (270, 1), (820, -1), (980, -1))):
            person(cr, x, 1900, 0.85, face=f, coat=cols[k], hat="bowler" if k % 2 else "cap")
            qmark(cr, x, 1250 + 20 * math.sin(t * 6 + k), 0.6 * appear(t, tu + k * 0.15, 0.25) if t > tu + k * 0.15 else 0)
    ov.append((tl("HE WAS AMUSED...", 110, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    if t > tu - 0.2: ov.append((tl("UNTIL EVERYONE ASKED", 88, Y, stroke=9), 540, 340, appear(t, tu - 0.2), 1))
    if t > T(11, "bat") - 0.3: ov.append((tl("ABOUT THE BAT PEOPLE", 76, (150, 210, 255), stroke=8), 540, 460, appear(t, T(11, "bat") - 0.3), 1))

def s12(cr, t, u, ov):
    tf = T(12, "set")
    sky(cr, W, H, 1600, top=(120, 175, 225)); sun(cr, 880, 330, 130)
    rgb(cr, (70, 90, 60)); cr.rectangle(-400, 1600, W + 800, 1200); cr.fill()
    observatory(cr, 560, 1640, 1.1, fire=appear(t, tf - 0.4, 0.4) if t > tf - 0.4 else 0, t=t)
    tt_ = T(12, "telescope")
    if t > tt_ - 0.3:
        cr.set_source_rgba(1, 0.95, 0.6, 0.5); cr.set_line_width(30); cr.move_to(880, 330); cr.line_to(560, 1000); cr.stroke()
    if t > tf - 0.4:
        cr.set_source_rgba(0.2, 0.2, 0.2, 0.5)
        for k in range(5): cr.arc(560 + 60 * math.sin(t * 2 + k), 900 - ((t * 120 + k * 80) % 500), 60 + k * 10, 0, 2 * math.pi); cr.fill()
    ov.append((tl("EVEN THE ENDING", 110, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("WAS A TRICK", 120, Y, stroke=11), 540, 345, appear(t, T(12, "trick") - 0.3), 1))
    if t > tf - 0.3: ov.append((tl("THE OBSERVATORY BURNED", 76, RD, stroke=8), 540, 465, appear(t, tf - 0.3), 1))

def s13(cr, t, u, ov):
    rgb(cr, (50, 35, 45)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    glow(cr, 540, 1200, 650, 0.4, col=(1, 0.4, 0.3))
    ts_ = T(13, "stealing")
    conman(cr, 540, 1900, 1.45, smirk=0.0, shock=1.0 if t < ts_ else 0.0, sad=1.0, point=0.9 if t > ts_ - 0.3 else 0.0, t=t, hat=False, cane=False, suit=(25, 25, 30))
    sun_paper(cr, 230, 1450, 0.32, rot=-0.3 + 0.05 * math.sin(t * 20))
    ov.append((tl("EDGAR ALLAN POE", 120, Y, stroke=11), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("WAS FURIOUS", 110, RD, stroke=11), 540, 345, appear(t, T(13, "furious") - 0.3), 1))
    if t > ts_ - 0.3: ov.append((tl("SAID LOCKE STOLE HIS IDEA", 76, WH, stroke=8, maxw=1020), 540, 465, appear(t, ts_ - 0.3), 1))

def s14(cr, t, u, ov):
    moonscape(cr, W, H, 1300, t)
    man_bat(cr, 620, 1200, 1.3, t, wave=1.0)
    beaver(cr, 220, 1800, 1.0, t, walk=0.0); unigoat(cr, 860, 1820, 0.8, t, face=-1, walk=0.0)
    ov.append((tl("WOULD YOU HAVE", 104, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("BELIEVED IT?", 130, Y, stroke=11), 540, 340, pop(u - 0.15, 0.25), 1))
    tf = T(14, "Follow")
    if t > tf - 0.2: ov.append((tl("FOLLOW FOR MORE", 96, (255, 120, 150), stroke=10), 540, 480, appear(t, tf - 0.2), 1))

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]
CAM_STYLE = {0: "punch", 5: "shake", 6: "shake", 9: "push", 12: "shake", 13: "punch"}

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
    add(fx, boom(), 0.2, 0.6)
    x = tt(0.6); ching = (np.sin(2*np.pi*2093*x)+np.sin(2*np.pi*2637*x))*np.exp(-x*5)*0.25
    x = tt(0.25); flap = np.convolve(rng.normal(0, 1, len(x)), np.ones(60) / 60, "same") * np.exp(-x * 12) * 3.0
    for k in range(4): add(fx, flap, 0.8 + k * 0.25, 0.5)
    add(fx, ching, 0.9, 0.5)
    add(fx, ching, T(2, "animals"), 0.5)
    add(fx, ching, T(3, "unicorns"), 0.5)
    add(fx, boom(), T(5, "winged"), 0.6)
    for k in range(4): add(fx, flap, T(5, "winged") + k * 0.25, 0.5)
    add(fx, boom(), ST[6], 0.7)
    add(fx, ching, T(8, "sixty"), 0.7)
    add(fx, boom(), T(9, "shut"), 0.6)
    add(fx, boom(), T(10, "Herschel"), 0.4)
    add(fx, boom(), T(12, "set"), 0.7)
    add(fx, boom(), T(13, "furious"), 0.5)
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
