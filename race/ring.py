import math, os, subprocess, sys, wave, colorsys, random
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import sim3
from textlib import text_layer, put, ANTON, ARCHIVO
CFG = json.load(open(sys.argv[1]))

W, H, FPS = 1080, 1920, 30
RADII = sim3.RADII; NR = len(RADII); S = 0.68; R0 = 6.0
HP = [int(CFG['base'] * 3.4 ** i) for i in range(NR)]
SD = CFG['sd']
P, G, O, rec = sim3.run(HP, 240, CFG['grow'], CFG['gain'], (SD * 3 + 1, SD * 3 + 41, SD * 3 + 81), record=True, tmax=24)
ORDER = sorted([(x.done or 99, n) for x, n in ((P, "P"), (G, "G"), (O, "O"))])
WIN = ORDER[0][0]; SECOND = ORDER[1][0]; THIRD = ORDER[2][0]; MARGIN = SECOND - WIN; MARGIN3 = THIRD - WIN if THIRD < 99 else 0
print("order", ORDER, "margin", MARGIN, "frames", len(rec))
COL = {"P": (255, 64, 140), "G": (80, 230, 120), "O": (255, 150, 40)}
NAME = {"P": "SPLITS", "G": "GROWS", "O": "SPEEDS"}
CY = {"P": 545, "G": 995, "O": 1445}
ARENA = {"P": P, "G": G, "O": O}
RCOL = [tuple(int(c * 255) for c in colorsys.hsv_to_rgb(0.58 + i * 0.06, 0.55, 1.0)) for i in range(NR)]
SIM_END = len(rec) / FPS - 0.1
S0, S1, SLOW = WIN - 0.4, (THIRD if THIRD < 99 else SECOND) + 0.08, 0.25
OFF = 2.5
V1 = S0 + (S1 - S0) / SLOW
def sim_t(vt):
    vt = vt + OFF
    return vt if vt < S0 else (S0 + (vt - S0) * SLOW if vt < V1 else S1 + (vt - V1))
def vid_t(st): return (st if st < S0 else (S0 + (st - S0) / SLOW if st < S1 else V1 + (st - S1))) - OFF
NF = int(vid_t(SIM_END) * FPS)
rr = random.Random(5)
SH = {k: [(bt, kk, [(rr.uniform(0, 6.283), rr.uniform(90, 280), rr.uniform(-5, 5)) for _ in range(30)]) for (bt, kk) in ARENA[k].breaks] for k in ARENA}
def last_hit(ar, t):
    lh = [h[0] for h in ar.hits if h[0] <= t]
    return lh[-1] if lh else -9

def rings(img, dr, gd, key, k, hp, t):
    cx, cy = 540, CY[key]; ar = ARENA[key]; since = t - last_hit(ar, t)
    for i in range(k, NR):
        R = (RADII[i] + 5) * S
        jig = 2 * math.sin(t * 80) if (i == k and since < 0.08) else 0
        c = RCOL[i] if i != k else tuple(min(255, int(v * 0.8 + 60 * max(0, 1 - since / 0.15))) for v in RCOL[i])
        dr.ellipse((cx - R - jig, cy - R - jig, cx + R + jig, cy + R + jig), outline=c, width=7 if i == k else 5)
        if i == k: gd.ellipse(((cx - R) / 4, (cy - R) / 4, (cx + R) / 4, (cy + R) / 4), outline=c, width=2)
    for bt, kk, lst in SH[key]:
        dt = t - bt
        if dt < 0 or dt > 1.0: continue
        fade = 1 - dt; R = RADII[kk] * S; c = tuple(int(v * fade) for v in RCOL[kk])
        for a, sp, spin in lst:
            d = R + sp * dt; px, py = cx + math.cos(a) * d, cy + math.sin(a) * d + 200 * dt * dt
            ang = a + math.pi / 2 + spin * dt; L = 9
            dr.line([(px - math.cos(ang) * L, py - math.sin(ang) * L), (px + math.cos(ang) * L, py + math.sin(ang) * L)], fill=c, width=5)
    if k < NR:
        put(img, text_layer(f"{max(0, int(math.ceil(hp[k])))}", 36, (255, 255, 255), ARCHIVO, stroke=4), cx, cy - RADII[k] * S - 26)

