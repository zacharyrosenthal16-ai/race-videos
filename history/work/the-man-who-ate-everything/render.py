import sys, os, math, json, random, subprocess, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
import numpy as np, cv2, cairocffi as cairo, soundfile as sf
from PIL import Image, ImageDraw
from textkit import text_layer, put, ANTON, ARCHIVO
from draw import *
from draw3 import mp, stage
from draw12 import doc_wig, table, letter
from draw11 import glow
from draw15 import pie, plate, banned_stamp
from draw21 import cell, bars_front
from draw18 import qmark
from draw22 import *

W, H, FPS = 1080, 1920, 30
HOR = 1150
VO = json.load(open("vo.json")); LINES = VO["text"]; DURS = VO["dur"]
def scene_end(i): return ST[i + 1] if i + 1 < len(ST) else END
def word_t(i, word):
    txt = LINES[i]; k = txt.find(word)
    return ST[i] + (DURS[i] - 0.1) * k / len(txt)


GAP = globals().get("GAP", 0.5)
GAP_AFTER = [0.35] + [GAP] * (len(DURS) - 2) + [0.0]
ST = []; t = 0.1
for d, g in zip(DURS, GAP_AFTER): ST.append(t); t += d + g
END = ST[-1] + DURS[-1] + 1.6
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
Y = (255, 215, 90); WH = (255, 255, 255); RD = (255, 100, 100); GR = (140, 240, 140)

def fpill(cr, ov, t, tf):
    if t > tf:
        cr.save(); cr.translate(860, 760); s_ = appear(t, tf, 0.3); cr.scale(s_, s_); cr.rotate(0.12)
        rrect(cr, -150, -55, 300, 110, 28); outline_fill(cr, (235, 40, 80), 6); cr.restore()
        ov.append((tl("+ FOLLOW", 70, WH, stroke=6), 860, 760, appear(t, tf, 0.3), 1))

def dark(cr, col=(30, 30, 40)):
    rgb(cr, col); cr.rectangle(-400, -600, W + 800, H + 1200); cr.fill()

def xmark(cr, x, y, r, k):
    if k <= 0.01: return
    cr.save(); cr.translate(x, y); cr.scale(k, k)
    for lw, col in ((34, (0.1, 0.05, 0.05)), (20, (0.95, 0.2, 0.2))):
        cr.set_source_rgb(*col); cr.set_line_width(lw); cr.set_line_cap(1)
        cr.move_to(-r, -r); cr.line_to(r, r); cr.move_to(r, -r); cr.line_to(-r, r); cr.stroke()
    cr.restore()

def fly(cr, fn, t, t0, dur, x0, y0, x1, y1, s, arc=200):
    """draw fn flying from (x0,y0) into (x1,y1) between t0 and t0+dur; vanishes on arrival."""
    if t < t0 or t > t0 + dur: return
    k = (t - t0) / dur
    x = x0 + (x1 - x0) * k; y = y0 + (y1 - y0) * k - arc * math.sin(math.pi * k)
    fn(cr, x, y, s * (1 - 0.5 * k), rot=k * 6)

# 0 HOOK: meal for 15
def s0(cr, t, u, ov):
    fairground(cr, W, H, 1450, t)
    tarrare(cr, 540, 1640, 1.25, mouth=0.9, chew=1, t=t, cheeks=0.25)
    # long table in front, plates being emptied
    rrect(cr, -100, 1360, W + 200, 60, 8); outline_fill(cr, (140, 95, 55), 6)
    rgb(cr, (110, 70, 40)); cr.rectangle(-100, 1420, W + 200, 600); cr.fill()
    n_eaten = int(min(15, max(0, (t - 0.1) / 0.17)))
    for k in range(5):
        px = 110 + k * 215
        plate(cr, px, 1365, 0.6)
        if k * 3 >= n_eaten - 0: pie(cr, px, 1340, 0.5)
    for k in range(6):
        fly(cr, apple, t, 0.05 + k * 0.4, 0.45, [100, 980, 160, 920, 60, 1020][k], 1300, 540, 920, 1.0, arc=260)
    # counter
    ov.append((tl("HE ATE A FEAST", 120, WH, stroke=11), 540, 210, 1, 1))
    ov.append((tl("FOR 15 PEOPLE", 150, Y, stroke=13), 540, 350, 1.0 + 0.04 * math.sin(t * 6), 1))
    ov.append((tl("...AND STAYED SKINNY", 72, GR, stroke=8), 540, 475, appear(t, 0.9), 1))
    ov.append((tl(f"{max(1, n_eaten)}/15", 90, WH, stroke=9), 900, 1240, appear(t, 0.2), 1))

