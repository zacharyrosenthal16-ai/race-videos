import sys, os, math, json, random, subprocess, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, "/home/claude/race-videos/history/lib")
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
from PIL import Image, ImageDraw
from textkit import text_layer, put, ANTON, ARCHIVO
from draw import *
from draw3 import mp
from draw12 import *
from draw16 import *

W, H, FPS = 1080, 1920, 30
HOR = 1150
VO = json.load(open("vo.json")); LINES = VO["text"]; DURS = VO["dur"]
def scene_end(i): return ST[i + 1] if i + 1 < len(ST) else END
def word_t(i, word):
    txt = LINES[i]; k = txt.find(word)
    return ST[i] + (DURS[i] - 0.1) * k / len(txt)

GAP_AFTER = [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.25, 0.3, 0.3, 0.35, 0.0]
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

def backdrop(cr, t, hoff=0.0, horizon=HOR):
    sky(cr, W, H, horizon); sun(cr, 820, 430)
    cloud(cr, (120 + t * 12) % 1300 - 150, 300, 1.0); cloud(cr, (700 + t * 8) % 1300 - 150, 520, 0.7)
    hills(cr, W, horizon, hoff); ground(cr, W, H, horizon)

HOR = 1250
CAM_STYLE = {0: "punch", 4: "push", 6: "shake", 8: "punch", 11: "shake"}
def T(i, w): return word_t(i, w)
def appear(t, at, d=0.25): return pop(t - at, d) if t > at - 0.01 else 0.001

def s0(cr, t, u, ov):
    jungle(cr, W, H, 1600, t)
    soldier(cr, 540, 1830, 1.45, rifle=True, ragged=0.6, age=0.4)
    year_card(cr, 820, 1050, 0.75, 1945 + int(min(29, u * 9)))
    ov.append((tl("HE KEPT FIGHTING WW2", 100, (255, 255, 255), stroke=10), 540, 200, 1, 1))
    ov.append((tl("29 YEARS AFTER IT ENDED", 92, (255, 215, 90), stroke=10), 540, 330, 1, 1))

def s1(cr, t, u, ov):
    jungle(cr, W, H, 1600, t)
    soldier(cr, 540, 1800, 1.2, rifle=True)
    ov.append((tl("HIROO ONODA", 130, (255, 255, 255), stroke=12), 540, 220, pop(u, 0.25), 1))
    ov.append((tl("PHILIPPINES, 1944", 84, (255, 215, 90), stroke=9), 540, 350, appear(t, T(1, "Philippines") - 0.2), 1))

def s2(cr, t, u, ov):
    jungle(cr, W, H, 1600, t)
    soldier(cr, 380, 1800, 1.1, rifle=False, salute=1.0)
    tc = T(2, "coconuts")
    if t > tc - 0.2:
        for k in range(3): coconut(cr, 760 + k * 110, 1760 - (k % 2) * 60, 1.1 * appear(t, tc - 0.2 + k * 0.1, 0.25))
    ov.append((tl("ORDERS: NEVER SURRENDER", 92, (255, 255, 255), stroke=10), 540, 220, pop(u, 0.25), 1))
    if t > tc - 0.2: ov.append((tl("LIVE ON COCONUTS", 104, (255, 215, 90), stroke=10), 540, 345, appear(t, tc - 0.2), 1))

def s3(cr, t, u, ov):
    jungle(cr, W, H, 1600, t)
    soldier(cr, 540, 1800, 1.2, rifle=True)
    year_card(cr, 540, 900, 1.0, 1945)
    ov.append((tl("THE WAR ENDED", 120, (255, 255, 255), stroke=11), 540, 220, pop(u, 0.25), 1))
    tb = T(3, "But")
    if t > tb - 0.1: ov.append((tl("NOBODY CONVINCED HIM", 96, (255, 120, 120), stroke=10), 540, 350, appear(t, tb - 0.1), 1))

def s4(cr, t, u, ov):
    jungle(cr, W, H, 1600, t)
    leaflet_rain(cr, W, t, ST[4], n=26)
    tf = T(4, "fake")
    soldier(cr, 540, 1850, 1.25, rifle=True, shock=0.0 if t < tf - 0.3 else 0.0)
    ov.append((tl("\u201cTHE WAR IS OVER\u201d", 104, (255, 255, 255), stroke=10), 540, 220, pop(u, 0.25), 1))
    if t > tf - 0.3: ov.append((tl("HE THOUGHT IT WAS A TRICK", 84, (255, 215, 90), stroke=9), 540, 345, appear(t, tf - 0.3), 1))

def s5(cr, t, u, ov):
    jungle(cr, W, H, 1600, t, dusk=min(1, u / 3))
    yr = 1955 if t < T(5, "Twenty") - 0.1 else 1965
    if t < T(5, "Ten") - 0.1: yr = 1950
    year_card(cr, 540, 900, 1.1, yr)
    soldier(cr, 540, 1850, 1.15, rifle=True, ragged=min(1, u / 2.5), age=min(1, u / 3))
    ov.append((tl("SO HE STAYED", 120, (255, 255, 255), stroke=11), 540, 220, pop(u, 0.25), 1))

