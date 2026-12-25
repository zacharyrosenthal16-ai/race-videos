import sys, os, math, json, random, subprocess, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
from PIL import Image, ImageDraw
from textkit import text_layer, put, ANTON, ARCHIVO
from draw import *
from draw3 import mp
from draw12 import table
from draw10 import clinic, doctor
from draw15 import nosign
from draw20 import *

W, H, FPS = 1080, 1920, 30
HOR = 1150
VO = json.load(open("vo.json")); LINES = VO["text"]; DURS = VO["dur"]
def scene_end(i): return ST[i + 1] if i + 1 < len(ST) else END
def word_t(i, word):
    txt = LINES[i]; k = txt.find(word)
    return ST[i] + (DURS[i] - 0.1) * k / len(txt)

GAP_AFTER = [0.25, 0.15, 0.15, 0.15, 0.15, 0.2, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.2, 0.0]
ST = []; t = 0.1
for d, g in zip(DURS, GAP_AFTER): ST.append(t); t += d + g
END = ST[-1] + DURS[-1] + 0.9
NF = int(END * FPS)
CAPS = LINES
CH = []
for i, txt in enumerate(CAPS):
    words = txt.split(); pos = 0; n = len(txt)
    for j in range(0, len(words), 3):
        chunk = " ".join(words[j:j + 3]); k = txt.find(words[j], pos); pos = k + len(chunk)
        CH.append((ST[i] + (DURS[i] - 0.1) * k / n, i, chunk.upper()))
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
DRESSES = [(60, 110, 180), (60, 110, 180), (70, 125, 195), (55, 100, 170)]

def bubbles(cr, t, t0, pts, gap=0.25):
    for k, (x, y, r) in enumerate(pts):
        at = t0 + k * gap
        if t > at:
            kk = t - at
            haha(cr, x + 10 * math.sin(t * 3 + k), y - kk * 40, appear(t, at, 0.2) * (0.9 + 0.08 * math.sin(t * 9 + k)), rot=r)

def fpill(cr, ov, t, tf):
    if t > tf:
        cr.save(); cr.translate(860, 760); s_ = appear(t, tf, 0.3); cr.scale(s_, s_); cr.rotate(0.12)
        rrect(cr, -150, -55, 300, 110, 28); outline_fill(cr, (235, 40, 80), 6); cr.restore()
        ov.append((tl("+ FOLLOW", 70, WH, stroke=6), 860, 760, appear(t, tf, 0.3), 1))

def girls_row(cr, t, xs, yg, s, mood="laugh", sit=False):
    for k, x in enumerate(xs):
        schoolgirl(cr, x, yg + (k % 2) * 30, s, face=1 if k % 2 else -1, mood=mood, t=t, seed=k * 1.7, dress=DRESSES[k % 4])

def s0(cr, t, u, ov):
    classroom(cr, W, H, 1500)
    desk(cr, 540, 1640, 1.6)
    girls_row(cr, t, (200, 540, 880), 1880, 1.0)
    bubbles(cr, t, 0.0, [(220, 1000, -0.2), (820, 950, 0.2), (520, 1150, 0.05), (330, 1260, 0.25), (760, 1240, -0.25)], 0.22)
    ov.append((tl("A LAUGHING DISEASE", 110, WH, stroke=11), 540, 210, 1, 1))
    ov.append((tl("SHUT DOWN 14 SCHOOLS", 108, Y, stroke=11), 540, 345, 1.0 + 0.03 * math.sin(t * 6), 1))
    tc = 1.0
    closed_sign(cr, 540, 760, 1.3 * appear(t, tc, 0.25), rot=-0.12)

