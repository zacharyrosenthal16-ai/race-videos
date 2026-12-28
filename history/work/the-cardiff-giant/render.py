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
from draw24 import *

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
from draw15 import puritan, bible, banned_stamp
from draw17 import conman
from draw22 import fairground
from draw24 import *

YEL = (255, 215, 90); RED = (255, 90, 90)
SERIES = "HISTORY'S BIGGEST SCAMS #1"

def dirt_bits(cr, x, y, t, t0, n=10, seed=4):
    rnd = random.Random(seed)
    for k in range(n):
        dt = t - t0 - k * 0.05
        if dt < 0 or dt > 1.2: continue
        vx = rnd.uniform(-300, 300); vy = rnd.uniform(-700, -350)
        px = x + vx * dt; py = y + vy * dt + 900 * dt * dt
        cr.arc(px, py, rnd.uniform(8, 16), 0, 2 * math.pi); outline_fill(cr, (120, 80, 50), 3)

def s0(cr, t, u, ov):
    farm(cr, W, H, 1000, t)
    pit(cr, 560, 1330, 1040, 420)
    reveal = min(1.0, 0.55 + t * 0.35)
    cr.save(); ellipse(cr, 560, 1340, 500, 190); cr.clip()
    giant(cr, 560, 1340 + 30 * (1 - reveal), 0.9, crack=1.0, t=t)
    cr.restore()
    dirt_bits(cr, 300, 1250, t, 0.0, 12)
    dirt_bits(cr, 820, 1250, t, 0.4, 12, seed=8)
    jump = abs(math.sin(t * 5)) * 30
    person(cr, 120, 1640 - jump, 1.25, face=1, coat=(70, 90, 130), hat="cap", look_up=0.0)
    person(cr, 980, 1650 - jump * 0.6, 1.25, face=-1, coat=(130, 80, 60), hat="cap")
    shovel(cr, 230, 1220, 0.9, rot=-0.5 + 0.2 * math.sin(t * 6))
    shovel(cr, 880, 1220, 0.9, rot=0.6 - 0.2 * math.sin(t * 6 + 1))
    ov.append((tl(SERIES, 62, YEL, stroke=8), 540, 200, 1, 1))
    ov.append((tl("THEY DUG UP A", 120, (255, 255, 255), stroke=12), 540, 330, 1, 1))
    ov.append((tl("10-FOOT STONE MAN", 116, RED, stroke=12), 540, 470, 1.0 + 0.03 * math.sin(t * 7), 1))

def onlookers(cr, t, base=1720, n=5, seed=2):
    cols = [(70, 90, 130), (130, 80, 60), (60, 110, 80), (110, 70, 110), (150, 120, 60)]
    for k in range(n):
        x = 110 + k * (860 / max(1, n - 1))
        person(cr, x, base + (k % 2) * 30 + 6 * math.sin(t * 6 + k), 1.15, face=1 if k < n / 2 else -1, coat=cols[k % 5], hat="cap" if k % 2 else "top", look_up=0.6)

def s1(cr, t, u, ov):
    fairground(cr, W, H, 1450, t)
    rrect(cr, 60, 1180, 960, 70, 10); outline_fill(cr, (110, 70, 45), 6)
    giant(cr, 540, 1110, 0.92, crack=1.0, t=t)
    onlookers(cr, t)
    tf = T(1, "fifty")
    if t > tf - 0.3:
        ticket_sign(cr, 820, 760, 1.0 * appear(t, tf - 0.3), rot=0.08 * math.sin(t * 3))
    ov.append((tl("10 FEET TALL", 130, (255, 255, 255), stroke=12), 540, 300, pop(u, 0.25), 1))
    if t > tf - 0.3: ov.append((tl("50\u00a2 A LOOK", 110, YEL, stroke=11), 540, 440, appear(t, tf - 0.3), 1))

def s2(cr, t, u, ov):
    fairground(cr, W, H, 1450, t)
    giant(cr, 600, 1250, 0.75, crack=1.0, t=t)
    person(cr, 200, 1780, 2.3, face=1, coat=(25, 25, 30), hat="top", look_up=0.3)
    bible(cr, 330, 1330, 0.55)
    tb = T(2, "Bible")
    if t > tb - 0.4:
        a = appear(t, tb - 0.4)
        glow(cr, 600, 1250, 520 * a, 0.35, col=(1.0, 0.95, 0.6))
    ov.append((tl("PREACHERS SAID", 110, (255, 255, 255), stroke=11), 540, 300, pop(u, 0.25), 1))
    if t > tb - 0.6: ov.append((tl("\u201cA REAL BIBLE GIANT\u201d", 100, YEL, stroke=10), 540, 435, appear(t, tb - 0.6), 1))

