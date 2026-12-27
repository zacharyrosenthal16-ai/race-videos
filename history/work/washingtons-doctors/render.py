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
from draw23 import *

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
YEL = (255, 215, 90); RED = (255, 90, 90)
SERIES = "WORST DOCTORS IN HISTORY #1"

def bleed_setup(cr, t, frac, n_doc=2, bx=640, arm=True):
    bedroom(cr, W, H, 1550)
    gw_in_bed(cr, 570, 1560, 1.45, sick=1.0, pale=1 - frac, t=t)
    if arm: gw_arm(cr, 610, 1270, 1.0, rot=0.15, cut=True)
    stream(cr, 900, 1325, bx + 160, 1560, t)
    basin(cr, bx + 160, 1640, 1.0, level=min(1, (1 - frac) * 2.5 + 0.2))

def s0(cr, t, u, ov):
    frac = 0.9 - min(0.3, max(0.0, t) * 0.3 / 1.3)
    bleed_setup(cr, t, frac)
    doc_wig(cr, 990, 1470, 1.0, face=-1, coat=(30, 30, 35), point=0.7 + 0.15 * math.sin(t * 5))
    gauge(cr, 95, 1000, 0.65, frac)
    ov.append((tl(f"-{100 - int(round(frac * 100))}%", 76, (255, 120, 120), stroke=8), 105, 740, 1, 1))
    ov.append((tl(SERIES, 62, YEL, stroke=8), 540, 200, 1, 1))
    ov.append((tl("DOCTORS DRAINED", 120, (255, 255, 255), stroke=12), 540, 330, 1, 1))
    ov.append((tl("40% OF HIS BLOOD", 130, RED, stroke=12), 540, 470, 1.0 + 0.03 * math.sin(t * 7), 1))

def s1(cr, t, u, ov):
    bedroom(cr, W, H, 1550)
    gw_head(cr, 540, 1150, 3.2, sick=1.0, t=t)
    ts = T(1, "sore")
    if t > ts - 0.2:
        a = appear(t, ts - 0.2)
        glow(cr, 560, 1480, 220 * a, 0.75, col=(1.0, 0.25, 0.2))
        cr.set_source_rgba(0.9, 0.15, 0.1, 0.9); cr.set_line_width(10)
        for k in range(3):
            r = 120 + 50 * k + 25 * math.sin(t * 6 + k)
            cr.arc(560, 1480, r, -0.6, 0.6); cr.stroke(); cr.arc(560, 1480, r, math.pi - 0.6, math.pi + 0.6); cr.stroke()
    ov.append((tl("GEORGE WASHINGTON", 118, (255, 255, 255), stroke=12), 540, 290, pop(u, 0.25), 1))
    if t > ts - 0.2: ov.append((tl("JUST A SORE THROAT", 96, YEL, stroke=10), 540, 420, appear(t, ts - 0.2), 1))

def s2(cr, t, u, ov):
    bedroom(cr, W, H, 1550)
    gw_in_bed(cr, 360, 1600, 1.2, sick=1.0, pale=0.4, t=t)
    doc_wig(cr, 960, 1560, 1.0, face=-1, coat=(30, 30, 35), point=0.5)
    tf = T(2, "four")
    n = 0
    for k in range(4):
        at = tf - 0.3 + k * 0.45
        if t > at:
            n = k + 1
            basin(cr, 170 + k * 245, 1000, 0.8 * appear(t, at, 0.25), level=1.0)
    tw = T(2, "twelve")
    # clock
    if t > tw - 0.3:
        a = appear(t, tw - 0.3)
        cr.save(); cr.translate(860, 740); cr.scale(a * 0.8, a * 0.8)
        cr.arc(0, 0, 120, 0, 2 * math.pi); outline_fill(cr, (250, 248, 240), 8)
        cr.set_source_rgb(0.1, 0.1, 0.1); cr.set_line_width(10); cr.set_line_cap(1)
        ang = (t - tw) * 6
        cr.move_to(0, 0); cr.line_to(80 * math.sin(ang), -80 * math.cos(ang)); cr.stroke()
        cr.move_to(0, 0); cr.line_to(50 * math.sin(ang / 12), -50 * math.cos(ang / 12)); cr.stroke()
        cr.restore()
    ov.append((tl("THEY OPENED HIS VEINS", 100, (255, 255, 255), stroke=10), 540, 290, pop(u, 0.25), 1))
    if n: ov.append((tl(f"{n} TIMES", 120, RED, stroke=12), 540, 425, appear(t, tf - 0.3 + (n - 1) * 0.45, 0.2), 1))