# 1 name + weight
def s1(cr, t, u, ov):
    fairground(cr, W, H, 1500, t)
    scale_sign(cr, 820, 1050, 1.15)
    tarrare(cr, 400, 1820, 1.35, t=t, arms_up=0.15)
    ov.append((tl("TARRARE", 150, WH, stroke=13), 540, 230, pop(u, 0.25), 1))
    ov.append((tl("FRENCH SHOWMAN, 1780s", 72, Y, stroke=8), 540, 360, appear(t, T(1, "French") - 0.1), 1))
    tw = T(1, "weighed")
    if t > tw - 0.2: ov.append((tl("ONLY ~100 LBS", 90, GR, stroke=9), 540, 470, appear(t, tw - 0.2), 1))

# 2 corks, stones, basket of apples
def s2(cr, t, u, ov):
    fairground(cr, W, H, 1420, t)
    stage(cr, 540, 1560, 900, 170)
    tc, tsn, ta = T(2, "corks"), T(2, "stones"), T(2, "basket")
    tarrare(cr, 540, 1400, 1.0, mouth=0.85, t=t, chew=1 if t > ta else 0)
    basket(cr, 860, 1400, 0.8, n=max(0, 7 - int(max(0, t - ta) / 0.3)))
    for k in range(3): fly(cr, cork, t, tc - 0.2 + k * 0.25, 0.4, 150, 1300, 540, 870, 1.2)
    for k in range(3): fly(cr, stone, t, tsn - 0.2 + k * 0.25, 0.4, 120, 1350, 540, 870, 1.1)
    for k in range(8): fly(cr, apple, t, ta + k * 0.3, 0.4, 860, 1240, 540, 870, 0.9)
    for k, x in enumerate((90, 260, 820, 990)):
        mp(cr, x, 1960, 0.95, kind="m" if k % 2 else "f", col=[(150, 60, 50), (60, 90, 140), (90, 120, 60), (140, 110, 60)][k], stare=1.0)
    ov.append((tl("CROWDS PAID TO WATCH", 84, WH, stroke=9), 540, 210, pop(u, 0.25), 1))
    words = []
    if t > tc - 0.2: words.append("CORKS.")
    if t > tsn - 0.2: words.append("STONES.")
    if words: ov.append((tl(" ".join(words), 110, Y, stroke=11), 540, 340, 1, 1))
    if t > ta - 0.2: ov.append((tl("A BASKET OF APPLES", 84, RD, stroke=9), 540, 465, appear(t, ta - 0.2), 1))

# 3 dozen apples in his cheeks
def s3(cr, t, u, ov):
    fairground(cr, W, H, 1700, t)
    n = int(min(12, max(0, (u - 0.2) / 0.22)))
    cr.save(); cr.translate(540, 1050); cr.scale(1.9, 1.9); cr.translate(-540, -1050)
    tarrare(cr, 540, 1560, 1.0, cheeks=min(1.0, n / 9), apples=n, mouth=0.05, t=t, shock=0)
    cr.restore()
    for k in range(12):
        fly(cr, apple, t, ST[3] + 0.05 + k * 0.22, 0.3, [80, 1000][k % 2], 1500, 540, 1080, 0.9, arc=150)
    ov.append((tl("HE COULD HOLD", 100, WH, stroke=10), 540, 220, pop(u, 0.25), 1))
    ov.append((tl(f"{max(1, n)} APPLE" + ("S" if n > 1 else ""), 140, Y, stroke=12), 540, 355, 1.0 + (0.08 if n < 12 else 0), 1))
    ov.append((tl("IN HIS MOUTH (REPORTEDLY)", 60, WH, stroke=7), 540, 470, appear(t, ST[3] + 0.6), 1))

