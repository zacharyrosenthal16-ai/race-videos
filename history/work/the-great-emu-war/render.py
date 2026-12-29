import sys, os, math, json, random, subprocess, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
from PIL import Image, ImageDraw
from textkit import text_layer, put, ANTON, ARCHIVO
from draw import *
from draw3 import mp
from draw12 import *
from draw11 import glow
from draw23 import end_card

W, H, FPS = 1080, 1920, 30
HOR = 1150
VO = json.load(open("vo.json")); LINES = VO["text"]; DURS = VO["dur"]
def scene_end(i): return ST[i + 1] if i + 1 < len(ST) else END
def word_t(i, word):
    txt = LINES[i]; k = txt.find(word)
    return ST[i] + (DURS[i] - 0.1) * k / len(txt)


GAP_AFTER = [0.35, 0.4, 0.4, 0.4, 0.4, 0.45, 0.4, 0.0]
ST = []; t = 0.1
for d, g in zip(DURS, GAP_AFTER): ST.append(t); t += d + g
TEND = ST[-1] + DURS[-1] + 0.5      # end card starts
END = TEND + 1.1
NF = int(END * FPS)
CAPS = LINES
CH = []
for i, txt in enumerate(CAPS):
    words = txt.split(); pos = 0; n = len(txt)
    for j in range(0, len(words), 3):
        chunk = " ".join(words[j:j + 3]); k = txt.find(words[j], pos); pos = k + len(chunk)
        CH.append((ST[i] + (DURS[i] - 0.1) * k / n, i, chunk.upper()))
def caption_at(t):
    if t >= TEND: return None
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
from draw2 import person
from draw15 import banned_stamp
from draw25 import *

YEL = (255, 215, 90); RED = (255, 90, 90)
SERIES = "WARS THAT MAKE NO SENSE #1"

def herd(cr, t, xs, y, s, speed=1.0, face=1, run=True, seed=1, peck=0.0, dx=0.0):
    rnd = random.Random(seed)
    for k, x in enumerate(xs):
        ph = t * (11 if run else 2) + rnd.uniform(0, 6)
        pk = peck * max(0, math.sin(t * 3 + k))
        emu(cr, x + dx, y + rnd.uniform(-20, 20), s * rnd.uniform(0.9, 1.1), phase=ph, speed=speed if run else 0.0, face=face, peck=pk, blink=(int(t * 3 + k) % 7 == 0))
        if run: dust(cr, x + dx - 60 * face * s, y, (t * 2 + k * 0.3) % 0.9, s, seed=k)

def s0(cr, t, u, ov):
    outback(cr, W, H, 1050, t, scroll=t * 300)
    herd(cr, t, [620, 860, 1040], 1420, 0.75, face=1, seed=2, dx=60 * t)
    herd(cr, t, [500, 760], 1680, 1.0, face=1, seed=5, dx=80 * t)
    fl = 1.0 if int(t * 14) % 2 == 0 else 0.0
    lewis(cr, 230, 1820, 1.25, ang=-0.12 + 0.03 * math.sin(t * 40), flash=fl)
    soldier(cr, 90, 1840, 0.95, face=1, gun_hold=True, worried=1.0)
    for k in range(3):
        a = ((t * 3 + k * 0.33) % 1.0)
        tracer(cr, 470 + a * 500, 1650 - a * 300, 520 + a * 560, 1640 - a * 320, 1 - a)
    ov.append((tl(SERIES, 62, YEL, stroke=8), 540, 200, 1, 1))
    ov.append((tl("THE ARMY vs. EMUS", 116, (255, 255, 255), stroke=12), 540, 330, 1, 1))
    ov.append((tl("THE EMUS WON", 132, RED, stroke=13), 540, 470, 1.0 + 0.03 * math.sin(t * 7), 1))