def s3(cr, t, u, ov):
    bedroom(cr, W, H, 1550)
    tb = T(3, "beetles"); tbl = T(3, "blisters")
    gw_arm(cr, 230, 1050, 2.2, rot=0.0, blisters=min(1, max(0, (t - tbl + 0.2) / 1.2)))
    mortar(cr, 840, 1560, 1.2, t=t)
    for k in range(5):
        bx = 120 + k * 200 + 30 * math.sin(t * 2 + k)
        beetle(cr, bx, 1330 + (k % 2) * 110, 1.2, rot=math.pi / 2 + 0.3 * math.sin(t * 3 + k), t=t)
    ov.append((tl("BURNED BLISTERS ON HIS SKIN", 80, (255, 255, 255), stroke=9, maxw=1020), 540, 290, pop(u, 0.25), 1))
    if t > tb - 0.3: ov.append((tl("WITH CRUSHED BEETLES", 104, YEL, stroke=10), 540, 420, appear(t, tb - 0.3), 1))

def s4(cr, t, u, ov):
    bedroom(cr, W, H, 1550)
    gw_in_bed(cr, 430, 1600, 1.3, sick=1.0, pale=0.55, talk=1.0 if t > T(4, "politely") else 0.0, t=t)
    tl_ = T(4, "laxatives")
    for k in range(5):
        at = tl_ - 0.2 + k * 0.28
        if t > at: purge_bottle(cr, 150 + k * 195, 820, 0.85 * appear(t, at, 0.2), rot=0.1 * math.sin(k * 2))
    tp = T(4, "politely")
    if t > tp - 0.2:
        stop_hand(cr, 860, 1150, 1.1 * appear(t, tp - 0.2), rot=0.1 * math.sin(t * 8))
    ov.append((tl("THEN LAXATIVES", 120, (255, 255, 255), stroke=12), 540, 290, pop(u, 0.25), 1))
    if t > tp - 0.2: ov.append((tl("\u201cPLEASE STOP\u201d", 110, YEL, stroke=11), 540, 425, appear(t, tp - 0.2), 1))

def s5(cr, t, u, ov):
    tth = T(5, "Then")
    if t < tth - 0.1:
        bedroom(cr, W, H, 1550, dark=1.0)
        gw_in_bed(cr, 470, 1600, 1.4, sleep=True, pale=1.0)
        candle_out(cr, 930, 1400, 1.1, t=t, lit=max(0, 1 - (t - ST[5]) * 1.5))
        ov.append((tl("HE DIED THAT NIGHT", 110, (255, 255, 255), stroke=11), 540, 300, pop(u, 0.25), 1))
    else:
        sky(cr, W, H, 1350, top=(90, 120, 170), bot=(230, 200, 170))
        ground(cr, W, H, 1350, col=(110, 150, 80))
        capitol(cr, 540, 1360, 1.05)
        k = min(1, (t - tth) / 1.0)
        doc_wig(cr, -100 + 420 * (1 - (1 - k) ** 2), 1700, 1.05, coat=(40, 60, 110), point=0.6)
        blueprint(cr, 820, 1520, 1.0 * appear(t, tth + 0.4), rot=-0.1)
        ov.append((tl("THEN THE CAPITOL'S", 100, (255, 255, 255), stroke=10), 540, 290, appear(t, tth - 0.1), 1))
        ov.append((tl("DESIGNER SHOWED UP", 110, YEL, stroke=11), 540, 420, appear(t, tth + 0.1), 1))