def s1(cr, t, u, ov):
    classroom(cr, W, H, 1500)
    girls_row(cr, t, (230, 540, 850), 1860, 1.15)
    bubbles(cr, t, ST[1] + 0.3, [(230, 1000, -0.2), (540, 900, 0.1), (850, 1000, 0.2)], 0.3)
    ov.append((tl("3 SCHOOLGIRLS", 130, WH, stroke=12), 540, 220, pop(u), 1))
    ov.append((tl("COULDN'T STOP LAUGHING", 92, Y, stroke=10), 540, 350, appear(t, T(1, "could") - 0.1), 1))

def s2(cr, t, u, ov):
    lake_school(cr, W, H, 1200, t)
    ov.append((tl("TANGANYIKA, 1962", 112, WH, stroke=11), 540, 220, pop(u), 1))
    ov.append((tl("(NOW TANZANIA)", 80, Y, stroke=9), 540, 340, appear(t, T(2, "Tanganyika") - 0.1), 1))
    ov.append((tl("GIRLS' BOARDING SCHOOL", 66, WH, stroke=8), 540, 450, appear(t, T(2, "girls") - 0.1), 1))

def s3(cr, t, u, ov):
    classroom(cr, W, H, 1300, board_txt=False)
    k = min(1.0, max(0.0, (t - ST[3] - 0.3) / (DURS[3] - 0.6)))
    nlaugh = int(round(k * 12))
    idx = 0
    for row, (yg, s) in enumerate(((1420, 0.55), (1640, 0.65), (1900, 0.78))):
        n = 4
        for c in range(n):
            x = 150 + c * 260 + (row % 2) * 60
            mood = "laugh" if (idx * 5) % 12 < nlaugh else "calm"
            schoolgirl(cr, x, yg, s, face=1 if (c + row) % 2 else -1, mood=mood, t=t, seed=idx, dress=DRESSES[idx % 4]); idx += 1
    cnt = int(round(k * 95))
    ov.append((tl(f"{cnt} OF 159 GIRLS", 120, Y, stroke=12), 540, 230, pop(u), 1))
    ov.append((tl("CAUGHT IT", 96, WH, stroke=10), 540, 360, appear(t, T(3, "caught") - 0.2), 1))

def s4(cr, t, u, ov):
    classroom(cr, W, H, 1500)
    schoolgirl(cr, 330, 1880, 1.25, face=1, mood="laugh", t=t, seed=2)
    k = min(1.0, max(0.0, (t - T(4, "Some lasted") + 0.2) / 1.4))
    day = 1 + int(k * 15)
    cr.save(); cr.translate(800, 1180); cr.rotate(0.06)
    rrect(cr, -170, -190, 340, 380, 20); outline_fill(cr, (250, 250, 245), 7)
    rrect(cr, -170, -190, 340, 110, 20); outline_fill(cr, (200, 40, 40), 7)
    cr.restore()
    ov.append((tl("DAY", 60, WH, stroke=6), 800, 1060, 1, 1))
    ov.append((tl(str(day), 190, (40, 40, 40), stroke=0), 800, 1240, 1.0 + (0.1 if k < 1 else 0.0) * math.sin(t * 30), 1))
    ov.append((tl("ATTACKS LASTED", 104, WH, stroke=10), 540, 220, pop(u), 1))
    ov.append((tl("UP TO 16 DAYS", 120, Y, stroke=12), 540, 350, appear(t, T(4, "Some lasted") - 0.2), 1))

def s5(cr, t, u, ov):
    classroom(cr, W, H, 1500)
    girls_row(cr, t, (150, 930), 1900, 0.95)
    teacher(cr, 540, 1860, 1.2, t=t)
    tn = T(5, "Not")
    ov.append((tl("THE TEACHERS?", 120, WH, stroke=12), 540, 220, pop(u), 1))
    if t > tn - 0.2:
        ov.append((tl("NOT ONE CAUGHT IT", 110, Y, stroke=11), 540, 350, appear(t, tn - 0.2), 1))
        nosign(cr, 540, 960, 150 * appear(t, tn - 0.2, 0.25), 0.9)
        haha(cr, 540, 960, 0.8 * appear(t, tn - 0.2, 0.25), a=0.9)