def s3(cr, t, u, ov):
    rgb(cr, (70, 60, 55)); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    rgb(cr, (95, 80, 70)); cr.rectangle(-400, 1500, W + 800, 1200); cr.fill()
    tg = T(3, "gypsum")
    k = min(1.0, max(0.0, (t - ST[3]) / 2.0))
    gypsum_block(cr, 640, 1500, 1.25, carved=k)
    hit = abs(math.sin(t * 9))
    hammer_chisel(cr, 340, 1180, 1.3, hit=hit)
    conman(cr, 170, 1760, 1.15, face=1, smirk=1.0, t=t, cane=False)
    if t > tg - 0.2:
        dirt = appear(t, tg - 0.2)
        for j in range(8):
            px = 420 + 40 * j + 20 * math.sin(t * 7 + j); py = 1200 - 60 * ((t * 3 + j * 0.37) % 1)
            cr.arc(px, py, 10 * dirt, 0, 2 * math.pi); outline_fill(cr, (245, 245, 240), 2)
    ov.append((tl("GEORGE HULL CARVED IT", 96, (255, 255, 255), stroke=10), 540, 300, pop(u, 0.25), 1))
    if t > tg - 0.3: ov.append((tl("FROM A GYPSUM BLOCK", 100, YEL, stroke=10), 540, 430, appear(t, tg - 0.3), 1))

def s4(cr, t, u, ov):
    farm(cr, W, H, 1000, t, dusk=1.0)
    cr.set_source_rgba(0.05, 0.05, 0.2, 0.45); cr.rectangle(-400, -600, W + 800, 3200); cr.fill()
    pit(cr, 560, 1380, 1000, 400)
    k = min(1.0, max(0.0, (t - ST[4]) / 1.6))
    cr.save(); ellipse(cr, 560, 1390, 480, 180); cr.rectangle(-400, -600, W + 800, 1390 + 600); cr.clip()
    giant(cr, 560, 1100 + 300 * (1 - (1 - k) ** 2), 0.85, crack=0.0, t=t)
    cr.restore()
    conman(cr, 930, 1770, 1.1, face=-1, smirk=1.0, t=t, point=0.7)
    ta = T(4, "argument")
    ov.append((tl("HE BURIED IT HIMSELF", 104, (255, 255, 255), stroke=10), 540, 300, pop(u, 0.25), 1))
    if t > ta - 0.4: ov.append((tl("TO WIN AN ARGUMENT", 104, YEL, stroke=10), 540, 430, appear(t, ta - 0.4), 1))
    if t > ta + 0.3: ov.append((tl("(ABOUT GIANTS)", 66, (255, 255, 255), stroke=8), 540, 545, appear(t, ta + 0.3), 1))

def s5(cr, t, u, ov):
    fairground(cr, W, H, 1450, t)
    conman(cr, 300, 1760, 1.3, face=1, smirk=1.0, t=t, point=0.8, suit=(120, 30, 40))
    tf = T(5, "fifty"); tt_ = T(5, "turned")
    if t > tf - 0.3:
        a = appear(t, tf - 0.3)
        cash_bag(cr, 760, 1150 + 20 * math.sin(t * 4), 1.5 * a, rot=0.1 * math.sin(t * 3))
    if t > tt_ - 0.2:
        banned_stamp(cr, 760, 1150, 1.3 * appear(t, tt_ - 0.2, 0.2), rot=-0.25, txt="NO DEAL")
    ov.append((tl("P.T. BARNUM OFFERED", 100, (255, 255, 255), stroke=10), 540, 300, pop(u, 0.25), 1))
    if t > tf - 0.3: ov.append((tl("$50,000", 140, YEL, stroke=13), 540, 445, appear(t, tf - 0.3), 1))

