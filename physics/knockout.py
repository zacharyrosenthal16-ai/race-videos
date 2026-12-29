"""Crusher Knockout: python3 physics/knockout.py COWBOYS GIANTS [seed]
3 balls per team; a press slams in the middle; any ball it catches is knocked out; last team with a ball wins."""
import os, sys, math, random, subprocess, functools, json, wave
import numpy as np, cv2, cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "race")); sys.path.insert(0, os.path.join(REPO, "history", "lib"))
from flags import TEAMS
from textkit import text_layer, ANTON
A, B = sys.argv[1].upper(), sys.argv[2].upper(); SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 7
W, H, FPS, SUB = 1080, 1920, 30, 8
CX, CY, R, HW, BR = 540.0, 1010.0, 430.0, 95.0, 40.0
REST = R + 30; SWEEP, HOLD, RETR, WIND = 0.16, 0.12, 0.45, 0.35
PER = 3
# ---------------- simulation ----------------
class S:
    def __init__(s, rng):
        s.p = []; s.v = []; s.team = []; s.alive = []
        for k in range(2 * PER):
            while True:
                a = rng.uniform(0, 6.283); rr = rng.uniform(80, R - BR - 20)
                x, y = CX + math.cos(a) * rr, CY + math.sin(a) * rr
                if abs(x - CX) > HW + BR + 10 and all(math.hypot(x - q[0], y - q[1]) > 2.4 * BR for q in s.p): break
            b = rng.uniform(0, 6.283); s.p.append([x, y]); s.v.append([math.cos(b) * 720, math.sin(b) * 720])
            s.team.append(0 if k < PER else 1); s.alive.append(True)
        s.p = np.array(s.p); s.v = np.array(s.v); s.alive = np.array(s.alive)
    def copy(s):
        n = S.__new__(S); n.p = s.p.copy(); n.v = s.v.copy(); n.team = s.team; n.alive = s.alive.copy(); return n
slams = []
def plate_off(t):
    off = REST
    for tc in slams:
        if tc - SWEEP - WIND <= t < tc - SWEEP: off = REST + 40 * math.sin((t - (tc - SWEEP - WIND)) / WIND * 1.5708)
        elif tc - SWEEP <= t < tc: u = (t - (tc - SWEEP)) / SWEEP; off = (REST + 40) * (1 - u * u)
        elif tc <= t < tc + HOLD: off = 0
        elif tc + HOLD <= t < tc + HOLD + RETR: u = (t - tc - HOLD) / RETR; off = REST * (1 - (1 - u) ** 2)
    return off
def step(s, t, rng, plates=True):
    dt = 1 / FPS / SUB
    for k in range(SUB):
        tt = t + k * dt; off = plate_off(tt) if plates else REST
        idx = np.where(s.alive)[0]
        s.p[idx] += s.v[idx] * dt
        for a_ in range(len(idx)):
            for b_ in range(a_ + 1, len(idx)):
                i, j = idx[a_], idx[b_]; d = s.p[j] - s.p[i]; dd = math.hypot(*d)
                if 1e-6 < dd < 2 * BR:
                    nrm = d / dd; o = (2 * BR - dd) / 2; s.p[i] -= nrm * o; s.p[j] += nrm * o
                    rv = np.dot(s.v[j] - s.v[i], nrm)
                    if rv < 0: s.v[i] += rv * nrm; s.v[j] -= rv * nrm
        for i in idx:
            dx, dy = s.p[i] - [CX, CY]; d = math.hypot(dx, dy)
            if d > R - BR:
                nx, ny = dx / d, dy / d; s.p[i] = [CX + nx * (R - BR), CY + ny * (R - BR)]
                vn = s.v[i][0] * nx + s.v[i][1] * ny
                if vn > 0:
                    s.v[i] -= 2 * vn * np.array([nx, ny]); ang = rng.uniform(-0.2, 0.2)
                    c, sn = math.cos(ang), math.sin(ang); s.v[i] = [s.v[i][0] * c - s.v[i][1] * sn, s.v[i][0] * sn + s.v[i][1] * c]
            if plates and off < R and abs(s.p[i][0] - CX) < HW + BR and abs(s.p[i][1] - CY) > off - BR and off < 5:
                sg = 1 if s.p[i][0] > CX else -1; s.p[i][0] = CX + sg * (HW + BR)
                if s.v[i][0] * sg < 0: s.v[i][0] = -s.v[i][0]
        for i in idx:
            sp = math.hypot(*s.v[i]); s.v[i] *= 1 + (720 / sp - 1) * 0.05
            if abs(s.v[i][0]) < 0.45 * sp: s.v[i][0] *= 1.03
