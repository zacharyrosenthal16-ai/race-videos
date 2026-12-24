import sys, os, math, json, random, subprocess, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
from PIL import Image, ImageDraw
from textkit import text_layer, put, ANTON, ARCHIVO
from draw import *
from draw3 import mp
from draw10 import money, bill
from draw11 import mansion, glow, newspaper
from draw12 import letter, table
from draw14 import spy
from draw16 import old_major
from draw17 import *

W, H, FPS = 1080, 1920, 30
HOR = 1150
VO = json.load(open("vo.json")); LINES = list(VO["text"]); DURS = list(VO["dur"])
PLATFORM = os.environ.get("PLATFORM", "tiktok")  # "youtube" -> Subscribe wording + voice
AUD = [f"l{k}.wav" for k in range(len(LINES))]
SPLIT = {}  # line -> (char index where the beat happens, seconds before it, pause)
if os.path.exists("extra.json"):
    EX = json.load(open("extra.json"))
    a, sr = sf.read("p13a.wav", dtype="float32"); b, _ = sf.read("p13b.wav", dtype="float32")
    sf.write("l13x.wav", np.concatenate([a, np.zeros(int(0.5 * sr), np.float32), b]), sr)
    AUD[13] = "l13x.wav"; DURS[13] = round(EX["p13a"] + 0.5 + EX["p13b"] + 0.05, 3)
    SPLIT[13] = (LINES[13].find("apprentice"), EX["p13a"], 0.5)
    if PLATFORM == "youtube":
        LINES[14] = "Would you have fallen for his pitch? Subscribe for more history they didn't teach you."
        AUD[14] = "yt14.wav"; DURS[14] = round(EX["yt14"] + 0.05, 3)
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
HOR = 1500

def flying_bills(cr, t, t0, n=10, seed=4):
    rnd = random.Random(seed)
    for k in range(n):
        at = t0 + k * 0.12
        if t > at:
            kk = t - at
            bill(cr, rnd.uniform(80, 1000) + 60 * math.sin(kk * 3 + k), -100 + kk * rnd.uniform(380, 600), 0.9, kk * rnd.uniform(-2, 2))

def s0(cr, t, u, ov):
    paris(cr, W, H, HOR, t)
    eiffel(cr, 560, HOR + 20, 1.0, rust=0.6)
    sold_sign(cr, 560, 1050 + 10 * math.sin(t * 5), 1.0, rot=0.12 * math.sin(t * 4))
    conman(cr, 860, 1880, 0.9, face=-1, wave=1.0 if t < 1.6 else 0.0, point=0.0 if t < 1.6 else 0.9, t=t)
    flying_bills(cr, t, 0.9, 12)
    ov.append((tl("HE SOLD THE", 110, WH, stroke=11), 540, 210, 1, 1))
    ov.append((tl("EIFFEL TOWER", 150, Y, stroke=13), 540, 345, 1.0 + 0.04 * math.sin(t * 6), 1))
    ov.append((tl("FOR SCRAP", 96, RD, stroke=10), 540, 475, appear(t, 0.9), 1))

def s1(cr, t, u, ov):
    paris(cr, W, H, HOR, t)
    eiffel(cr, 300, HOR + 20, 0.85, rust=1.0)
    conman(cr, 760, 1880, 1.15, face=-1, smirk=1.0, point=0.6 if t > T(1, "rusting") - 0.3 else 0.0, t=t)
    newspaper(cr, 500, 1300, 0.5 * appear(t, ST[1] + 0.3), rot=0.12)
    ov.append((tl("VICTOR LUSTIG", 130, Y, stroke=12), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("THE TOWER WAS RUSTING", 84, WH, stroke=9), 540, 340, appear(t, T(1, "repairs") - 0.3), 1))