# 4 army rations
def s4(cr, t, u, ov):
    army_camp(cr, W, H, 1300, t)
    tarrare(cr, 330, 1820, 1.3, sad=1.0, t=t, mouth=0.0)
    rrect(cr, 560, 1480, 480, 40, 6); outline_fill(cr, (140, 95, 55), 5)
    for k in range(4):
        at = ST[4] + 0.3 + k * 0.3
        if t > at:
            px = 620 + k * 110; plate(cr, px, 1470, 0.35 * appear(t, at))
    ov.append((tl("HE JOINED THE ARMY", 96, WH, stroke=10), 540, 220, pop(u, 0.25), 1))
    ov.append((tl("4X RATIONS", 130, Y, stroke=12), 540, 350, appear(t, T(4, "four") - 0.2), 1))
    ts = T(4, "starving")
    if t > ts - 0.2: ov.append((tl("STILL STARVING", 84, RD, stroke=9), 540, 470, appear(t, ts - 0.2), 1))

# 5 doctors' test: pies + milk
def s5(cr, t, u, ov):
    ward(cr, W, H, 1500)
    tp, tm, tg = T(5, "meat pies"), T(5, "milk"), T(5, "gone")
    table(cr, 540, 1640, 1.1)
    tarrare(cr, 540, 1640, 1.05, mouth=0.9 if t < tg else 0.0, chew=1 if t < tg else 0, t=t)
    rrect(cr, 540 - 352, 1640 - 330, 704, 55, 8); outline_fill(cr, (140, 95, 55), 6)
    if t < tg - 0.1:
        for k, x in enumerate((215, 385, 695, 865)): milk_jug(cr, x, 1312, 0.42)
        pie(cr, 300, 1300, 0.45); pie(cr, 780, 1300, 0.45)
    else:
        for k, x in enumerate((215, 385, 695, 865)): milk_jug(cr, x, 1300 if k % 2 else 1312, 0.42, level=0.0, rot=1.5 if k % 2 else 0.0)
        plate(cr, 300, 1305, 0.45); plate(cr, 780, 1305, 0.45)
    doc_wig(cr, 120, 1500, 0.65, coat=(40, 90, 60), shock=1.0 if t > tg - 0.1 else 0.0)
    doc_wig(cr, 960, 1500, 0.65, face=-1, coat=(160, 30, 40), writing=1.0, t=t, shock=1.0 if t > tg - 0.1 else 0.0)
    ov.append((tl("2 MEAT PIES", 110, WH, stroke=11), 540, 215, appear(t, tp - 0.3), 1))
    if t > tm - 0.3: ov.append((tl("+ 4 GALLONS OF MILK", 90, Y, stroke=10), 540, 340, appear(t, tm - 0.3), 1))
    if t > tg - 0.2: ov.append((tl("ONE SITTING", 96, RD, stroke=10), 540, 465, appear(t, tg - 0.2), 1))

# 6 RE-HOOK
def s6(cr, t, u, ov):
    dark(cr, (25, 28, 45))
    glow(cr, 540, 1150, 650, 0.45, col=(1.0, 0.9, 0.6))
    general(cr, 540, 1820, 1.45, t=t, point=0.4)
    qmark(cr, 860, 1000, 1.4, a=appear(t, ST[6] + 0.4))
    ov.append((tl("BUT THE STRANGEST PART...", 86, WH, stroke=9), 540, 220, pop(u, 0.25), 1))
    tg = T(6, "generals")
    if t > tg - 0.3: ov.append((tl("WHAT THE GENERALS DID", 96, Y, stroke=10), 540, 345, appear(t, tg - 0.3), 1))
    fpill(cr, ov, t, ST[6] + 0.6)

