"""Last Flag Standing: country flag balls bounce inside a ring of breakable blocks; last one inside wins.
python3 laststand.py cfg.json            -> render video to cfg['out']
"""
import sys, os, json, math, random, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

W, H, FPS = 1080, 1920, 30
CX, CY = 540.0, 930.0
BR = 46.0          # ball radius
SUB = 4

def make_walls(shape, R, pieces_per_side, hp, rot):
    if shape == "circle": n_sides = 40; per = 1
    elif shape == "hex": n_sides = 6; per = pieces_per_side
    elif shape == "oct": n_sides = 8; per = max(2, pieces_per_side - 2)
    else: n_sides = 4; per = pieces_per_side + 2
    verts = [(CX + R * math.cos(rot + 2 * math.pi * i / n_sides), CY + R * math.sin(rot + 2 * math.pi * i / n_sides)) for i in range(n_sides)]
    segs = []
    for i in range(n_sides):
        a, b = verts[i], verts[(i + 1) % n_sides]
        for k in range(per):
            p = (a[0] + (b[0] - a[0]) * k / per, a[1] + (b[1] - a[1]) * k / per)
            q = (a[0] + (b[0] - a[0]) * (k + 1) / per, a[1] + (b[1] - a[1]) * (k + 1) / per)
            segs.append((p, q))
    S = np.array([[p[0], p[1], q[0], q[1]] for p, q in segs], float)
    return S, np.full(len(segs), hp, int)

def simulate(cfg, record=True):
    rng = random.Random(cfg["seed"])
    n = len(cfg["names"])
    S, HP = make_walls(cfg["shape"], cfg["R"], cfg["pieces"], cfg["hp"], cfg["rot"])
    hp0 = HP.copy()
    A0 = S[:, :2] - [CX, CY]; B0 = S[:, 2:] - [CX, CY]
    def walls_at(tm):
        a = cfg["spin"] * tm; c, s_ = math.cos(a), math.sin(a)
        Rm = np.array([[c, -s_], [s_, c]])
        A = A0 @ Rm.T + [CX, CY]; B = B0 @ Rm.T + [CX, CY]
        return A, B, B - A
    A, B, D = walls_at(0); L2 = (D ** 2).sum(1)
    pos = np.array([[CX + rng.uniform(-200, 200), CY + rng.uniform(-220, 120)] for _ in range(n)])
    for _ in range(200):  # spread out
        for i in range(n):
            for j in range(i + 1, n):
                d = pos[j] - pos[i]; dd = np.hypot(*d)
                if dd < 2.2 * BR: pos[j] += d / (dd + 1e-6) * 3; pos[i] -= d / (dd + 1e-6) * 3
    vel = np.array([[math.cos(a) * 900, math.sin(a) * 900] for a in [rng.uniform(0, 6.283) for _ in range(n)]])
    alive = np.ones(n, bool); out_t = np.full(n, -1.0)
    teams = cfg.get("teams") or list(range(n))
    def nteams(): return len(set(teams[k] for k in np.where(alive)[0]))
    cool = np.zeros((n, len(S)))
    g = cfg["g"]; vmin = cfg["vmin"]; rout = cfg["R"] + 2 * BR
    frames = []; events = []
    dt = 1.0 / (FPS * SUB); t = 0.0; end = None
    maxT = 45.0
    while t < maxT:
        for _ in range(SUB):
            t += dt
            A, B, D = walls_at(t)
            vel[:, 1] += g * dt
            pos += vel * dt
            cool -= dt
            # ball-ball
            idx = np.where(alive)[0]
            for a_ in range(len(idx)):
                for b_ in range(a_ + 1, len(idx)):
                    i, j = idx[a_], idx[b_]
                    d = pos[j] - pos[i]; dd = math.hypot(d[0], d[1])
                    if dd < 2 * BR and dd > 1e-6:
                        nrm = d / dd; o = (2 * BR - dd) / 2
                        pos[i] -= nrm * o; pos[j] += nrm * o
                        rv = np.dot(vel[j] - vel[i], nrm)
                        if rv < 0: vel[i] += rv * nrm; vel[j] -= rv * nrm
            # walls
            for i in idx:
                P = pos[i]
                tt = np.clip(((P - A) * D).sum(1) / L2, 0, 1)
                C = A + D * tt[:, None]
                dv = P - C; dist = np.hypot(dv[:, 0], dv[:, 1])
                hits = np.where((dist < BR) & (HP > 0))[0]
                for s in hits:
                    nrm = dv[s] / (dist[s] + 1e-9)
                    # normal should point toward the centre side
                    if np.dot(nrm, np.array([CX, CY]) - C[s]) < 0: nrm = -nrm
                    pos[i] = C[s] + nrm * BR
                    wv = cfg["spin"] * np.array([-(C[s][1] - CY), C[s][0] - CX])
                    vn = np.dot(vel[i] - wv, nrm)
                    if vn < 0:
                        vel[i] -= 2 * vn * nrm
                        ang = rng.uniform(-0.18, 0.18); c_, s_ = math.cos(ang), math.sin(ang)
                        vel[i] = np.array([vel[i][0] * c_ - vel[i][1] * s_, vel[i][0] * s_ + vel[i][1] * c_])
                        sp = math.hypot(*vel[i])
                        if sp < vmin: vel[i] *= vmin / sp
                    if cool[i, s] <= 0:
                        cool[i, s] = 0.12
                        dmg = 2 if t > cfg["sudden"] else 1
                        HP[s] = max(0, HP[s] - dmg)
                        events.append(("hit", t, i, int(s), float(C[s][0]), float(C[s][1]), int(HP[s])))
                        if HP[s] == 0: events.append(("break", t, i, int(s)))
                if nteams() > 1 and math.hypot(P[0] - CX, P[1] - CY) > rout:
                    alive[i] = False; out_t[i] = t; events.append(("out", t, i))
                    HP[:] = hp0; events.append(("heal", t))
            if nteams() <= 1 and end is None:
                end = t
        if record: frames.append((pos.copy(), alive.copy(), HP.copy(), cfg["spin"] * t))
        if end is not None and t > end + 3.2: break
    winner = int(np.where(alive)[0][0]) if nteams() == 1 else None
    return dict(frames=frames, events=events, end=end, winner=winner, out_t=out_t.tolist(), segs=S, hp0=hp0)