def s6(cr, t, u, ov):
    lake_school(cr, W, H, 1200, t, closed=appear(t, ST[6] + 0.3, 0.3))
    k = max(0.0, t - T(6, "sent"))
    for j in range(3):
        schoolgirl(cr, 420 + j * 120 - k * 160 * (1 + j * 0.2), 1760 + j * 40 + min(k, 3) * 30, 0.75, face=-1, mood="calm", t=t, seed=j, dress=DRESSES[j])
    ov.append((tl("BUT THE STRANGEST PART...", 92, WH, stroke=10), 540, 220, pop(u), 1))
    ov.append((tl("THEY SENT THE GIRLS HOME", 88, Y, stroke=10), 540, 345, appear(t, T(6, "sent") - 0.2), 1))
    fpill(cr, ov, t, ST[6] + 0.6)

def s7(cr, t, u, ov):
    village(cr, W, H, 1250, t)
    tv = T(7, "village")
    k = min(1.0, max(0.0, (t - tv + 0.3) / 1.6))
    spots = [(140, 1700, 0.8), (380, 1660, 0.7), (640, 1690, 0.78), (900, 1650, 0.72), (260, 1900, 0.95), (540, 1930, 1.0), (820, 1910, 0.95)]
    for j, (x, y, s) in enumerate(spots):
        mood = "laugh" if (j == 5 or j / len(spots) < k) else "calm"
        schoolgirl(cr, x, y, s, face=1 if j % 2 else -1, mood=mood, t=t, seed=j, dress=[(200, 90, 60), (90, 150, 80), (230, 180, 60), (150, 80, 140)][j % 4] if j != 5 else UNIF)
    if t > tv: bubbles(cr, t, tv, [(200, 1050, -0.2), (820, 1000, 0.2), (520, 1120, 0.1)], 0.3)
    cnt = int(round(k * 217))
    ov.append((tl("IT WENT WITH THEM", 104, WH, stroke=10), 540, 220, pop(u), 1))
    if t > tv - 0.3: ov.append((tl(f"{cnt} VILLAGERS", 120, Y, stroke=12), 540, 350, appear(t, tv - 0.3), 1))

def s8(cr, t, u, ov):
    classroom(cr, W, H, 1500)
    tc = T(8, "Crying"); tf = T(8, "fainting")
    schoolgirl(cr, 150, 1880, 1.0, face=1, mood="cry", t=t, seed=1)
    fk = min(1.0, max(0.0, (t - tf) / 0.5))
    schoolgirl(cr, 310 + 40 * fk, 1890 - 330 * fk, 0.95, face=1, mood="calm" if fk < 0.5 else "faint", t=t, seed=2, faint=fk)
    ov.append((tl("NOT JUST LAUGHING", 108, WH, stroke=11), 540, 220, pop(u), 1))
    items = [("CRYING", "Crying"), ("FAINTING", "fainting"), ("RASHES", "rashes"), ("TROUBLE BREATHING", "breathing")]
    for j, (lab, w) in enumerate(items):
        tw = T(8, w) - 0.15
        if t > tw: ov.append((tl(lab, 86, RD if j % 2 else Y, stroke=9), 540, 350 + j * 105, appear(t, tw), 1))