# 7 secret papers in a box
def s7(cr, t, u, ov):
    army_camp(cr, W, H, 1300, t, dusk=0.3)
    tb, ts = T(7, "box"), T(7, "swallow")
    general(cr, 250, 1840, 1.2, point=1.0 if t > tb - 0.2 else 0.3, t=t)
    tarrare(cr, 790, 1840, 1.25, face=-1, mouth=0.95 if t > ts - 0.3 else 0.1, shock=1.0 if t < ts - 0.3 else 0, t=t)
    if t < ts:
        spy_box(cr, 480, 1150, 1.0, open_=max(0, 1 - max(0, t - (tb - 0.4)) / 0.4) if t > tb - 0.4 else 1.0,
                paper=max(0, 1 - (t - ST[7]) / 0.6) if t < tb else 0.0)
    else:
        k = min(1, (t - ts) / 0.4)
        spy_box(cr, 480 + (790 - 480) * k, 1150 - 120 * math.sin(math.pi * k) + (950 - 1150) * k, 1.0 * (1 - 0.6 * k))
    ov.append((tl("SECRET PAPERS", 120, WH, stroke=11), 540, 215, pop(u, 0.25), 1))
    if t > tb - 0.3: ov.append((tl("IN A WOODEN BOX", 96, Y, stroke=10), 540, 345, appear(t, tb - 0.3), 1))
    if t > ts - 0.2: ov.append((tl("HE SWALLOWED IT", 84, RD, stroke=9), 540, 465, appear(t, ts - 0.2), 1))

# 8 passes through in 2 days
def s8(cr, t, u, ov):
    dark(cr, (10, 25, 40))
    cr.set_source_rgba(0.3, 0.7, 1.0, 0.08); cr.set_line_width(2)
    for x in range(0, W, 60): cr.move_to(x, -600); cr.line_to(x, H + 600); cr.stroke()
    k = min(1.0, max(0.0, u / max(0.5, DURS[8] - 0.3)))
    xray_body(cr, 420, 1800, 1.6, k=k, t=t)
    hourglass(cr, 850, 1150, 1.3, k=k)
    hrs = int(48 * k)
    ov.append((tl("IT PASSED THROUGH", 100, WH, stroke=10), 540, 220, pop(u, 0.25), 1))
    ov.append((tl(f"{hrs} HOURS", 130, Y, stroke=12), 540, 350, 1, 1))
    tr = T(8, "read")
    if t > tr - 0.3: ov.append((tl("THEN THEY READ IT", 80, GR, stroke=9), 540, 470, appear(t, tr - 0.3), 1))

# 9 disguised, caught
def s9(cr, t, u, ov):
    army_camp(cr, W, H, 1300, t)
    tl_, tg, tc = T(9, "enemy lines"), T(9, "German and"), T(9, "caught")
    dashed_line(cr, -100, W + 100, 1560, t)
    walk = max(0, min(1, (t - ST[9]) / max(0.5, tc - ST[9])))
    tarrare(cr, 200 + 380 * walk, 1840, 1.15, disguise=True, run=1.0 if t < tc else 0, t=t,
            shock=1.0 if t > tc - 0.2 else 0, sweat=1.0 if t > tg - 0.2 else 0)
    if t > tl_ - 0.3:
        for k, x in enumerate((850, 1000)):
            prussian(cr, x, 1780 - k * 60, 1.0 - 0.1 * k, face=-1, point=1.0 if t > tc - 0.3 else 0.2, t=t)
    ov.append((tl("DISGUISED AS A PEASANT", 86, WH, stroke=9), 540, 215, pop(u, 0.25), 1))
    if t > tg - 0.3: ov.append((tl("HE SPOKE NO GERMAN", 92, Y, stroke=10), 540, 340, appear(t, tg - 0.3), 1))
    if t > tc - 0.2: banned_stamp(cr, 540, 1100, 1.4 * appear(t, tc - 0.2, 0.2), txt="CAUGHT")
    ov.append((tl("PRUSSIAN LINES", 54, RD, stroke=6), 170, 1610, appear(t, tl_ - 0.3), 1))