def quick(cfg):
    r = simulate(cfg, record=False)
    if r["end"] is None or r["winner"] is None: return None
    outs = sorted(x for x in r["out_t"] if x > 0)
    return dict(end=r["end"], duel=r["end"] - outs[-2] if len(outs) >= 2 else 0, first=outs[0])

# ------------------------------------------------------------------ render
def render(cfg):
    import cairocffi as cairo
    from PIL import Image
    from flags import flag_surface
    from textlib import text_layer, put, ANTON, ARCHIVO
    sim = simulate(cfg)
    names = cfg["names"]; n = len(names)
    labels = [nm.split('#')[0] for nm in names]; teams = cfg.get("teams") or list(range(n))
    FL = [flag_surface(nm, 128) for nm in names]
    FS = [flag_surface(nm, 80) for nm in names]
    end = sim["end"]; win = sim["winner"]
    NF = len(sim["frames"])
    th = cfg["theme"]
    S = sim["segs"]; hp0 = sim["hp0"]
    breaks = {e[3]: e[1] for e in sim["events"] if e[0] == "break"}
    outs = {e[2]: e[1] for e in sim["events"] if e[0] == "out"}
    hits = [e for e in sim["events"] if e[0] == "hit"]
    TL = {}
    def tl(txt, size, col=(255, 255, 255), font=ANTON, stroke=8, maxw=1000):
        k = (txt, size, col, font, stroke)
        if k not in TL: TL[k] = text_layer(txt, size, col, font, maxw=maxw, stroke=stroke)
        return TL[k]
    bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c0 = cairo.Context(bg)
    gr = cairo.LinearGradient(0, 0, 0, H)
    gr.add_color_stop_rgb(0, *[v / 255 for v in th["top"]]); gr.add_color_stop_rgb(1, *[v / 255 for v in th["bot"]])
    c0.set_source(gr); c0.paint()
    c0.set_source_rgba(1, 1, 1, 0.04); c0.set_line_width(2)
    for x in range(0, W, 60): c0.move_to(x, 0); c0.line_to(x, H); c0.stroke()
    for y in range(0, H, 60): c0.move_to(0, y); c0.line_to(W, y); c0.stroke()
    rg = cairo.RadialGradient(CX, CY, 50, CX, CY, cfg["R"] + 80)
    rg.add_color_stop_rgba(0, 1, 1, 1, 0.10); rg.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    c0.set_source(rg); c0.arc(CX, CY, cfg["R"] + 80, 0, 2 * math.pi); c0.fill()
    bg.flush()
    acc = th["accent"]
    def seg_col(h, h0):
        f = h / h0
        if f > 0.67: return (1, 1, 1)
        if f > 0.34: return (1, 0.82, 0.25)
        return (1, 0.35, 0.25)
    tmp = cfg["tmp"]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp + "v.mp4"], stdin=subprocess.PIPE)
    for fi in range(NF):
        t = (fi + 1) / FPS
        pos, alive, HPf, rot = sim["frames"][fi]
        cR, sR = math.cos(rot), math.sin(rot)
        def rp(x, y): return CX + (x - CX) * cR - (y - CY) * sR, CY + (x - CX) * sR + (y - CY) * cR
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
        cr.set_source_surface(bg); cr.paint()
        # walls
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for s in range(len(S)):
            x0, y0 = rp(S[s][0], S[s][1]); x1, y1 = rp(S[s][2], S[s][3])
            if HPf[s] > 0:
                c = seg_col(HPf[s], hp0[s])
                cr.set_line_width(26); cr.set_source_rgba(c[0], c[1], c[2], 0.25); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()
                cr.set_line_width(15); cr.set_source_rgb(*c); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()
            elif s in breaks and t - breaks[s] < 0.8:
                k = (t - breaks[s]) / 0.8
                mx, my = (x0 + x1) / 2, (y0 + y1) / 2; ox, oy = mx - CX, my - CY; ol = math.hypot(ox, oy)
                for j in range(3):
                    fx = mx + (x1 - x0) * (j - 1) / 3 + ox / ol * 120 * k; fy = my + (y1 - y0) * (j - 1) / 3 + oy / ol * 120 * k + 300 * k * k
                    cr.set_source_rgba(1, 0.4, 0.25, 1 - k); cr.set_line_width(12); cr.move_to(fx - 10, fy); cr.line_to(fx + 10, fy + 4); cr.stroke()
        # hit rings
        for e in hits:
            d = t - e[1]
            if d < 0: break
            if d < 0.2:
                cr.set_source_rgba(1, 1, 1, 0.8 * (1 - d / 0.2)); cr.set_line_width(4); cr.arc(e[4], e[5], 10 + 50 * d / 0.2, 0, 2 * math.pi); cr.stroke()
        # winner zoom
        wz = 0.0
        if end is not None and t > end + 0.3: wz = min(1.0, (t - end - 0.3) / 0.6)
        for i in range(n):
            x, y = pos[i]
            if not alive[i] and i != win:
                if y > H + 200: continue
            r = BR
            if i == win and wz > 0:
                x = x + (CX - x) * wz; y = y + (CY - y) * wz; r = BR * (1 + 2.6 * wz)
            cr.set_source_rgba(0, 0, 0, 0.35); cr.arc(x + 5, y + 7, r, 0, 2 * math.pi); cr.fill()
            cr.save(); cr.translate(x - r, y - r); cr.scale(2 * r / 128, 2 * r / 128); cr.set_source_surface(FL[i]); cr.paint(); cr.restore()
            cr.set_source_rgb(1, 1, 1); cr.set_line_width(4 + 4 * wz * (i == win)); cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
        # bottom roster
        cols = (n // 2) if cfg.get("teams") else min(n, 5); rows = (n + cols - 1) // cols
        for i in range(n):
            rx = 540 + (i % cols - (cols - 1) / 2) * 170; ry = 1590 + (i // cols) * 130
            out = i in outs and t >= outs[i]
            cr.save(); cr.translate(rx - 40, ry - 40); cr.set_source_surface(FS[i]); cr.paint_with_alpha(0.25 if out else 1.0); cr.restore()
            cr.set_source_rgba(1, 1, 1, 0.3 if out else 1); cr.set_line_width(3); cr.arc(rx, ry, 40, 0, 2 * math.pi); cr.stroke()
            if out:
                cr.set_source_rgb(1, 0.25, 0.25); cr.set_line_width(8)
                cr.move_to(rx - 26, ry - 26); cr.line_to(rx + 26, ry + 26); cr.move_to(rx + 26, ry - 26); cr.line_to(rx - 26, ry + 26); cr.stroke()
        surf.flush()
        a = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
        img = Image.fromarray(a[:, :, [2, 1, 0, 3]], "RGBA")
        n_alive = int(alive.sum())
        put(img, tl(cfg["headline"], 92, (255, 255, 255), stroke=9), 540, 150)
        if t < 3.0:
            put(img, tl(cfg.get("pick", "PICK ONE NOW"), 70, tuple(acc), stroke=7), 540, 265, 1 + 0.05 * math.sin(t * 8))
        elif end is None or t < end:
            if cfg.get("teams"):
                tn = cfg["team_names"]; ca = sum(1 for k in range(n) if alive[k] and teams[k] == 0); cb = sum(1 for k in range(n) if alive[k] and teams[k] == 1)
                close = ca == 1 and cb == 1
                put(img, tl(f"{tn[0]} {ca} - {cb} {tn[1]}", 70, tuple(acc) if close else (255, 255, 255), stroke=7), 540, 265, 1 + (0.06 * math.sin(t * 10) if close else 0))
            else:
                txt = "FINAL TWO" if n_alive == 2 else f"{n_alive} LEFT"
                put(img, tl(txt, 70, tuple(acc) if n_alive == 2 else (255, 255, 255), stroke=7), 540, 265, 1 + (0.06 * math.sin(t * 10) if n_alive == 2 else 0))
        for i, ot in outs.items():
            if i != win and 0 <= t - ot < 1.1 and (end is None or t < end + 0.25):
                put(img, tl((f"-1 {labels[i]}" if cfg.get("teams") else f"{names[i]} IS OUT"), 78, (255, 90, 80), stroke=8), 540, 1460, 1.25 - 0.25 * min(1, (t - ot) / 0.12))
        if end is not None and t > end + 0.3:
            k = min(1, (t - end - 0.3) / 0.2)
            put(img, tl((f"{labels[win]} WIN!" if cfg.get("teams") else f"{names[win]} WINS!"), 120, tuple(acc), stroke=11), 540, 1430, 1.4 - 0.4 * k)
            if t > end + 1.0: put(img, tl(cfg.get("cta", "COMMENT YOUR COUNTRY"), 70, (255, 255, 255), stroke=7), 540, 1870 - 60, alpha=min(1, (t - end - 1.0) / 0.3))
        ff.stdin.write(np.asarray(img.convert("RGB")).tobytes())
    ff.stdin.close(); ff.wait()
    DUR = NF / FPS
    # ---------------- audio
    SR = 44100; N = int(DUR * SR) + SR; mix = np.zeros(N, np.float32); rng = np.random.default_rng(cfg["seed"])
    def add(s, at, g=1.0):
        i = int(at * SR)
        if 0 <= i < N: j = min(N, i + len(s)); mix[i:j] += s[:j - i] * g
    def tt(d): return np.arange(int(d * SR)) / SR
    scale = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
    base = cfg["key"]
    for k, e in enumerate(hits):
        f = 440 * 2 ** ((base + scale[k % len(scale)] - 69) / 12)
        x = tt(0.45)
        note = (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x) + 0.12 * np.sin(6 * np.pi * f * x)) * np.exp(-x * 7) * np.minimum(1, x / 0.004)
        dens = sum(1 for h in hits if abs(h[1] - e[1]) < 0.15)
        add(note.astype(np.float32), e[1], 0.32 / math.sqrt(dens))
    for e in sim["events"]:
        if e[0] == "break":
            x = tt(0.25); add((rng.normal(0, 1, len(x)) * np.exp(-x * 25) * 0.5 + np.sin(2 * np.pi * 180 * x) * np.exp(-x * 20) * 0.4).astype(np.float32), e[1], 0.6)
        if e[0] == "out":
            x = tt(0.5); add((np.convolve(rng.normal(0, 1, len(x)), np.ones(30) / 30, "same") * np.sin(np.pi * x / 0.5) * 1.5).astype(np.float32), e[1], 0.6)
    if end is not None:
        x = tt(2.0)
        fan = sum(np.sin(2 * np.pi * 440 * 2 ** ((base + 12 + d - 69) / 12) * x) * 0.25 for d in (0, 4, 7, 12)) * np.exp(-x * 1.5)
        add(fan.astype(np.float32), end + 0.3, 0.9)
        x = tt(0.9); add((np.sin(2 * np.pi * (70 * np.exp(-x * 3)) * x) * np.exp(-x * 5) * 1.2).astype(np.float32), end + 0.3, 0.8)
    beat = 60 / 112; tm = 0.0
    while tm < (end or DUR):
        x = tt(0.25); add((np.sin(2 * np.pi * (60 * np.exp(-x * 8) + 40) * x) * np.exp(-x * 12) * 0.5).astype(np.float32), tm, 0.5)
        x = tt(0.05); add((rng.normal(0, 1, len(x)) * np.exp(-x * 90) * 0.15).astype(np.float32), tm + beat / 2, 0.6)
        tm += beat
    mix = np.tanh(mix * 1.1) * 0.9
    fade = np.clip((DUR - np.arange(N) / SR) / 0.4, 0, 1); mix *= fade
    pcm = (mix[:int(DUR * SR)] * 32767).astype(np.int16)
    w = wave.open(tmp + "a.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp + "v.mp4", "-i", tmp + "a.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", cfg["out"]], check=True)
    return dict(winner=labels[win], end=end, dur=DUR)

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    print(json.dumps(render(cfg)))