def s6(cr, t, u, ov):
    fairground(cr, W, H, 1500, t)
    tf = T(6, "fake of"); tfr = T(6, "fraud")
    giant(cr, 560, 900, 0.62, crack=1.0, t=t)
    if t > tf - 0.2:
        a = appear(t, tf - 0.2)
        giant(cr, 560, 1300, 0.62 * a, col=PLASTER, crack=0.0, t=t)
        ov.append((tl("BARNUM'S COPY", 66, (255, 255, 255), stroke=8), 540, 1470, a, 1))
    ov.append((tl("THE ORIGINAL", 66, (255, 255, 255), stroke=8), 540, 1065, 1, 1))
    if t > tfr - 0.2:
        banned_stamp(cr, 560, 880, 1.4 * appear(t, tfr - 0.2, 0.2), rot=-0.2, txt="FRAUD!")
    ov.append((tl("A FAKE OF THE FAKE", 110, YEL, stroke=11), 540, 330, pop(u, 0.25), 1))

def s7(cr, t, u, ov):
    courtroom(cr, W, H, 1550)
    bench(cr, 270, 1550, 0.9)
    doc_wig(cr, 270, 1260, 0.9, face=1, coat=(25, 25, 30), point=0.8 + 0.15 * math.sin(t * 5))
    tg = T(7, "giant in")
    if t > tg - 0.3:
        a = appear(t, tg - 0.3, 0.35)
        giant(cr, 820, 1150 + 400 * (1 - a), 0.62, rot=math.pi / 2, crack=1.0, t=t)
        hand_up(cr, 680, 1020 + 400 * (1 - a), 0.9)
    witness_box(cr, 820, 1600, 1.0)
    ov.append((tl("THE JUDGE SAID:", 100, (255, 255, 255), stroke=10), 540, 290, pop(u, 0.25), 1))
    if t > tg - 0.4: ov.append((tl("\u201cLET THE GIANT SWEAR\u201d", 96, YEL, stroke=10), 540, 420, appear(t, tg - 0.4), 1))
    ts = T(7, "real") + 0.3
    if t > ts: ov.append((tl("(BOTH WERE RULED FAKES)", 62, (255, 255, 255), stroke=8), 540, 540, appear(t, ts), 1))

def s_end(cr, t, u, ov):
    end_card(cr, W, H, t)
    ov.append((tl("PART OF", 70, (255, 255, 255), stroke=8), 540, 640, 1, 1))
    ov.append((tl("HISTORY'S", 130, YEL, stroke=12), 540, 790, 1, 1))
    ov.append((tl("BIGGEST SCAMS", 130, YEL, stroke=12), 540, 930, 1, 1))
    ov.append((tl("FOLLOW FOR #2", 150, (255, 255, 255), stroke=14), 540, 1180, pop(t - TEND, 0.3) * (1 + 0.04 * math.sin(t * 9)), 1))

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7]
CAM_STYLE = {0: "punch", 5: "shake", 6: "shake", 7: "push"}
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
    add(fx, boom(), 0.15, 0.7)
    def thud(at, g=0.4):
        x = tt(0.3); add(fx, np.sin(2*np.pi*(110 - 120*x)*x)*np.exp(-x*14) + rng.normal(0,1,len(x))*np.exp(-x*40)*0.3, at, g)
    for k in range(5): thud(0.2 + k * 0.33, 0.35)
    x = tt(0.6); ching = (np.sin(2*np.pi*2093*x)+np.sin(2*np.pi*2637*x))*np.exp(-x*5)*0.25
    add(fx, ching, T(1, "fifty"), 0.6)
    x = tt(1.2); choir = sum(np.sin(2*np.pi*f*x) for f in (523, 659, 784)) * np.sin(np.pi*x/1.2) * 0.12
    add(fx, choir, T(2, "Bible") - 0.4, 0.8)
    for k in range(10): add(fx, clang(), ST[3] + 0.2 + k * 0.35, 0.18)
    for k in range(4): thud(ST[4] + 0.3 + k * 0.4, 0.4)
    add(fx, ching, T(5, "fifty"), 0.6); add(fx, boom(), T(5, "turned") - 0.2, 0.6)
    add(fx, whoosh(), T(6, "fake of") - 0.2, 0.5); add(fx, boom(), T(6, "fraud") - 0.2, 0.6)
    x = tt(0.25)
    for k in range(3): add(fx, np.sin(2*np.pi*180*x)*np.exp(-x*20) + rng.normal(0,1,len(x))*np.exp(-x*50)*0.4, T(7, "judge") + k * 0.25, 0.5)
    add(fx, boom(), T(7, "giant in") - 0.3, 0.7)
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