def s1(cr, t, u, ov):
    outback(cr, W, H, 1050, t, eaten=lambda x: 0.25 if 250 < x < 850 else 1.0)
    herd(cr, t, [180, 420, 660, 900], 1450, 0.7, run=False, seed=7, peck=0.9)
    herd(cr, t, [300, 780], 1700, 0.95, run=False, seed=9, peck=0.9)
    ta = T(1, "army")
    if t > ta - 0.3:
        a = appear(t, ta - 0.3)
        sx = 1180 - 300 * min(1.0, (t - ta + 0.3) / 0.8)
        soldier(cr, sx, 1880, 1.0, face=-1, major=True, march=1.0, phase=t * 9)
        lewis(cr, sx - 200, 1880, 0.9 * a, face=-1)
    ov.append((tl("20,000 EMUS", 140, (255, 255, 255), stroke=13), 540, 310, pop(u, 0.25), 1))
    ov.append((tl("EATING THE WHEAT", 84, YEL, stroke=9), 540, 440, pop(u - 0.2, 0.25), 1))
    if t > ta - 0.3: ov.append((tl("vs. 1 MAJOR + 2 MACHINE GUNS", 70, RED, stroke=8), 540, 560, appear(t, ta - 0.3), 1))

def s2(cr, t, u, ov):
    outback(cr, W, H, 900, t, wheat=False)
    dam(cr, 540, 1180, 760, 220, t)
    k = min(1.0, (t - ST[2]) / 2.0)
    rnd = random.Random(11)
    for j in range(16):
        x = rnd.uniform(-100, 1180); y = rnd.uniform(940, 1060)
        emu(cr, x + 120 * k * (1 if x < 540 else -1) * 0.3, y, 0.32, phase=t * 6 + j, speed=0.5, face=1 if x < 540 else -1)
    bush(cr, 120, 1720, 4.0); bush(cr, 760, 1760, 3.5)
    lewis(cr, 420, 1760, 1.2, ang=-0.2)
    soldier(cr, 230, 1800, 0.9, face=1, gun_hold=True)
    ov.append((tl("THE AMBUSH", 130, (255, 255, 255), stroke=12), 540, 300, pop(u, 0.25), 1))
    tt_ = T(2, "thousand")
    if t > tt_ - 0.3: ov.append((tl("1,000+ EMUS", 120, YEL, stroke=11), 540, 440, appear(t, tt_ - 0.3), 1))

def s3(cr, t, u, ov):
    outback(cr, W, H, 900, t, wheat=False)
    dam(cr, 540, 1180, 760, 220, t)
    tj = T(3, "jammed")
    gone = max(0.0, t - T(3, "flock") + 0.4)
    rnd = random.Random(12)
    for j in range(12):
        x = rnd.uniform(-50, 1130); y = rnd.uniform(960, 1080); d = 1 if x > 540 else -1
        emu(cr, x + d * 700 * gone, y, 0.36, phase=t * 12 + j, speed=1.0 if gone > 0 else 0.2, face=d)
    lewis(cr, 520, 1780, 1.6, ang=-0.15 + (0.05 * math.sin(t * 30) if t > tj else 0))
    if t > tj - 0.1:
        for k in range(3):
            a = ((t - tj) * 1.2 + k * 0.3) % 1.0
            cr.set_source_rgba(0.3, 0.3, 0.3, 0.6 * (1 - a)); cr.arc(820 + 40 * a, 1550 - 260 * a, 30 + 50 * a, 0, 2 * math.pi); cr.fill()
    soldier(cr, 230, 1840, 1.0, face=1, gun_hold=True, worried=1.0)
    ov.append((tl("THEN THE GUN", 110, (255, 255, 255), stroke=11), 540, 300, pop(u, 0.25), 1))
    if t > tj - 0.3: ov.append((tl("JAMMED", 160, RED, stroke=14), 540, 450, appear(t, tj - 0.3), 1))