def s2(cr, t, u, ov):
    hotel(cr, W, H, 1550, t)
    conman(cr, 300, 1850, 1.1, smirk=1.0, point=0.8, t=t)
    for k in range(5):
        at = ST[2] + 0.5 + k * 0.35
        if t > at:
            kk = t - at
            letter(cr, 380 + kk * 520 + k * 40, 1250 - kk * 260 + k * 60, 0.7, rot=kk * 1.5)
    ov.append((tl("FAKE GOVERNMENT LETTERS", 84, WH, stroke=9), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("A LUXURY HOTEL", 120, Y, stroke=11), 540, 340, appear(t, T(2, "luxury") - 0.3), 1))

def s3(cr, t, u, ov):
    hotel(cr, W, H, 1550, t)
    for k, (x, c) in enumerate(((620, (110, 95, 80)), (800, (80, 90, 110)), (980, (120, 70, 60)))):
        spy(cr, x, 1850 + (k % 2) * 30, 0.8, face=-1, coat=c, shock=1.0 if t > T(3, "tear") - 0.2 else 0.0)
    conman(cr, 270, 1850, 1.1, smirk=1.0, point=0.4, t=t)
    ov.append((tl("TOP SECRET:", 110, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("THE TOWER COMES DOWN", 96, RD, stroke=10), 540, 340, appear(t, T(3, "tear") - 0.3), 1))

def s4(cr, t, u, ov):
    paris(cr, W, H, HOR, t)
    eiffel(cr, 540, HOR + 20, 0.95, rust=0.8, tilt=0.03 * math.sin(t * 2))
    girders(cr, 540, 1880, 1.6 * appear(t, ST[4] + 0.2, 0.35), n=10)
    ov.append((tl("7,000 TONS OF IRON", 120, Y, stroke=11), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("TO THE HIGHEST BIDDER", 86, WH, stroke=9), 540, 340, appear(t, T(4, "highest") - 0.3), 1))

def s5(cr, t, u, ov):
    hotel(cr, W, H, 1550, t)
    tb = T(5, "bribe")
    old_major(cr, 760, 1850, 1.1, face=-1, point=0.8 if t > tb - 0.5 else 0.2, suit=(110, 90, 70))
    conman(cr, 290, 1850, 1.1, smirk=1.0, point=0.7 if t > tb - 0.3 else 0.0, t=t)
    if t > tb - 0.5:
        k = min(1.0, (t - tb + 0.5) / 0.6)
        envelope(cr, 640 - 220 * k, 1430 - 60 * math.sin(k * math.pi), 0.8, rot=-0.2 * k)
    ov.append((tl("ANDRE POISSON", 120, Y, stroke=11), 540, 210, pop(u, 0.25), 1))
    if t > tb - 0.3: ov.append((tl("EVEN PAID A BRIBE", 100, WH, stroke=10), 540, 340, appear(t, tb - 0.3), 1))

def s6(cr, t, u, ov):
    rgb(cr, (25, 22, 35)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    glow(cr, 540, 1300, 650, 0.45, col=(1, 0.8, 0.4))
    conman(cr, 540, 1900, 1.45, smirk=1.0, t=t)
    ov.append((tl("BUT THE CRAZIEST PART", 96, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("WAS WHAT CAME NEXT", 104, Y, stroke=11), 540, 340, appear(t, T(6, "next") - 0.6), 1))
    tf = ST[6] + 1.0
    if t > tf:
        cr.save(); cr.translate(800 if PLATFORM == "youtube" else 860, 760); s_ = appear(t, tf, 0.3); cr.scale(s_, s_); cr.rotate(0.12)
        pw = 210 if PLATFORM == "youtube" else 150
        rrect(cr, -pw, -55, 2 * pw, 110, 28); outline_fill(cr, (235, 40, 80), 6); cr.restore()
        ov.append((tl("+ SUBSCRIBE" if PLATFORM == "youtube" else "+ FOLLOW", 70, WH, stroke=6), 860 if PLATFORM != "youtube" else 800, 760, appear(t, tf, 0.3), 1))

def s7(cr, t, u, ov):
    ta = T(7, "came back")
    if t < ta - 0.2:
        hotel(cr, W, H, 1550, t)
        old_major(cr, 540, 1850, 1.35, suit=(110, 90, 70))
        ov.append((tl("TOO EMBARRASSED", 120, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
        ov.append((tl("TO CALL THE POLICE", 96, Y, stroke=10), 540, 340, appear(t, T(7, "police") - 0.3), 1))
    else:
        paris(cr, W, H, HOR, t)
        eiffel(cr, 560, HOR + 20, 1.0, rust=0.6)
        sold_sign(cr, 560, 1050, appear(t, T(7, "sell") - 0.2, 0.3), rot=-0.1, txt="AGAIN!")
        conman(cr, 860, 1880, 0.9, face=-1, wave=1.0, t=t)
        ov.append((tl("HE CAME BACK", 120, WH, stroke=11), 540, 210, appear(t, ta - 0.2), 1))
        ov.append((tl("TO SELL IT AGAIN", 110, Y, stroke=11), 540, 340, appear(t, T(7, "sell") - 0.2), 1))

def s8(cr, t, u, ov):
    ts = T(8, "fled")
    if t < ts - 0.2:
        hotel(cr, W, H, 1550, t)
        spy(cr, 760, 1850, 1.1, face=-1, coat=(80, 90, 110), point=0.9)
        conman(cr, 290, 1850, 1.1, shock=1.0, t=t)
        ov.append((tl("A DEALER GOT SUSPICIOUS", 90, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    else:
        sky(cr, W, H, 1300, top=(120, 175, 225)); cloud(cr, 200 + t * 10, 400, 1.0)
        sea(cr, W, H, 1300, t)
        liner(cr, 520 + (t - ts) * 50, 1450, 1.05, t)
        ov.append((tl("HE FLED TO AMERICA", 110, Y, stroke=11), 540, 210, appear(t, ts - 0.2), 1))

def s9(cr, t, u, ov):
    mansion(cr, W, H, 1500)
    table(cr, 540, 1750, 1.2)
    tw = T(9, "two")
    money_box(cr, 540, 1380, 1.2, t, out=min(1, max(0, (t - tw + 0.4) / 0.5)) if t > tw - 0.4 else 0.0, crank=t * 4)
    spy(cr, 930, 1880, 0.85, face=-1, coat=(60, 80, 60), shock=1.0 if t > tw - 0.3 else 0.0)
    ov.append((tl("THE \u201cMONEY PRINTING\u201d BOX", 86, WH, stroke=9), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("$100 IN, $200 OUT", 110, Y, stroke=11), 540, 340, appear(t, tw - 0.4), 1))
    if t > T(9, "thousands") - 0.2: ov.append((tl("(IT WAS FAKE)", 70, RD, stroke=8), 540, 460, appear(t, T(9, "thousands") - 0.2), 1))

def s10(cr, t, u, ov):
    mansion(cr, W, H, 1500, tint=0.3)
    tb = T(10, "handed")
    spy(cr, 760, 1880, 1.15, face=-1, coat=(45, 45, 55), point=0.6)
    cr.set_source_rgb(0.95, 0.5, 0.2); cr.arc(760 - 1.15 * 48, 1880 - 1.15 * 488, 8, 0, 2 * math.pi); cr.fill()  # cigar tip
    conman(cr, 290, 1880, 1.1, smirk=1.0, point=0.8 if t > tb - 0.3 else 0.0, t=t)
    if t > tb - 0.3:
        k = min(1.0, (t - tb + 0.3) / 0.6); money(cr, 380 + 260 * k, 1600 - 80 * math.sin(k * math.pi), 0.9)
    else:
        money(cr, 380, 1600, 0.9)
    ov.append((tl("BORROWED $50,000", 116, Y, stroke=11), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("FROM AL CAPONE", 104, WH, stroke=10), 540, 340, appear(t, T(10, "Capone") - 0.3), 1))
    if t > tb - 0.2: ov.append((tl("THEN GAVE IT ALL BACK", 74, RD, stroke=8), 540, 460, appear(t, tb - 0.2), 1))

def s11(cr, t, u, ov):
    mansion(cr, W, H, 1500, tint=0.3)
    spy(cr, 760, 1880, 1.15, face=-1, coat=(45, 45, 55), point=0.8)
    conman(cr, 290, 1880, 1.1, smirk=1.0, wave=0.6, t=t)
    flying_bills(cr, t, T(11, "five") - 0.2, 14, seed=9)
    ov.append((tl("CAPONE PAID HIM", 110, WH, stroke=11), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("FOR HIS \u201cHONESTY\u201d", 104, Y, stroke=10), 540, 340, appear(t, T(11, "honesty") - 0.3), 1))
    if t > T(11, "five") - 0.2: ov.append((tl("$5,000", 120, (140, 230, 120), stroke=11), 540, 470, appear(t, T(11, "five") - 0.2), 1))

def s12(cr, t, u, ov):
    jail(cr, W, H, 1750, t)
    sheet_rope(cr, 540, 720, 1650, t)
    k = min(1.0, max(0.0, (t - ST[12]) / max(1.0, DURS[12])))
    washer(cr, 520, 820 + 620 * k, 0.9, t)
    ov.append((tl("ESCAPED ON BEDSHEETS", 104, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("DISGUISED AS A WINDOW WASHER", 70, Y, stroke=8, maxw=1020), 540, 340, appear(t, T(12, "window") - 0.4), 1))

def s13(cr, t, u, ov):
    tc = T(13, "death")
    island(cr, W, H, 1350, t)
    if t > tc - 0.3:
        cr.set_source_rgba(0, 0, 0, 0.45); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
        ta = T(13, "apprentice"); certificate(cr, 540, 1080, 0.95 * appear(t, tc - 0.3, 0.3), rot=-0.05, stamp=appear(t, ta, 0.25) if t > ta else 0, job=appear(t, ta - 0.05, 0.2) if t > ta - 0.05 else 0)
        ov.append((tl("HIS LISTED JOB:", 100, WH, stroke=10), 540, 210, appear(t, tc - 0.3), 1))
        if t > T(13, "apprentice") - 0.05: ov.append((tl("\u201cAPPRENTICE SALESMAN\u201d", 92, Y, stroke=10), 540, 340, appear(t, T(13, "apprentice") - 0.05), 1))
    else:
        ov.append((tl("ALCATRAZ", 150, WH, stroke=13), 540, 230, pop(u, 0.25), 1))

def s14(cr, t, u, ov):
    paris(cr, W, H, HOR, t, dusk=0.4)
    eiffel(cr, 300, HOR + 20, 0.85, rust=0.3)
    conman(cr, 780, 1880, 1.15, face=-1, smirk=1.0, wave=0.7, t=t)
    ov.append((tl("WOULD YOU HAVE", 104, WH, stroke=10), 540, 210, pop(u, 0.25), 1))
    ov.append((tl("FALLEN FOR IT?", 124, Y, stroke=11), 540, 340, pop(u - 0.15, 0.25), 1))
    tf = T(14, "Subscribe" if PLATFORM == "youtube" else "Follow")
    if t > tf - 0.2: ov.append((tl("SUBSCRIBE FOR MORE" if PLATFORM == "youtube" else "FOLLOW FOR MORE", 96, (255, 120, 150), stroke=10), 540, 480, appear(t, tf - 0.2), 1))

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]
CAM_STYLE = {0: "punch", 6: "shake", 8: "panr", 12: "push", 13: "pull"}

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
    add(fx, ching, 0.9, 0.6)
    add(fx, clang(), ST[4] + 0.2, 0.7); add(fx, clang(), ST[4] + 0.45, 0.5)
    add(fx, ching, T(5, "bribe"), 0.6)
    add(fx, boom(), ST[6], 0.7)
    add(fx, boom(), T(7, "sell"), 0.5)
    add(fx, ching, T(9, "two"), 0.6)
    add(fx, boom(), T(10, "Capone"), 0.5); add(fx, ching, T(11, "five"), 0.7)
    add(fx, boom(), T(13, "apprentice"), 0.6)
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