def inband(s): return [i for i in np.where(s.alive)[0] if abs(s.p[i][0] - CX) < HW - BR * 0.3]
def nearest(s): return min(abs(s.p[i][0] - CX) - HW - BR for i in np.where(s.alive)[0])
def run():
    rng = random.Random(SEED); st = S(rng); frames = []; events = []
    t = 0.0; last = 0.6; k = 0
    def counts(s): return [sum(1 for i in range(2 * PER) if s.alive[i] and s.team[i] == tm) for tm in (0, 1)]
    plan_misses = {0, 2, 5}  # extra near misses during the 1v1 come from the loop below
    while True:
        ca, cb = counts(st)
        if ca == 0 or cb == 0: break
        if ca == 1 and cb == 1:
            want = "miss" if events.count("miss11") < 3 else "hit"
        else:
            want = "miss" if k in plan_misses else "hit"
        target = None
        if want == "hit":
            target = 0 if ca > cb else 1 if cb > ca else rng.choice([0, 1])
        gap = max(1.05, 1.9 - k * 0.09)
        tmin = last + gap; tmax = tmin + 1.2
        snap = st.copy(); fr = len(frames); tt = fr / FPS; best = None
        lr = random.Random(); lr.setstate(rng.getstate())
        while tt < tmax:
            step(snap, tt, lr, plates=True); tt += 1 / FPS
            if tt < tmin: continue
            ib = inband(snap)
            if want == "miss":
                if not ib:
                    d = nearest(snap)
                    if 2 < d < 45: sc = 100 - d
                    else: continue
                else: continue
            else:
                if len(ib) == 1 and st.team[ib[0]] == target: sc = 200 - abs(snap.p[ib[0]][1] - CY) * 0.1
                else: continue
            if best is None or sc > best[0]: best = (sc, round(tt * FPS) / FPS)
        if best is None:
            last += 0.3; continue
        tc = best[1]; slams.append(tc)
        # real sim to tc
        while len(frames) < round(tc * FPS):
            t = len(frames) / FPS; step(st, t, rng); frames.append((st.p.copy(), st.alive.copy(), plate_off((len(frames) + 1) / FPS)))
        ib = inband(st); popped = []
        if want == "hit":
            for i in ib: st.alive[i] = False; popped.append(i)
        ca2, cb2 = counts(st)
        kind = "hit" if popped else "miss"
        if ca == 1 and cb == 1 and not popped: events.append("miss11")
        events.append(kind)
        frames[-1] = (frames[-1][0], frames[-1][1], frames[-1][2], ("slam", popped))
        print(f"slam {k} t={tc:.2f} {kind} popped={popped} score={ca2}-{cb2}", file=sys.stderr)
        last = tc; k += 1
        if k > 40: break
    end = len(frames) / FPS
    for _ in range(int(3.4 * FPS)):
        t = len(frames) / FPS; step(st, t, rng); frames.append((st.p.copy(), st.alive.copy(), plate_off((len(frames) + 1) / FPS)))
    ca, cb = counts(st); win = 0 if ca > 0 else 1
    return frames, end, win
frames, END, WIN = run()
if os.environ.get('DRY'): print('DRY', SEED, round(END,2), slams[0] if slams else None); sys.exit(0)
NF = len(frames)
TEAMN = [A, B]
# ---------------- render ----------------
@functools.lru_cache(None)
def tl(txt, size, color=(255, 255, 255), glow=None, maxw=1000):
    return np.asarray(text_layer(txt, size, color=color, fpath=ANTON, maxw=maxw, glow=glow)).astype(np.float32) / 255.0
def blend(fr, layer, cx, cy, alpha=1.0, scale=1.0):
    if scale != 1.0: layer = cv2.resize(layer, None, fx=scale, fy=scale)
    h, w = layer.shape[:2]; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
    L = layer[ya - y0:yb - y0, xa - x0:xb - x0]; a = L[..., 3:4] * alpha
    reg = fr[ya:yb, xa:xb].astype(np.float32) / 255.0
    fr[ya:yb, xa:xb] = np.clip((reg * (1 - a) + L[..., :3] * a) * 255, 0, 255).astype(np.uint8)
def tcol(name):
    p, q, ab = TEAMS[name]; p = [v / 255 for v in p]; q = [v / 255 for v in q]
    import colorsys
    def bright(c):
        h, s_, v = colorsys.rgb_to_hsv(*c)
        return list(colorsys.hsv_to_rgb(h, min(1, s_ * 1.1), max(v, 0.72))) if v < 0.72 and s_ > 0.25 else ([0.75, 0.77, 0.8] if v < 0.3 else c)
    return bright(p), bright(q), ab
