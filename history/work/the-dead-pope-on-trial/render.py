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
from draw13 import gavel
from draw15 import scroll, banned_stamp
from draw11 import graveyard
from draw21 import *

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

GAP_AFTER = [0.4] + [0.65] * 13 + [0.0]
ST = []; t = 0.0
for d, g in zip(DURS, GAP_AFTER): ST.append(t); t += d + g
END = ST[-1] + DURS[-1] + 2.0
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

def fpill(cr, ov, t, tf):
    if t > tf:
        cr.save(); cr.translate(860, 760); s_ = appear(t, tf, 0.3); cr.scale(s_, s_); cr.rotate(0.12)
        rrect(cr, -150, -55, 300, 110, 28); outline_fill(cr, (235, 40, 80), 6); cr.restore()
        ov.append((tl("+ FOLLOW", 70, WH, stroke=6), 860, 760, appear(t, tf, 0.3), 1))

def trial_set(cr, t, cx=560, cs=1.05, slump=0.0, fingers=3, robes=True, dark=0.0, jaw=0.0):
    basilica(cr, W, H, 1600, t, dark=dark)
    throne(cr, cx, 1600, cs * 0.95)
    corpse_pope(cr, cx, 1600, cs, t=t, slump=slump, fingers=fingers, robes=robes, jaw=jaw)

def s0(cr, t, u, ov):
    trial_set(cr, t, cx=600, cs=1.0, jaw=0.5 + 0.5 * math.sin(t * 3))
    pope(cr, 190, 1900, 0.95, face=1, t=t, point=1.0, yell=1.0)
    if t > 0.9:
        deacon(cr, 960, 1900, 0.8, face=-1, t=t)
        gavel(cr, 880, 1250, 0.9 * appear(t, 0.9, 0.2), ang=-0.6 + 0.3 * math.sin(t * 9))
    ov.append((tl("A POPE PUT A", 110, WH, stroke=11), 540, 210, 1, 1))
    ov.append((tl("CORPSE ON TRIAL", 140, Y, stroke=13), 540, 345, 1.0 + 0.04 * math.sin(t * 6), 1))
    if t > 0.9: ov.append((tl("(A REAL ONE)", 78, RD, stroke=8), 540, 470, appear(t, 0.9), 1))

def s1(cr, t, u, ov):
    graveyard(cr, W, H, 1250, t)
    rgb(cr, (60, 42, 28)); cr.rectangle(-400, 1330, W + 800, 1000); cr.fill()
    wood_coffin(cr, 540, 1640, 0.95, open_=0.0, rot=1.5708)
    ov.append((tl("POPE FORMOSUS", 120, WH, stroke=11), 540, 220, pop(u, 0.25), 1))
    tn = T(1, "nine")
    if t > tn - 0.3: ov.append((tl("DEAD FOR 9 MONTHS", 100, Y, stroke=10), 540, 350, appear(t, tn - 0.3), 1))

def s2(cr, t, u, ov):
    graveyard(cr, W, H, 1250, t)
    rgb(cr, (60, 42, 28)); cr.rectangle(-400, 1330, W + 800, 1000); cr.fill()
    td = T(2, "dug")
    op = min(1.0, max(0.0, (t - td + 0.2) / 0.6))
    wood_coffin(cr, 640, 1650, 0.85, open_=op, rot=1.5708, corpse=True)
    pope(cr, 230, 1900, 0.95, t=t, point=1.0, yell=0.6)
    ov.append((tl("POPE STEPHEN VI", 110, WH, stroke=11), 540, 220, pop(u, 0.25), 1))
    if t > td - 0.3: ov.append((tl("DUG HIM UP", 130, Y, stroke=12), 540, 350, appear(t, td - 0.3), 1))