def s9(cr, t, u, ov):
    clinic(cr, W, H, 1500)
    table(cr, 700, 1720, 1.0)
    microscope(cr, 720, 1470, 1.1)
    doctor(cr, 300, 1880, 1.1, face=1, grin=0.0, sweat=1.0 if t > T(9, "nothing") - 0.3 else 0.0)
    tn = T(9, "They found")
    ov.append((tl("NO VIRUS. NO POISON.", 104, WH, stroke=11), 540, 220, pop(u), 1))
    if t > tn - 0.2:
        ov.append((tl("NOTHING", 150, RD, stroke=13), 540, 365, appear(t, tn - 0.2), 1))
        s_ = appear(t, tn - 0.2, 0.2)
        cr.save(); cr.translate(720, 1250); cr.scale(s_, s_)
        for lw, col in ((44, (0.1, 0.05, 0.05)), (26, (0.95, 0.2, 0.2))):
            cr.set_source_rgb(*col); cr.set_line_width(lw); cr.set_line_cap(1)
            cr.move_to(-200, -200); cr.line_to(200, 200); cr.move_to(200, -200); cr.line_to(-200, 200); cr.stroke()
        cr.restore()

def s10(cr, t, u, ov):
    k = min(1.0, max(0.0, (t - ST[10]) / (DURS[10] - 0.4)))
    lake_map(cr, W, H, t, rings=k, xs=int(k * 14))
    ov.append((tl(f"{int(k * 14)} SCHOOLS CLOSED", 112, WH, stroke=11), 540, 220, pop(u), 1))
    tth = T(10, "thousand")
    if t > tth - 0.3: ov.append((tl("~1,000 PEOPLE HIT", 100, Y, stroke=10), 540, 350, appear(t, tth - 0.3), 1))

def s11(cr, t, u, ov):
    classroom(cr, W, H, 1500, board_txt=False)
    xs = (180, 540, 900)
    ts = T(11, "stress")
    for j, x in enumerate(xs):
        on = t > ts + j * 0.35
        schoolgirl(cr, x, 1880 + (j % 2) * 20, 0.95, face=1 if j % 2 else -1, mood="sweat" if on else "calm", t=t, seed=j, dress=DRESSES[j])
    for j in range(2):
        a0 = ts + j * 0.35
        if t > a0: zigzag(cr, xs[j] + 60, 1340, xs[j + 1] - 60, 1340, appear(t, a0, 0.2) > 0.5, t)
    for j, x in enumerate(xs):
        if t > ts + j * 0.35: zigzag(cr, x - 40, 1210, x + 40, 1130, 1.0, t)
    ov.append((tl("MASS PSYCHOGENIC", 118, WH, stroke=12), 540, 220, pop(u), 1))
    ov.append((tl("ILLNESS", 118, WH, stroke=12), 540, 345, pop(u - 0.15), 1))
    if t > ts - 0.2: ov.append((tl("STRESS THAT SPREADS", 88, Y, stroke=9), 540, 465, appear(t, ts - 0.2), 1))

def s12(cr, t, u, ov):
    lake_school(cr, W, H, 1200, t)
    tz_flag(cr, 170, 640, 0.95, t)
    tp = T(12, "pressure")
    books(cr, 760, 1880, 1.2, n=int(min(8, 2 + max(0, t - ST[12]) * 3)))
    schoolgirl(cr, 480, 1900, 1.05, face=1, mood="sweat" if t > tp - 0.4 else "worry", t=t, seed=3)
    ov.append((tl("JUST WON INDEPENDENCE", 98, WH, stroke=10), 540, 220, pop(u), 1))
    if t > tp - 0.3: ov.append((tl("HUGE PRESSURE", 120, Y, stroke=12), 540, 350, appear(t, tp - 0.3), 1))

def s13(cr, t, u, ov):
    classroom(cr, W, H, 1500)
    girls_row(cr, t, (230, 540, 850), 1860, 1.0, mood="calm")
    cr.save(); cr.translate(540, 1000); cr.rotate(-0.05)
    rrect(cr, -170, -190, 340, 380, 20); outline_fill(cr, (250, 250, 245), 7)
    rrect(cr, -170, -190, 340, 110, 20); outline_fill(cr, (40, 120, 70), 7)
    cr.restore()
    ov.append((tl("MONTHS", 56, WH, stroke=6), 540, 880, 1, 1))
    k = min(1.0, max(0.0, (t - ST[13]) / 1.2))
    ov.append((tl(str(1 + int(k * 17)), 190, (40, 40, 40), stroke=0), 540, 1060, 1, 1))
    ov.append((tl("18 MONTHS LATER", 112, WH, stroke=11), 540, 220, pop(u), 1))
    ov.append((tl("IT FADED AWAY", 104, Y, stroke=10), 540, 345, appear(t, T(13, "fade") - 0.2), 1))