# 10 whipped, box opened, fake test
def s10(cr, t, u, ov):
    cell(cr, W, H, t)
    tw, tb, tf = T(10, "whipped"), T(10, "box"), T(10, "fake")
    tarrare(cr, 330, 1820, 1.2, sad=1.0, rope=True, t=t, sweat=1.0)
    if t < tb - 0.2:
        prussian(cr, 800, 1820, 1.2, face=-1, whip=1.0, t=t)
        whip_lines(cr, 380, 1300, t)
    else:
        prussian(cr, 800, 1820, 1.2, face=-1, point=0.5, t=t, angry=t < tf - 0.2)
        spy_box(cr, 640, 1250, 1.2, open_=1.0, paper=min(1, (t - tb + 0.2) / 0.5),
                stamp="FAKE" if t > tf - 0.2 else None)
    ov.append((tl("WHIPPED", 130, WH, stroke=12), 540, 215, appear(t, tw - 0.3), 1))
    if t > tb - 0.3: ov.append((tl("THEY WAITED FOR THE BOX", 80, Y, stroke=9), 540, 345, appear(t, tb - 0.3), 1))
    if t > tf - 0.2: ov.append((tl("IT WAS A FAKE TEST", 92, RD, stroke=10), 540, 465, appear(t, tf - 0.2), 1))

# 11 noose, let go
def s11(cr, t, u, ov):
    army_camp(cr, W, H, 1300, t, dusk=0.7)
    tl_ = T(11, "let him go")
    gallows(cr, 280, 1820, 1.15, noose=0.0 if t < tl_ - 0.2 else 1.0, cut=1.0)
    rx = 280 + 240 * 1.15
    if t < tl_ - 0.2:
        tarrare(cr, rx, 1780, 1.0, shock=1.0, rope=True, sweat=1.0, t=t)
        cr.set_source_rgb(0.78, 0.62, 0.35); cr.set_line_width(12)
        cr.move_to(rx, 1820 - 880 * 1.15); cr.line_to(rx, 1780 - 505); cr.stroke()
        cr.set_line_width(10); ellipse(cr, rx, 1780 - 488, 34, 14); cr.stroke()
    else:
        k = t - (tl_ - 0.2)
        tarrare(cr, rx + k * 500, 1780, 1.0, run=1.0, shock=1.0, t=t)
    prussian(cr, 940, 1820, 0.95, face=-1, point=0.6, t=t)
    ov.append((tl("A NOOSE AROUND HIS NECK", 84, WH, stroke=9), 540, 215, pop(u, 0.25), 1))
    if t > tl_ - 0.3: ov.append((tl("...THEN THEY LET HIM GO", 88, GR, stroke=9), 540, 345, appear(t, tl_ - 0.3), 1))