def s3(cr, t, u, ov):
    basilica(cr, W, H, 1600, t)
    throne(cr, 540, 1600, 1.05 * 0.95)
    tp = T(3, "propped")
    corpse_pope(cr, 540, 1600, 1.05, t=t, slump=0.6 * max(0, 1 - (t - tp) * 2) if t > tp else 0.6, hat=t > ST[3] + 0.4)
    ov.append((tl("DRESSED IN PAPAL ROBES", 92, WH, stroke=10), 540, 220, pop(u, 0.25), 1))
    if t > tp - 0.3: ov.append((tl("PROPPED ON A THRONE", 100, Y, stroke=10), 540, 345, appear(t, tp - 0.3), 1))

def s4(cr, t, u, ov):
    trial_set(cr, t, cx=720, cs=1.0, slump=0.2)
    pope(cr, 300, 1950, 1.15, t=t, point=1.0, yell=1.0)
    ov.append((tl("HE SCREAMED", 120, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("AT THE CORPSE", 120, RD, stroke=11), 540, 345, pop(u - 0.2, 0.25), 1))

def s5(cr, t, u, ov):
    trial_set(cr, t, cx=330, cs=0.9, slump=0.3)
    deacon(cr, 800, 1920, 1.15, face=-1, t=t, talk=1.0 if t > T(5, "answer") else 0.0)
    ov.append((tl("A YOUNG DEACON", 110, WH, stroke=11), 540, 220, pop(u, 0.25), 1))
    ta = T(5, "answer")
    if t > ta - 0.3: ov.append((tl("ANSWERED FOR HIM", 104, Y, stroke=10), 540, 350, appear(t, ta - 0.3), 1))

def s6(cr, t, u, ov):
    basilica(cr, W, H, 1600, t)
    for k, (x, c) in enumerate(((120, (150, 40, 120)), (330, (120, 30, 40)), (750, (150, 40, 120)), (960, (120, 30, 40)))):
        bishop(cr, x, 1950, 0.75, face=1 if x < 540 else -1, col=c, t=t, phase=k, shock=1.0 if t > T(6, "broke") else 0.0)
    scroll(cr, 540, 1250, 1.1 * appear(t, ST[6] + 0.1, 0.3), lines=5)
    ov.append((tl("THE CHARGE:", 120, WH, stroke=11), 540, 220, pop(u, 0.25), 1))
    tb = T(6, "broke")
    if t > tb - 0.3: ov.append((tl("BROKE CHURCH LAW", 110, Y, stroke=11), 540, 350, appear(t, tb - 0.3), 1))
    tp = T(6, "Bishop")
    if t > tp - 0.3: ov.append((tl("TO BECOME POPE", 80, WH, stroke=9), 540, 470, appear(t, tp - 0.3), 1))

def s7(cr, t, u, ov):
    trial_set(cr, t, cx=540, cs=1.1, slump=0.4, dark=0.45)
    glow(cr, 540, 1100, 500, 0.35, col=(1, 0.3, 0.3))
    ov.append((tl("BUT THE STRANGEST PART", 92, WH, stroke=10), 540, 220, pop(u, 0.25), 1))
    ts = T(7, "sentence")
    if t > ts - 0.3: ov.append((tl("WAS THE SENTENCE", 120, RD, stroke=12), 540, 350, appear(t, ts - 0.3), 1))
    fpill(cr, ov, t, ST[7] + 0.6)

def s8(cr, t, u, ov):
    trial_set(cr, t, cx=540, cs=1.0, slump=0.5)
    tg = T(8, "lost")
    if t > tg - 0.2:
        banned_stamp(cr, 540, 1150, 1.1 * appear(t, tg - 0.2, 0.2), rot=-0.2, txt="GUILTY")
    gavel(cr, 900, 1300, 1.0, ang=-0.9 + (0.8 if abs(t - tg) < 0.15 else 0))
    ov.append((tl("THE CORPSE LOST", 120, WH, stroke=11), 540, 220, pop(u, 0.25), 1))
    tc = T(8, "cancelled")
    if t > tc - 0.3: ov.append((tl("EVERYTHING CANCELLED", 96, Y, stroke=10), 540, 350, appear(t, tc - 0.3), 1))

def s9(cr, t, u, ov):
    tr = T(9, "ripped")
    tc = T(9, "cut")
    if t < tc - 0.3:
        basilica(cr, W, H, 1600, t)
        throne(cr, 540, 1600, 0.95)
        rob = t < tr + 0.4
        corpse_pope(cr, 540, 1600, 1.0, t=t, slump=0.6, robes=rob, hat=rob)
        ov.append((tl("STRIPPED OF HIS ROBES", 96, WH, stroke=10), 540, 220, appear(t, tr - 0.2), 1))
    else:
        rgb(cr, (35, 30, 35)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
        glow(cr, 540, 1050, 600, 0.5, col=(1, 0.95, 0.8))
        k = min(1.0, max(0.0, (t - tc) / 0.9))
        bless_hand(cr, 540, 1150, 1.5, cut=k)
        ov.append((tl("THE 3 BLESSING FINGERS", 92, WH, stroke=10), 540, 220, appear(t, tc - 0.3), 1))
        ov.append((tl("CUT OFF", 150, RD, stroke=13), 540, 360, appear(t, tc), 1))

def s10(cr, t, u, ov):
    tt_ = T(10, "threw")
    if t < tt_ - 0.4:
        graveyard(cr, W, H, 1250, t)
        rgb(cr, (60, 42, 28)); cr.rectangle(-400, 1330, W + 800, 1000); cr.fill()
        pauper_grave(cr, 480, 1650, 1.1)
        ov.append((tl("A PAUPER'S GRAVE", 110, WH, stroke=11), 540, 220, pop(u, 0.25), 1))
        tdg = T(10, "dug")
        if t > tdg - 0.3: ov.append((tl("THEN DUG UP AGAIN", 96, Y, stroke=10), 540, 350, appear(t, tdg - 0.3), 1))
    else:
        tiber(cr, W, H, 1050, t)
        k = (t - tt_ + 0.4) / 0.8
        if k < 1: body_bundle(cr, 540 + 60 * k, 500 + 900 * k * k, 0.8, rot=1.2 + k * 2.5)
        splash(cr, 600, 1400, 1.3, (t - tt_ - 0.4) / 1.0)
        ov.append((tl("THROWN IN THE", 100, WH, stroke=10), 540, 220, appear(t, tt_ - 0.4), 1))
        ov.append((tl("TIBER RIVER", 140, (120, 210, 255), stroke=13), 540, 350, appear(t, tt_ - 0.2), 1))

def s11(cr, t, u, ov):
    tr = T(11, "Rome")
    if t < tr - 0.2:
        q = (t - ST[11])
        jx = 18 * math.sin(t * 60) if q > 0.5 else 0
        cr.save(); cr.translate(jx, 0)
        trial_set(cr, t, cx=540, cs=0.95, slump=0.5)
        cracks(cr, W, H, min(1.0, max(0.0, (q - 0.5) / 1.5)))
        debris(cr, W, t, ST[11] + 0.6, 12)
        cr.restore()
        ov.append((tl("AN EARTHQUAKE HIT", 104, WH, stroke=10), 540, 220, pop(u, 0.25), 1))
        ov.append((tl("MID-TRIAL", 130, Y, stroke=12), 540, 350, pop(u - 0.2, 0.25), 1))
        ov.append((tl("(REPORTEDLY)", 66, WH, stroke=7), 540, 465, pop(u - 0.4, 0.25), 1))
    else:
        basilica(cr, W, H, 1600, t)
        pope(cr, 540, 1500, 0.8, t=t, shock=1.0)
        mob(cr, W, 1980, t, n=6, s=0.95)
        ov.append((tl("ROME TURNED", 120, WH, stroke=11), 540, 220, appear(t, tr - 0.2), 1))
        ov.append((tl("ON STEPHEN", 130, RD, stroke=12), 540, 350, appear(t, tr), 1))

def s12(cr, t, u, ov):
    cell(cr, W, H, t)
    pope(cr, 420, 1800, 1.1, t=t, sad=1.0, chains=True)
    bars_front(cr, W, H)
    ov.append((tl("STEPHEN WAS JAILED", 104, WH, stroke=10), 540, 220, pop(u, 0.25), 1))
    ts = T(12, "strangled")
    if t > ts - 0.3: ov.append((tl("AND KILLED IN HIS CELL", 92, RD, stroke=10), 540, 350, appear(t, ts - 0.3), 1))

def s13(cr, t, u, ov):
    st_peters(cr, W, H, 1300, t)
    wood_coffin(cr, 540, 1640, 0.75, rot=1.5708)
    glow(cr, 540, 1640, 380, 0.4 + 0.1 * math.sin(t * 4), col=(1, 0.9, 0.5))
    tb = T(13, "banned")
    ov.append((tl("REBURIED IN", 100, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("ST. PETER'S", 130, Y, stroke=12), 540, 335, pop(u - 0.15, 0.25), 1))
    if t > tb - 0.3:
        ov.append((tl("TRIALS OF THE DEAD: BANNED", 76, RD, stroke=9, maxw=1020), 540, 460, appear(t, tb - 0.3), 1))

def s14(cr, t, u, ov):
    trial_set(cr, t, cx=300, cs=0.85, slump=0.3)
    deacon(cr, 760, 1950, 1.25, face=-1, t=t)
    qmark(cr, 900, 1000, 1.2 * appear(t, ST[14] + 0.3, 0.3))
    ov.append((tl("IF YOU WERE THE DEACON", 92, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("WHAT WOULD YOU SAY?", 100, Y, stroke=10), 540, 340, pop(u - 0.15, 0.25), 1))
    tf = T(14, "Follow")
    if t > tf - 0.2: ov.append((tl("FOLLOW FOR MORE", 96, (255, 120, 150), stroke=10), 540, 480, appear(t, tf - 0.2), 1))

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]
CAM_STYLE = {0: "shake", 4: "shake", 7: "punch", 8: "shake", 9: "push", 11: "shake"}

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
    def knock(at, g=0.7):
        x = tt(0.18); add(fx, (np.sin(2*np.pi*180*x) + rng.normal(0, 0.6, len(x))) * np.exp(-x * 35), at, g)
    add(fx, boom(), 0.05, 0.8)
    knock(0.95); knock(1.25)
    add(fx, clang(), T(2, "dug"), 0.5)
    add(fx, boom(), ST[4], 0.5)
    add(fx, ching, T(5, "answer"), 0.4)
    add(fx, boom(), T(6, "broke"), 0.5)
    add(fx, boom(), ST[7] + 0.1, 0.6); add(fx, ching, ST[7] + 0.6, 0.6)
    knock(T(8, "lost") - 0.05, 0.9); add(fx, boom(), T(8, "lost"), 0.6)
    add(fx, clang(), T(9, "cut"), 0.6)
    add(fx, clang(), T(10, "dug"), 0.4)
    x = tt(0.8); spl = rng.normal(0, 1, len(x)) * np.exp(-x * 5) * 0.5
    add(fx, spl, T(10, "threw") + 0.4, 0.8)
    x = tt(2.0); rum = np.convolve(rng.normal(0, 1, len(x)), np.ones(200) / 200, "same") * 6 * np.sin(np.pi * x / 2.0)
    add(fx, rum, ST[11] + 0.5, 0.9); add(fx, boom(), ST[11] + 0.6, 0.6)
    add(fx, clang(), ST[12] + 0.1, 0.7)
    add(fx, ching, T(13, "Saint"), 0.5); add(fx, boom(), T(13, "banned"), 0.5)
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