def s14(cr, t, u, ov):
    classroom(cr, W, H, 1500)
    girls_row(cr, t, (230, 540, 850), 1860, 1.0)
    bubbles(cr, t, ST[14] + 0.2, [(250, 1200, -0.2), (560, 1300, 0.1)], 0.3)
    ov.append((tl("IS LAUGHTER", 120, WH, stroke=12), 540, 220, pop(u), 1))
    ov.append((tl("CONTAGIOUS?", 140, Y, stroke=13), 540, 355, pop(u - 0.15), 1))
    tf = T(14, "Follow")
    if t > tf - 0.2:
        ov.append((tl("FOLLOW FOR MORE", 96, (255, 120, 150), stroke=10), 540, 490, appear(t, tf - 0.2), 1))
        fpill(cr, ov, t, tf - 0.2)

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]
CAM_STYLE = {0: "punch", 5: "shake", 6: "punch", 9: "shake", 11: "push"}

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
        put(img, tl(txt, 96, (255, 255, 255), stroke=9), 540, 1730, 1.0 + 0.12 * max(0, 1 - (t - ct) / 0.1))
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
        a, sr = sf.read(f"l{k}.wav", dtype="float32")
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
    def giggle(at, g=0.3, n=5, f0=520):
        for j in range(n):
            x = tt(0.11); f = f0 * (1 + 0.08 * ((j * 7) % 3)) * (1 - 0.04 * j)
            add(fx, (np.sin(2*np.pi*f*x) + 0.4*np.sin(4*np.pi*f*x)) * np.sin(np.pi * x / 0.11) * 0.5, at + j * 0.13, g)
    def stamp(at, g=0.6):
        x = tt(0.3); add(fx, (rng.normal(0, 1, len(x)) * np.exp(-x * 25) * 0.6 + np.sin(2*np.pi*110*x) * np.exp(-x * 12)), at, g)
    def tick(at, g=0.25):
        x = tt(0.05); add(fx, np.sin(2*np.pi*1800*x) * np.exp(-x * 80), at, g)
    for j in range(5): giggle(0.1 + j * 0.22, 0.25, 4, 480 + j * 60)
    stamp(1.0, 0.7)
    for j in range(3): giggle(ST[1] + 0.3 + j * 0.3, 0.22)
    for j in range(12): tick(ST[3] + 0.3 + j * (DURS[3] - 0.6) / 12)
    for j in range(15): tick(T(4, "Some lasted") - 0.2 + j * 0.093, 0.2)
    add(fx, boom(), T(5, "Not") - 0.2, 0.6)
    stamp(ST[6] + 0.3, 0.6)
    for j in range(3): giggle(T(7, "village") + j * 0.3, 0.22, 5, 400)
    add(fx, boom(), T(8, "fainting"), 0.4)
    add(fx, boom(), T(9, "They found") - 0.2, 0.7)
    for j in range(14): tick(ST[10] + j * (DURS[10] - 0.4) / 14, 0.3)
    x = tt(0.4); zap = rng.normal(0, 1, len(x)) * np.exp(-x * 8) * np.sin(2*np.pi*60*x)
    for j in range(3): add(fx, zap, T(11, "stress") + j * 0.35, 0.25)
    for j in range(2): giggle(ST[14] + 0.2 + j * 0.3, 0.2)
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
    duck = 1 - 0.5 * np.clip(env / 0.05, 0, 1)
    mix = vo * 1.0 + fx * 0.8 + mu * 0.55 * duck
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