TC = [tcol(A), tcol(B)]
yy, xx = np.mgrid[0:H, 0:W]; dd = np.sqrt((xx - CX) ** 2 + (yy - CY) ** 2) / 1100
pa = np.array(TEAMS[A][0]) / 255; pb = np.array(TEAMS[B][0]) / 255
BG = np.clip(np.stack([(np.where(xx < CX, pa[c], pb[c]) * 40 + 10) * (1 - dd * 0.7) for c in (2, 1, 0)], -1), 0, 255).astype(np.uint8)
def ball(cr, x, y, r, tm, a=1.0):
    p, q, ab = TC[tm]
    cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(*p, a); cr.fill()
    cr.arc(x, y, r * 0.86, 0, 2 * math.pi); cr.set_line_width(r * 0.16); cr.set_source_rgba(*q, a); cr.stroke()
    cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(r * (0.85 if len(ab) <= 2 else 0.62))
    e = cr.text_extents(ab); cr.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1]); cr.text_path(ab)
    cr.set_source_rgba(0, 0, 0, a); cr.set_line_width(max(2, r * 0.08)); cr.stroke_preserve(); cr.set_source_rgba(1, 1, 1, a); cr.fill()
def plate(cr, face, top):
    s = -1 if top else 1; ph = 78; y0 = face + s * ph; ya, yb = min(face, y0), max(face, y0)
    if top: cr.rectangle(CX - 26, ya - 95, 52, 95)
    else: cr.rectangle(CX - 26, yb, 52, 95)
    g = cairo.LinearGradient(CX - 26, 0, CX + 26, 0); g.add_color_stop_rgb(0, .35, .37, .42); g.add_color_stop_rgb(.5, .9, .92, .96); g.add_color_stop_rgb(1, .35, .37, .42)
    cr.set_source(g); cr.fill()
    cr.rectangle(CX - HW, ya, 2 * HW, ph); g = cairo.LinearGradient(0, ya, 0, yb)
    g.add_color_stop_rgb(0, .55, .58, .64); g.add_color_stop_rgb(.5, .32, .34, .39); g.add_color_stop_rgb(1, .2, .21, .25); cr.set_source(g); cr.fill()
    sy = face - 18 if top else face
    cr.save(); cr.rectangle(CX - HW, sy, 2 * HW, 18); cr.clip(); cr.set_source_rgb(1, .78, .05); cr.paint(); cr.set_source_rgb(.05, .05, .05)
    for k in range(-12, 12):
        x = CX - HW + k * 28; cr.move_to(x, sy + 18); cr.line_to(x + 14, sy + 18); cr.line_to(x + 32, sy); cr.line_to(x + 18, sy); cr.close_path(); cr.fill()
    cr.restore()
pops = {}; slam_frames = []
for fi, f in enumerate(frames):
    if len(f) > 3: slam_frames.append(fi); [pops.__setitem__(i, fi) for i in f[3][1]]
def score_at(fi):
    al = frames[fi][1]; return [sum(1 for i in range(2 * PER) if al[i] and (i < PER) == (tm == 0)) for tm in (0, 1)]