def s6(cr, t, u, ov):
    rgb(cr, (35, 40, 50)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    grave(cr, 540, 1500, 1.6)
    ov.append((tl("JAPAN DECLARED HIM", 104, (255, 255, 255), stroke=10), 540, 230, pop(u, 0.25), 1))
    ov.append((tl("DEAD", 180, (255, 90, 90), stroke=14), 540, 400, pop(u - 0.3, 0.25), 1))

def s7(cr, t, u, ov):
    jungle(cr, W, H, 1600, t)
    adventurer(cr, 300, 1850, 1.05, walk=1.0, phase=t * 6)
    tn = T(7, "Onoda"); tp = T(7, "panda"); ty = T(7, "Abominable")
    for k, (at, fn) in enumerate(((tn, lambda s: question_box(cr, 760, 900, s)), (tp, lambda s: panda(cr, 760, 1180, s)), (ty, lambda s: yeti(cr, 760, 1480, s)))):
        if t > at - 0.2: fn(1.0 * appear(t, at - 0.2, 0.3))
    ov.append((tl("1974: AN ADVENTURER WENT LOOKING FOR", 64, (255, 255, 255), stroke=8, maxw=1020), 540, 210, pop(u, 0.25), 1))
    labels = [("ONODA", tn), ("A PANDA", tp), ("THE YETI", ty)]
    shown = [l for l, at in labels if t > at - 0.2]
    if shown: ov.append((tl(" \u2022 ".join(shown), 84, (255, 215, 90), stroke=9), 540, 320, 1, 1))

def s8(cr, t, u, ov):
    jungle(cr, W, H, 1600, t)
    soldier(cr, 700, 1830, 1.15, face=-1, rifle=True, age=1.0, ragged=1.0, shock=1.0)
    adventurer(cr, 300, 1830, 1.0, wave=0.9)
    ov.append((tl("HE FOUND HIM", 140, (255, 215, 90), stroke=12), 540, 250, pop(u, 0.25), 1))

def s9(cr, t, u, ov):
    jungle(cr, W, H, 1600, t)
    soldier(cr, 540, 1830, 1.3, rifle=True, age=1.0, ragged=1.0)
    ov.append((tl("HE STILL REFUSED", 120, (255, 255, 255), stroke=11), 540, 220, pop(u, 0.25), 1))
    tc = T(9, "commander")
    if t > tc - 0.2: ov.append((tl("ONLY HIS COMMANDER COULD END IT", 70, (255, 215, 90), stroke=8, maxw=1020), 540, 345, appear(t, tc - 0.2), 1))

def s10(cr, t, u, ov):
    bookstore(cr, W, H, 1550)
    old_major(cr, 540, 1850, 1.3, point=0.2)
    ov.append((tl("HIS OLD COMMANDER", 110, (255, 255, 255), stroke=11), 540, 220, pop(u, 0.25), 1))
    tb = T(10, "bookstore")
    if t > tb - 0.3: ov.append((tl("NOW SOLD BOOKS", 110, (255, 215, 90), stroke=11), 540, 350, appear(t, tb - 0.3), 1))

def s11(cr, t, u, ov):
    tj = T(11, "told")
    if t < tj - 0.1:
        rgb(cr, (140, 190, 235)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
        cloud(cr, 200, 600, 1.0); cloud(cr, 800, 1300, 1.2)
        plane(cr, -200 + (t - ST[11]) * 900, 1000, 1.1, t)
        ov.append((tl("HE FLEW TO THE JUNGLE", 100, (255, 255, 255), stroke=10), 540, 220, pop(u, 0.25), 1))
    else:
        jungle(cr, W, H, 1600, t)
        old_major(cr, 300, 1830, 1.0, point=0.9)
        soldier(cr, 760, 1830, 1.1, face=-1, rifle=False, salute=1.0, age=1.0, ragged=1.0)
        ov.append((tl("\u201cTHE WAR IS OVER\u201d", 120, (255, 215, 90), stroke=11), 540, 260, appear(t, tj - 0.1), 1))

def s12(cr, t, u, ov):
    jungle(cr, W, H, 1600, t)
    leaflet_rain(cr, W, t, ST[12] - 1.0, n=18)
    soldier(cr, 540, 1830, 1.3, rifle=True, age=1.0, ragged=1.0)
    ov.append((tl("WOULD YOU HAVE BELIEVED", 92, (255, 255, 255), stroke=10), 540, 220, pop(u, 0.25), 1))
    ov.append((tl("THE LEAFLETS?", 120, (255, 215, 90), stroke=11), 540, 345, pop(u - 0.15, 0.25), 1))

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]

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
    add(fx, boom(), ST[0] + 0.1, 0.5)
    for k in range(3): add(fx, clang()[:int(0.25*SR)], T(2, "coconuts") - 0.2 + k * 0.1, 0.4)
    for k in range(6): add(fx, whoosh(), ST[4] + 0.2 + k * 0.6, 0.15)
    add(fx, boom(), ST[6] + 0.3, 0.7)
    x = tt(0.6); ching = (np.sin(2*np.pi*2093*x)+np.sin(2*np.pi*2637*x))*np.exp(-x*5)*0.25
    for w in ("Onoda", "panda", "Abominable"): add(fx, ching, T(7, w) - 0.2, 0.5)
    add(fx, boom(), ST[8], 0.6)
    x = tt(DURS[11]); add(fx, (np.sin(2*np.pi*110*x)+0.5*np.sin(2*np.pi*220*x))*0.1, ST[11], 0.6)
    add(fx, boom(), T(11, "told"), 0.7)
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