def s4(cr, t, u, ov):
    outback(cr, W, H, 1050, t, scroll=t * 900, wheat=False)
    tb = T(4, "outran")
    lead = 0 if t < tb else min(1.0, (t - tb) / 1.2)
    herd(cr, t, [700, 900], 1500, 0.8, face=1, seed=3, dx=180 * lead, speed=1.0)
    herd(cr, t, [820], 1760, 1.0, face=1, seed=4, dx=220 * lead)
    b = abs(math.sin(t * 11)) * 26
    fl = 1.0 if int(t * 10) % 3 == 0 else 0.0
    truck(cr, 470 - 60 * lead, 1840, 0.95, wheel=t * 12, bounce=b, face=1, flash=fl, smoke=t)
    ov.append((tl("A GUN ON A TRUCK", 116, (255, 255, 255), stroke=12), 540, 300, pop(u, 0.25), 1))
    if t > tb - 0.4: ov.append((tl("THE EMUS OUTRAN IT", 98, YEL, stroke=10), 540, 440, appear(t, tb - 0.4), 1))

def s5(cr, t, u, ov):
    outback(cr, W, H, 1150, t)
    for k in range(3):
        soldier(cr, 260 - k * 120 - 120 * (t - ST[5]), 1760 + k * 20, 0.8, face=-1, march=1.0, phase=t * 8 + k, worried=1.0)
    emu(cr, 830, 1800, 1.0, phase=t * 2, speed=0.0, face=-1, hat=True, look=-1.0)
    tn = T(5, "newspapers")
    if t > tn - 0.3:
        a = appear(t, tn - 0.3, 0.3)
        headline_paper(cr, 540, 1150, 0.75 * a, rot=-0.08 + 0.4 * (1 - a), head1="ARMY", head2="RETREATS")
    ov.append((tl("ARMY PULLED OUT", 116, (255, 255, 255), stroke=12), 540, 300, pop(u, 0.25), 1))
    ov.append((tl("AFTER 6 DAYS", 110, YEL, stroke=11), 540, 430, pop(u - 0.25, 0.25), 1))

def s6(cr, t, u, ov):
    outback(cr, W, H, 1100, t, wheat=False)
    army_tank(cr, 330, 1500, 0.95, face=1, t=t)
    emu(cr, 800, 1820, 1.25, phase=t * 2, speed=0.0, face=-1, hat=True)
    for k in range(4):
        a = ((t - ST[6]) * 1.6 + k * 0.25) % 1.0
        ping(cr, 760 + (k % 2) * 60, 1450 + k * 70, a)
    soldier(cr, 120, 1900, 0.85, face=1, major=True, salute=0.0, worried=1.0)
    ov.append((tl("THE MAJOR SAID:", 100, (255, 255, 255), stroke=10), 540, 290, pop(u, 0.25), 1))
    tk = T(6, "tanks")
    if t > tk - 0.6: ov.append((tl("\u201cLIKE TANKS\u201d", 140, YEL, stroke=13), 540, 430, appear(t, tk - 0.6), 1))
    if t > tk: ov.append((tl("(HIS ACTUAL REPORT)", 60, (255, 255, 255), stroke=7), 540, 555, appear(t, tk), 1))

def s7(cr, t, u, ov):
    gov_office(cr, W, H, 1500)
    official(cr, 540, 1270, 1.0, t=t)
    for k, c in enumerate(((150, 110, 70), (90, 110, 70), (120, 80, 60))):
        person(cr, 160 + k * 380, 1860 + 10 * math.sin(t * 5 + k), 1.4, face=1 if k < 1 else -1, coat=c, hat="cap", look_up=0.5)
    tn = T(7, "said no")
    for k, yr in enumerate((1934, 1943, 1948)):
        tk = tn - 0.2 + k * 0.45
        if t > tk:
            a = appear(t, tk, 0.2)
            calendar_tag(cr, 230 + k * 310, 820, 0.95 * a, yr)
            banned_stamp(cr, 270 + k * 310, 880, 0.42 * a, rot=-0.25, txt="NO")
    ov.append((tl("FARMERS BEGGED AGAIN", 96, (255, 255, 255), stroke=10), 540, 300, pop(u, 0.25), 1))
    if t > tn - 0.3: ov.append((tl("DENIED. 3 TIMES.", 120, RED, stroke=12), 540, 440, appear(t, tn - 0.3), 1))