def at(st):
    x = st * FPS - 1; i = int(max(0, min(len(rec) - 2, math.floor(x)))); f = max(0.0, min(1.0, x - i))
    return rec[i], rec[i + 1], f, i

def frame(fi):
    vt = (fi + 1) / FPS; t = sim_t(vt); slow = S0 <= t < S1
    r0, r1, f, ri = at(t); src = r1 if f > 0.5 else r0
    img = Image.new("RGBA", (W, H), (7, 7, 12, 255)); glow = Image.new("RGB", (W // 4, H // 4)); dr = ImageDraw.Draw(img); gd = ImageDraw.Draw(glow)
    # pink
    rings(img, dr, gd, "P", src["pk"], src["php"], t)
    m = min(len(r0["pp"]), len(r1["pp"])); pp = r1["pp"].copy(); pp[:m] = r0["pp"][:m] * (1 - f) + r1["pp"][:m] * f
    cy = CY["P"]; rd = R0 * S
    for x, y in pp:
        X, Y = 540 + x * S, cy + y * S
        if -10 < X < W + 10 and -10 < Y < H + 10: dr.ellipse((X - rd, Y - rd, X + rd, Y + rd), fill=COL["P"])
    for x, y in pp[::max(1, len(pp) // 300)]: gd.ellipse(((540 + x * S) / 4 - 2, (cy + y * S) / 4 - 2, (540 + x * S) / 4 + 2, (cy + y * S) / 4 + 2), fill=COL["P"])
    # green
    rings(img, dr, gd, "G", src["gk"], src["ghp"], t)
    gx = r0["gp"][0] * (1 - f) + r1["gp"][0] * f; gr = (r0["gr"][0] * (1 - f) + r1["gr"][0] * f) * S; cy = CY["G"]
    X, Y = 540 + gx[0] * S, cy + gx[1] * S
    if G.done and t > G.done:
        fa = max(0.0, 1 - (t - G.done) / 0.4); Y = cy + (Y - cy) * 0.3
        gr = gr * (0.4 + 0.6 * fa) if fa > 0 else 0
    if gr > 0: dr.ellipse((X - gr, Y - gr, X + gr, Y + gr), fill=COL["G"]); gr > 0 and dr.ellipse((X - gr * 0.55, Y - gr * 0.6, X - gr * 0.1, Y - gr * 0.15), fill=(160, 255, 190))
    gd.ellipse((X / 4 - gr / 4 - 3, Y / 4 - gr / 4 - 3, X / 4 + gr / 4 + 3, Y / 4 + gr / 4 + 3), outline=(50, 160, 80), width=3)
    filling = src["gk"] < NR and r1["gr"][0] >= RADII[src["gk"]] - 1.6
    # orange
    rings(img, dr, gd, "O", src["ok"], src["ohp"], t)
    cy = CY["O"]
    for back in range(3, -1, -1):
        j = ri - back
        if j < 0 or rec[j]["osx"] < 4: continue
        tr = rec[j]["ot"]
        if len(tr) > 1:
            a_ = 1 - back / 4; c = tuple(int(v * a_) for v in COL["O"])
            dr.line([(540 + x * S, cy + y * S) for x, y in tr], fill=c, width=max(3, int(7 * a_)), joint="curve")
            gd.line([((540 + x * S) / 4, (cy + y * S) / 4) for x, y in tr], fill=c, width=2)
    if src["osx"] < 4:
        ox = r0["op"][0] * (1 - f) + r1["op"][0] * f; oy = r0["op"][1] * (1 - f) + r1["op"][1] * f
    else: ox, oy = r1["op"]
    X, Y = 540 + ox * S, cy + oy * S; orr = 10
    dr.ellipse((X - orr, Y - orr, X + orr, Y + orr), fill=COL["O"]); gd.ellipse((X / 4 - 4, Y / 4 - 4, X / 4 + 4, Y / 4 + 4), fill=COL["O"])
    g = glow.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    a = np.asarray(img.convert("RGB")).astype(np.int16) + (np.asarray(g).astype(np.int16) * 1.3).astype(np.int16)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    # header
    put(img, text_layer("SPLITS", 74, COL["P"], stroke=5), 215, 105); put(img, text_layer("GROWS", 74, COL["G"], stroke=5), 540, 105); put(img, text_layer("SPEEDS", 74, COL["O"], stroke=5), 870, 105)
    won = t >= WIN
    dr2 = ImageDraw.Draw(img)
    for key, cx in (("P", 215), ("G", 540), ("O", 870)):
        nw = CFG['wins'][key] + (1 if (key == ORDER[0][1] and won) else 0)
        ND = CFG['to_win']
        for j in range(ND):
            x = cx + (j - (ND - 1) / 2) * 40; y = 178; rr_ = 13
            if j == nw - 1 and key == ORDER[0][1] and won:
                pp_ = min(1.0, (t - WIN) / 0.25); rr_ = 15 * (1 + 0.6 * math.sin(pp_ * math.pi))
            if j < nw: dr2.ellipse((x - rr_, y - rr_, x + rr_, y + rr_), fill=COL[key])
            else: dr2.ellipse((x - 13, y - 13, x + 13, y + 13), outline=(110, 110, 125), width=4)
    if won:
        put(img, text_layer(CFG['win_text'], 58, (255, 230, 60), stroke=5), 540, 262)
    elif vt < 3.0:
        put(img, text_layer(CFG['round_text'], 48, (255, 255, 255), ARCHIVO, stroke=5), 540, 262)
    elif vt < 6.5:
        if int(vt * 2) % 2 == 0: put(img, text_layer(CFG['story_text'], 46, (255, 230, 60), ARCHIVO, stroke=5), 540, 262)
    else:
        put(img, text_layer(CFG['round_text'], 46, (200, 200, 215), ARCHIVO, stroke=5), 540, 262)
    # side stats
    stats = {"P": ("BALLS", f"{int(round(r0['pc'] * (1 - f) + r1['pc'] * f)):,}"), "G": ("SIZE", f"{gr / S / R0:.1f}x"), "O": ("SPEED", f"{src['osx']:.1f}x")}
    for key in ("P", "G", "O"):
        cy = CY[key]; lab, val = stats[key]; k = src[key.lower() + "k"]
        put(img, text_layer(lab, 28, (170, 170, 185), ARCHIVO), 105, cy - 55); put(img, text_layer(val, 54 if len(val) < 7 else 42, COL[key]), 105, cy + 5)
        put(img, text_layer("RINGS", 28, (170, 170, 185), ARCHIVO), W - 105, cy - 55); put(img, text_layer(f"{NR - k}", 84, COL[key]), W - 105, cy + 12)
    if filling and int(t * 6) % 2 == 0: put(img, text_layer("FILLS THE RING!", 30, (255, 255, 255), ARCHIVO, stroke=4), 105, CY["G"] + 70)
    if slow: put(img, text_layer("PHOTO FINISH", 64, (255, 230, 60), stroke=6), 540, 1690)
    # results
    places = {}
    for pos, (dt_, key) in enumerate(ORDER):
        if t >= dt_ and dt_ < 99: places[key] = pos
    LAB = ["1ST", "2ND", "3RD"]
    for key, pos in places.items():
        cy = CY[key]
        txt = "WINNER!" if pos == 0 else (f"2ND  (+{MARGIN:.2f}s)" if pos == 1 else f"3RD  (+{MARGIN3:.2f}s)")
        put(img, text_layer(txt, 90 if pos == 0 else 58, (255, 255, 255) if pos == 0 else COL[key], stroke=6, glow=COL[key] if pos == 0 else None), 540, cy)
    if t >= S1 + 0.35:
        p = min(1, (t - S1 - 0.35) / 0.3)
        band = Image.new("RGBA", (W, 150), (255, 255, 255, int(235 * p))); img.alpha_composite(band, (0, 1655))
        put(img, text_layer(CFG["next_text"], 62, (10, 10, 14)), 540, 1705, alpha=p); put(img, text_layer("FOLLOW SO YOU DON'T MISS IT", 44, (180, 30, 90), ARCHIVO), 540, 1765, alpha=p)
    out = np.asarray(img.convert("RGB"))
    if WIN <= t < WIN + 0.03: out = np.clip(out.astype(np.int16) + 90, 0, 255).astype(np.uint8)
    return out

def audio():
    SR = 44100; T = NF / FPS; n = int(T * SR); out = np.zeros(n); V = vid_t
    def mtof(m): return 440 * 2 ** ((m - 69) / 12)
    def note(f, at, g, dec=4.0, dur=1.0):
        m = int(dur * SR); tt = np.arange(m) / SR
        s = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 8)) * np.exp(-tt * dec); s[:60] *= np.linspace(0, 1, 60)
        i = int(at * SR); j = min(n, i + m)
        if 0 <= i < n: out[i:j] += s[:j - i] * g
    t = 0.0
    while t < V(S0):
        m = int(0.15 * SR); tt = np.arange(m) / SR
        k = np.sin(2 * np.pi * (60 * np.exp(-tt * 20) + 45) * tt) * np.exp(-tt * 18)
        i = int(t * SR); out[i:i + m] += k[:max(0, n - i)][:m] * 0.45
        t += max(0.26, 0.55 - t * 0.022)
    sc = {"P": [72, 74, 76, 79, 81, 84, 86], "G": [55, 57, 59, 62, 64, 67, 69], "O": [64, 67, 69, 72, 74, 76, 79]}
    for key, ar in ARENA.items():
        for (bt, kk) in ar.breaks: note(mtof(sc[key][kk]), V(bt), 0.4)
    lastb = -1
    for (bt, c, dmg) in O.hits:
        if bt > S0 or bt - lastb < 0.04: continue
        lastb = bt; f0 = 300 * min(8, math.sqrt(dmg)) ** 0.8; m = int(0.05 * SR); tt = np.arange(m) / SR
        i = int(V(bt) * SR)
        if i < 0: continue
        out[i:i + m] += (np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 60))[:max(0, n - i)] * 0.18
    for (bt, c, dmg) in G.hits[::2]:
        if bt > S0: continue
        m = int(0.1 * SR); tt = np.arange(m) / SR; i = int(V(bt) * SR)
        if i < 0: continue
        out[i:i + m] += (np.sin(2 * np.pi * (110 * np.exp(-tt * 10) + 50) * tt) * np.exp(-tt * 25))[:max(0, n - i)] * 0.15
    hb = V(S0)
    while hb < V(S1):
        for dd, g in ((0, 0.6), (0.18, 0.4)):
            m = int(0.2 * SR); tt = np.arange(m) / SR; i = int((hb + dd) * SR)
            out[i:i + m] += (np.sin(2 * np.pi * 45 * tt) * np.exp(-tt * 18))[:max(0, n - i)] * g
        hb += 0.8
    for kk, nn in enumerate([60, 64, 67, 72, 76, 79, 84]): note(mtof(nn), V(S1) + kk * 0.05, 0.3, dec=1.3, dur=1.8)
    out = out / np.max(np.abs(out)) * 0.9
    d = np.int16(np.stack([out, out], 1) * 32767)
    w = wave.open(CFG["tmp"] + "a.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes()); w.close()

if __name__ == "__main__":
    if sys.argv[2:3] == ["preview"]:
        ts = [0.3, 4.0, 8.0, 11.0, vid_t(WIN) - 0.3, vid_t(WIN) + 0.3, vid_t(min(THIRD, SECOND + 0.5)) + 0.2, vid_t(SIM_END) - 0.2]
        ims = [Image.fromarray(frame(min(NF - 1, int(s * FPS)))).resize((270, 480)) for s in ts]
        Sh = Image.new("RGB", (270 * len(ims), 480)); [Sh.paste(im, (i * 270, 0)) for i, im in enumerate(ims)]; Sh.save(CFG["tmp"] + "sheet.jpg")
    else:
        audio()
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", CFG["tmp"] + "v.tmp.mp4"], stdin=subprocess.PIPE)
        for fi in range(NF): p.stdin.write(frame(fi).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(CFG["tmp"] + "v.tmp.mp4", CFG["tmp"] + "v.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", CFG["tmp"] + "v.mp4", "-i", CFG["tmp"] + "a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", CFG["out"]], check=True)