def draw(fi):
    t = fi / FPS; pos, alive, off = frames[fi][0], frames[fi][1], frames[fi][2]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    shake = (0, 0)
    for sf in slam_frames:
        if 0 <= fi - sf < 4: m = (4 - (fi - sf)) * 5; shake = (random.uniform(-m, m), random.uniform(-m, m))
    cr.translate(*shake)
    cr.set_line_width(7); cr.set_source_rgba(.9, .93, 1, 1); cr.arc(CX, CY, R, 0, 2 * math.pi); cr.stroke()
    endk = max(0.0, min(1.0, (t - END - 0.3) / 0.6)) if t > END else 0
    for i in range(2 * PER):
        tm = 0 if i < PER else 1; x, y = pos[i]
        if alive[i]:
            r = BR
            if endk > 0: r = BR * (1 + 0.8 * endk)
            ball(cr, x, y, r, tm)
        elif i in pops and fi - pops[i] < 12:
            u = (fi - pops[i]) / 12; p, q, ab = TC[tm]
            for k in range(10):
                a = k * 0.628; d = 20 + 90 * u
                cr.arc(x + math.cos(a) * d, y + math.sin(a) * d, 7 * (1 - u) + 1, 0, 2 * math.pi); cr.set_source_rgba(*p, 1 - u); cr.fill()
            cr.arc(x, y, BR * (1 + u), 0, 2 * math.pi); cr.set_line_width(5); cr.set_source_rgba(1, 1, 1, 1 - u); cr.stroke()
    plate(cr, CY - off, True); plate(cr, CY + off, False)
    for sf in slam_frames:
        if 0 <= fi - sf < 5:
            k = 1 - (fi - sf) / 5; cr.set_source_rgba(1, 1, .85, k); cr.rectangle(CX - HW - 30, CY - 4, 2 * HW + 60, 8); cr.fill()
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data())
    al = a[..., 3:4].astype(np.float32) / 255.0
    fr = np.clip(BG * (1 - al) + a[..., :3], 0, 255).astype(np.uint8)
    fr = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
    blend(fr, tl(f"{A} vs {B}", 92, (255, 255, 255), (0, 0, 0)), 540, 150)
    ca, cb = score_at(fi)
    if t < 2.5:
        blend(fr, tl("LAST BALL STANDING WINS", 62, (255, 215, 60), (0, 0, 0)), 540, 265, scale=1 + 0.04 * math.sin(t * 8))
    elif t < END:
        close = ca == 1 and cb == 1
        sc = 1.0
        for sf in slam_frames:
            if 0 <= fi - sf < 6 and frames[sf][3][1]: sc = 1 + 0.2 * (1 - (fi - sf) / 6)
        blend(fr, tl(f"{A} {ca} - {cb} {B}", 76, (255, 215, 60) if close else (255, 255, 255), (0, 0, 0)), 540, 265, scale=sc)
    # roster
    for tm in (0, 1):
        for k in range(PER):
            i = tm * PER + k; rx = 540 + (k - 1) * 120 + (-200 if tm == 0 else 200) * 0; ry = 1600 + tm * 110
            rx = (180 if tm == 0 else 720) + k * 90; ry = 1620
    for fi2 in slam_frames:
        if 0 <= fi - fi2 < 30 and frames[fi2][3][1]:
            who = TEAMN[0 if frames[fi2][3][1][0] < PER else 1]
            blend(fr, tl(f"-1 {who}", 80, (255, 90, 80), (0, 0, 0)), 540, 1760, scale=1.25 - 0.25 * min(1, (fi - fi2) / 4))
    if t > END + 0.3:
        k = min(1, (t - END - 0.3) / 0.2)
        blend(fr, tl(f"{TEAMN[WIN]} WIN!", 120, (255, 215, 60), (0, 0, 0)), 540, 1745, scale=1.4 - 0.4 * k)
        if t > END + 1.0: blend(fr, tl("WHO WINS FOR REAL? COMMENT", 64, (255, 255, 255), (0, 0, 0)), 540, 1862, alpha=min(1, (t - END - 1) / 0.3))
    return fr
out = os.path.join(REPO, "videos", f"knockout_{A.lower()}_{B.lower()}.mp4"); tmp = f"/tmp/ko_{A}_{B}"
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp + "v.mp4"], stdin=subprocess.PIPE)
for fi in range(NF): p.stdin.write(draw(fi).tobytes())
p.stdin.close(); p.wait()
# ---------------- audio (tonal only, no noise) ----------------
SR = 44100; T = NF / FPS; N = int(SR * T); mix = np.zeros(N)
def add(sig, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: mix[i:j] += sig[:j - i] * g
def tt(d): return np.arange(int(SR * d)) / SR
def clang():
    x = tt(0.8); return np.tanh(sum(np.sin(2 * np.pi * f * x) * a for f, a in [(180, 1), (431, .6), (797, .4), (1210, .3)]) * np.exp(-x * 6) * 1.5)
def thump():
    x = tt(0.35); return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(40 + 110 * np.exp(-x * 30)) / SR) * np.exp(-x * 8))
def hum(d):
    x = tt(d); f = 120 + 500 * (x / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * (x / d) ** 1.5 * 0.5
def pop(f):
    x = tt(0.3); return (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 1.5 * x)) * np.exp(-x * 12)
def swish():
    x = tt(0.3); f = 1500 * np.exp(-x * 8) + 300; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / 0.3) * 0.5
for sf in slam_frames:
    tc = sf / FPS; add(hum(0.5), tc - 0.5, 0.25); add(clang(), tc, 0.5); add(thump(), tc, 0.7)
    if frames[sf][3][1]: add(pop(700), tc + 0.02, 0.6); add(pop(520), tc + 0.1, 0.4)
    else: add(swish(), tc - 0.1, 0.4)
beat = 60 / 110; x = 0.0; kk = 0
while x < END:
    add(thump(), x, 0.25); kk += 1; x += beat * (1 if x < END * 0.6 else 0.5)
xx_ = tt(2.2); fan = sum(np.sin(2 * np.pi * 440 * 2 ** ((60 + d - 69) / 12) * xx_) * 0.25 for d in (0, 4, 7, 12)) * np.exp(-xx_ * 1.3)
add(fan, END + 0.3, 1.0)
mix = np.tanh(mix * 1.1); mix = mix / np.abs(mix).max() * 0.9
w = wave.open(tmp + "a.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp + "v.mp4", "-i", tmp + "a.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
print("RESULT " + json.dumps(dict(file=out, winner=TEAMN[WIN], end=round(END, 2), dur=round(T, 2))))