def s_end(cr, t, u, ov):
    end_card(cr, W, H, t)
    emu(cr, 540, 1650, 0.9, phase=t * 2, face=1, hat=True)
    ov.append((tl("PART OF", 70, (255, 255, 255), stroke=8), 540, 520, 1, 1))
    ov.append((tl("WARS THAT", 130, YEL, stroke=12), 540, 670, 1, 1))
    ov.append((tl("MAKE NO SENSE", 130, YEL, stroke=12), 540, 810, 1, 1))
    ov.append((tl("FOLLOW FOR #2", 150, (255, 255, 255), stroke=14), 540, 1060, pop(t - TEND, 0.3) * (1 + 0.04 * math.sin(t * 9)), 1))

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7]
CAM_STYLE = {0: "punch", 3: "shake", 4: "panr", 7: "push"}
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
    ov = []
    if t >= TEND:
        s_end(cr, t, t - TEND, ov); i = len(ST); u = t - TEND
    else:
        cam(cr, i, u)
        SCENES[i](cr, t, u, ov)
        if i > 0: ov.append((tl(SERIES, 50, YEL, stroke=7), 540, 150, 1, 1))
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
    add(fx, whoosh(), TEND - 0.2, 0.4)
    def gunfire(at, n, g=0.35, gap=0.07):
        for k in range(n):
            x = tt(0.08); add(fx, rng.normal(0, 1, len(x)) * np.exp(-x * 60) + np.sin(2*np.pi*120*x)*np.exp(-x*40), at + k * gap, g)
    def honk(at, g=0.4):
        x = tt(0.18); add(fx, np.sign(np.sin(2*np.pi*300*x)) * np.exp(-x*8) * 0.3, at, g)
    def thud(at, g=0.4):
        x = tt(0.3); add(fx, np.sin(2*np.pi*(110 - 120*x)*x)*np.exp(-x*14) + rng.normal(0,1,len(x))*np.exp(-x*40)*0.3, at, g)
    gunfire(0.1, 22, 0.3)
    add(fx, boom(), 0.15, 0.5)
    for k in range(4): honk(T(1, "emus") + k * 0.3, 0.25)
    for k in range(4): thud(T(1, "army") + k * 0.25, 0.35)
    for k in range(6): thud(ST[2] + 0.2 + k * 0.3, 0.2)
    gunfire(ST[3] + 0.1, 6, 0.3)
    x = tt(0.3); add(fx, (np.sin(2*np.pi*900*x)+np.sin(2*np.pi*1300*x))*np.exp(-x*15)*0.4, T(3, "jammed"), 0.6)
    add(fx, clang(), T(3, "jammed") + 0.1, 0.5)
    for k in range(10): thud(T(3, "flock") + k * 0.08, 0.25)
    x = tt(2.5); add(fx, np.sin(2*np.pi*55*x + 3*np.sin(2*np.pi*7*x)) * 0.25, ST[4], 0.6)
    gunfire(ST[4] + 0.3, 12, 0.22, 0.12)
    for k in range(3): honk(T(4, "outran") + k * 0.25, 0.3)
    x = tt(1.0); add(fx, sum(np.sin(2*np.pi*f*x) for f in (392, 330, 262)) * np.exp(-x*2) * 0.15, T(5, "pulled") - 0.1, 0.8)
    add(fx, whoosh(), T(5, "newspapers") - 0.3, 0.6); add(fx, boom(), T(5, "newspapers") - 0.1, 0.4)
    for k in range(4):
        x = tt(0.25); add(fx, np.sin(2*np.pi*(2400 - 1500*x)*x)*np.exp(-x*12)*0.3, ST[6] + 0.3 + k * 0.6, 0.5)
    add(fx, boom(), T(6, "tanks") - 0.2, 0.6)
    for k in range(3): add(fx, boom(), T(7, "said no") - 0.2 + k * 0.45, 0.55)
    add(fx, boom(), TEND, 0.5)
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