# 12 cures failed
def s12(cr, t, u, ov):
    ward(cr, W, H, 1500)
    tarrare(cr, 540, 1840, 1.05, mouth=0.8, chew=1, t=t)
    items = [("laudanum", lambda: potion(cr, 160, 1200, 0.9)),
             ("vinegar", lambda: potion(cr, 380, 1130, 0.8, col=(170, 40, 70), label="VINEGAR")),
             ("tobacco", lambda: pills(cr, 720, 1110, 1.1)),
             ("eggs", lambda: [egg(cr, 880 + (k % 3) * 60, 1220 - (k // 3) * 55, 0.9) for k in range(6)])]
    xy = [(160, 1130), (380, 1060), (720, 1110), (940, 1170)]
    for k, (w, fn) in enumerate(items):
        tw = T(12, w)
        if t > tw - 0.3:
            fn()
    tn = T(12, "Nothing")
    for k, (w, fn) in enumerate(items):
        if t > tn - 0.2: xmark(cr, xy[k][0], xy[k][1], 80, appear(t, tn - 0.2 + k * 0.08, 0.2))
    ov.append((tl("DOCTORS TRIED TO CURE HIM", 80, WH, stroke=9), 540, 215, pop(u, 0.25), 1))
    if t > tn - 0.2: ov.append((tl("NOTHING WORKED", 120, RD, stroke=11), 540, 345, appear(t, tn - 0.2), 1))

# 13 golden fork
def s13(cr, t, u, ov):
    tl_, tn = T(13, "Doctors"), T(13, "never")
    dark(cr, (35, 30, 30))
    glow(cr, 540, 1100, 520, 0.55, col=(1.0, 0.85, 0.3))
    golden_fork(cr, 540, 1080, 1.6, rot=0.3 + 0.05 * math.sin(t * 3))
    if t > tl_ - 0.3:
        doc_wig(cr, 220, 1850, 0.95, magnify=1.0, coat=(40, 90, 60))
        doc_wig(cr, 870, 1850, 0.95, face=-1, coat=(160, 30, 40), point=0.6)
    if t > tn - 0.2: xmark(cr, 540, 1080, 240, appear(t, tn - 0.2))
    ov.append((tl("\"I SWALLOWED", 100, WH, stroke=10), 540, 215, pop(u, 0.25), 1))
    ov.append((tl("A GOLDEN FORK\"", 120, Y, stroke=11), 540, 345, pop(u - 0.15, 0.25), 1))
    if t > tn - 0.2: ov.append((tl("NEVER FOUND", 96, RD, stroke=10), 540, 470, appear(t, tn - 0.2), 1))

# 14 end
def s14(cr, t, u, ov):
    army_camp(cr, W, H, 1300, t, dusk=0.4)
    tarrare(cr, 400, 1820, 1.3, mouth=0.0, t=t, arms_up=0.0)
    spy_box(cr, 790, 1250, 1.4 + 0.05 * math.sin(t * 4), open_=0.6, paper=0.5)
    qmark(cr, 820, 900, 1.2)
    ov.append((tl("WOULD YOU TRUST HIM", 100, WH, stroke=10), 540, 215, pop(u, 0.25), 1))
    ov.append((tl("WITH YOUR SECRETS?", 100, Y, stroke=10), 540, 335, pop(u - 0.15, 0.25), 1))
    tf = T(14, "Follow")
    if t > tf - 0.2: ov.append((tl("FOLLOW FOR MORE", 96, (255, 120, 150), stroke=10), 540, 460, appear(t, tf - 0.2), 1))

SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]
CAM_STYLE = {0: "punch", 6: "shake", 9: "punch", 11: "shake", 13: "push"}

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
    def boing(at, g=0.35):
        x = tt(0.25); add(fx, np.sin(2*np.pi*(300 + 400*x)*x*(1+0.3*np.sin(40*x)))*np.exp(-x*10), at, g)
    def crunch(at, g=0.3):
        x = tt(0.12); add(fx, rng.normal(0, 1, len(x)) * np.exp(-x * 35) * (0.6 + 0.4 * np.sin(2*np.pi*90*x)), at, g)
    def gulp(at, g=0.5):
        x = tt(0.3); add(fx, np.sin(2*np.pi*(220 - 300*x)*x) * np.exp(-x*8), at, g)
    def crack(at, g=0.5):
        x = tt(0.15); add(fx, rng.normal(0, 1, len(x)) * np.exp(-x * 60), at, g)
    for k in range(12): crunch(0.1 + k * 0.17, 0.25)
    for k in range(6): crunch(T(2, "corks") - 0.2 + k * 0.25 + 0.4, 0.25)
    for k in range(8): crunch(T(2, "basket") + k * 0.3 + 0.4, 0.2)
    for k in range(12): boing(ST[3] + 0.35 + k * 0.22, 0.2)
    x = tt(0.6); ching = (np.sin(2*np.pi*2093*x)+np.sin(2*np.pi*2637*x))*np.exp(-x*5)*0.25
    add(fx, boom(), ST[6], 0.6); add(fx, ching, ST[6] + 0.6, 0.5)
    gulp(T(7, "swallow") + 0.35, 0.7)
    add(fx, boom(), T(9, "caught") - 0.2, 0.7)
    for k in range(4): crack(T(10, "whipped") + k * 0.3, 0.45)
    add(fx, boom(), T(10, "fake") - 0.2, 0.5)
    add(fx, boom(), ST[11], 0.6); add(fx, clang(), T(11, "let him go") - 0.2, 0.6)
    add(fx, boom(), T(12, "Nothing") - 0.2, 0.5)
    add(fx, ching, ST[13] + 0.1, 0.6); add(fx, boom(), T(13, "never") - 0.2, 0.5)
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