def s6(cr, t, u, ov):
    bedroom(cr, W, H, 1550, dark=0.4)
    doc_wig(cr, 230, 1680, 1.2, coat=(40, 60, 110), point=0.8 + 0.1 * math.sin(t * 4))
    items = [("thaw", "THAW THE BODY"), ("rub", "RUB IT WARM"), ("open", "OPEN WINDPIPE")]
    for k, (w, lab) in enumerate(items):
        at = T(6, w) - 0.15
        y = 780 + k * 230
        if t > at - 0.4:
            a = appear(t, at - 0.4)
            check_item(cr, 520, y, 1.3 * a, min(1, max(0, (t - at) / 0.3)))
            ov.append((tl(lab, 72, (255, 255, 255), stroke=8, maxw=600), 800, y, a, 1))
    if t > T(6, "thaw") - 0.3: tub(cr, 640, 1640, 1.0 * appear(t, T(6, "thaw") - 0.3), t=t)
    if t > T(6, "open") - 0.3: windpipe(cr, 960, 1480, 1.0 * appear(t, T(6, "open") - 0.3))
    ov.append((tl("WILLIAM THORNTON'S PLAN", 92, YEL, stroke=10), 540, 300, pop(u, 0.25), 1))

def s7(cr, t, u, ov):
    bedroom(cr, W, H, 1550, dark=0.5)
    glow(cr, 540, 1350, 650, 0.35, col=(1, 0.9, 0.7))
    gw_in_bed(cr, 470, 1580, 1.3, sleep=True, pale=1.0)
    tlb = T(7, "lamb")
    lamb(cr, 870, 1620, 1.5, face=-1, t=t, bleat=1.0 if t > tlb - 0.2 else 0.0, worry=1.0)
    tube(cr, [(760, 1440), (720, 1050), (360, 1000), (250, 1150)], t=t)
    ov.append((tl("REFILL THE PRESIDENT", 104, (255, 255, 255), stroke=10), 540, 290, pop(u, 0.25), 1))
    if t > tlb - 0.3: ov.append((tl("WITH LAMB'S BLOOD", 124, RED, stroke=12), 540, 430, appear(t, tlb - 0.3), 1))
    if t > tlb + 0.4: ov.append((tl("(HIS FAMILY SAID NO)", 64, (255, 255, 255), stroke=8), 540, 560, appear(t, tlb + 0.4), 1))

def s_end(cr, t, u, ov):
    end_card(cr, W, H, t)
    ov.append((tl("PART OF", 70, (255, 255, 255), stroke=8), 540, 640, 1, 1))
    ov.append((tl("WORST DOCTORS", 130, YEL, stroke=12), 540, 790, 1, 1))
    ov.append((tl("IN HISTORY", 130, YEL, stroke=12), 540, 930, 1, 1))
    ov.append((tl("FOLLOW FOR #2", 150, (255, 255, 255), stroke=14), 540, 1180, pop(t - TEND, 0.3) * (1 + 0.04 * math.sin(t * 9)), 1))

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7]
CAM_STYLE = {0: "punch", 2: "shake", 5: "push", 7: "shake"}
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
    add(fx, boom(), 0.15, 0.6)
    def drip(at, g=0.3):
        x = tt(0.18); add(fx, np.sin(2*np.pi*(900 - 2500*x)*x)*np.exp(-x*25), at, g)
    for k in range(6): drip(0.3 + k * 0.3)
    for k in range(4): drip(T(2, "four") - 0.3 + k * 0.45, 0.45); add(fx, boom(), T(2, "four") - 0.3 + k * 0.45, 0.25)
    for k in range(6):
        x = tt(0.08); add(fx, rng.normal(0, 1, len(x)) * np.exp(-x * 40) * 0.5, T(3, "blisters") + k * 0.22, 0.4)
    x = tt(0.25)
    for k in range(5): add(fx, np.sin(2*np.pi*(500+60*k)*x)*np.exp(-x*18)*0.5, T(4, "laxatives") - 0.2 + k * 0.28, 0.4)
    add(fx, boom(), T(5, "Then"), 0.6)
    x = tt(0.6); ching = (np.sin(2*np.pi*2093*x)+np.sin(2*np.pi*2637*x))*np.exp(-x*5)*0.25
    for w in ("thaw", "rub", "open"): add(fx, ching, T(6, w), 0.5)
    x = tt(0.7); baa = np.sin(2*np.pi*(420 + 30*np.sin(2*np.pi*28*x))*x) * np.exp(-x*3) * (1 - np.exp(-x*30)) * 0.5
    add(fx, baa, T(7, "lamb") + 0.1, 0.8); add(fx, boom(), T(7, "lamb") - 0.3, 0.7)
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
