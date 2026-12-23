import os as _os
import math, os, random, subprocess, sys, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
ANTON = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "fonts", "Anton-Regular.ttf")
ARCHIVO = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "fonts", "ArchivoBlack-Regular.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
OUT = os.path.dirname(os.path.abspath(__file__))

RED = (255, 45, 45)
GREEN = (156, 255, 87)
WHITE = (245, 245, 240)
AMBER = (255, 190, 60)
BG = (10, 12, 18)

@functools.lru_cache(None)
def font(path, size):
    return ImageFont.truetype(path, size)

def ease_out(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def ease_back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

# ---------- precomputed overlays ----------
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2)
VIG = np.clip(1.15 - d * 0.75, 0.25, 1.0)[..., None].astype(np.float32)
rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 9, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(6)]

def finish(img, f, shake=0.0):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    a = a * VIG + GRAIN[f % 6]
    a = np.clip(a, 0, 255).astype(np.uint8)
    if shake > 0:
        dx = int(random.Random(f).uniform(-shake, shake)); dy = int(random.Random(f + 99).uniform(-shake, shake))
        a = np.roll(np.roll(a, dx, 1), dy, 0)
    return a

# ---------- text ----------
@functools.lru_cache(None)
def text_layer(txt, size, color=WHITE, fpath=ANTON, maxw=920, stroke=0, glow=None, lh=1.05):
    f = font(fpath, size)
    words = txt.split(" "); lines = []; cur = ""
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for w_ in words:
        test = (cur + " " + w_).strip()
        if tmp.textlength(test, font=f) <= maxw or not cur: cur = test
        else: lines.append(cur); cur = w_
    lines.append(cur)
    asc, desc = f.getmetrics(); lhpx = int(size * lh * 1.18)
    pad = 60
    lw = int(max(tmp.textlength(l, font=f) for l in lines))
    im = Image.new("RGBA", (lw + pad * 2, lhpx * len(lines) + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = pad + (lw - tmp.textlength(l, font=f)) / 2
        dr.text((x, pad + i * lhpx), l, font=f, fill=color, stroke_width=stroke, stroke_fill=(0, 0, 0))
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for i, l in enumerate(lines):
            x = pad + (lw - tmp.textlength(l, font=f)) / 2
            gd.text((x, pad + i * lhpx), l, font=f, fill=glow + (255,))
        g = g.filter(ImageFilter.GaussianBlur(22))
        g.alpha_composite(im); im = g
    return im

def put(img, layer, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if abs(scale - 1) > 0.01:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
    if alpha < 0.99:
        layer = layer.copy(); a = layer.getchannel("A").point(lambda v: int(v * alpha)); layer.putalpha(a)
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

def pop(img, layer, cx, cy, t, t0, dur=0.35, alpha=1.0):
    if t < t0: return
    p = (t - t0) / dur
    put(img, layer, cx, cy, scale=0.6 + 0.4 * ease_back(p) if p < 1 else 1.0, alpha=min(1, p * 2.5) * alpha)

def tag(img, t):
    l = text_layer("PART 1", 46, BG, ARCHIVO, stroke=0)
    dr = ImageDraw.Draw(img)
    w = l.width - 120 + 50
    x0, y0 = W / 2 - w / 2, 190
    dr.rounded_rectangle((x0, y0, x0 + w, y0 + 78), 39, fill=GREEN)
    put(img, l, W / 2, y0 + 39 - 2)

# ---------- figures ----------
def person(dr, x, ground, h, phase, col=(5, 6, 9), zombie=False):
    s = h / 100.0
    lean = 10 * s if not zombie else 9 * s
    hip = (x, ground - 48 * s)
    sh = (x + lean, ground - 82 * s)
    hd = (x + lean * 1.25, ground - 94 * s)
    lw = int(6.5 * s) + 1
    sw = math.sin(phase)
    for sgn in (1, -1):
        kx = hip[0] + sgn * sw * 14 * s; fx = hip[0] + sgn * sw * 26 * s
        dr.line([hip, (kx + 6 * s, ground - 24 * s), (fx, ground)], fill=col, width=lw, joint="curve")
    dr.line([hip, sh], fill=col, width=int(11 * s) + 1)
    if zombie:
        for sgn in (1, -1):
            dr.line([(sh[0], sh[1] + 3 * s), (sh[0] + 30 * s, sh[1] + 4 * s + sgn * 3 * s + math.sin(phase * 0.5 + sgn) * 3 * s)], fill=col, width=int(5 * s) + 1)
    else:
        for sgn in (1, -1):
            dr.line([sh, (sh[0] - sgn * sw * 20 * s, sh[1] + 16 * s), (sh[0] - sgn * sw * 30 * s + 8 * s, sh[1] + 4 * s)], fill=col, width=lw, joint="curve")
    r = 8.5 * s
    dr.ellipse((hd[0] - r, hd[1] - r, hd[0] + r, hd[1] + r), fill=col)
    return hd, r

# ---------- scenes ----------
def scene_hook(t, f):
    img = Image.new("RGBA", (W, H), BG + (255,))
    pulse = (math.sin(t * math.pi * 2 * 1.6) + 1) / 2
    ov = Image.new("RGBA", (W, H), (200, 0, 0, int(40 + 90 * pulse)))
    img.alpha_composite(ov)
    dr = ImageDraw.Draw(img)
    # rotating beacon beams
    for k in range(2):
        ang = t * 3.2 + k * math.pi
        cx, cy = W / 2, 120
        pts = [(cx, cy), (cx + math.cos(ang - 0.18) * 2600, cy + abs(math.sin(ang - 0.18)) * 2600), (cx + math.cos(ang + 0.18) * 2600, cy + abs(math.sin(ang + 0.18)) * 2600)]
        beam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(beam).polygon(pts, fill=(255, 60, 40, 45))
        img.alpha_composite(beam)
    tag(img, t)
    pop(img, text_layer("A ZOMBIE OUTBREAK JUST STARTED.", 150, WHITE, maxw=900, glow=RED), W / 2, 760, t, 0.0)
    pop(img, text_layer("YOU'RE STUCK AT THE AIRPORT.", 118, GREEN, maxw=900), W / 2, 1180, t, 1.45)
    return finish(img, f, shake=10 if t < 0.5 or 1.45 < t < 1.8 else 3)

FLIGHTS = [("08:40", "MIAMI", "B12"), ("08:55", "DENVER", "C4"), ("09:10", "ATLANTA", "A7"), ("09:25", "CHICAGO", "B3"),
           ("09:40", "DALLAS", "D9"), ("09:50", "SEATTLE", "C11"), ("10:05", "BOSTON", "A2"), ("10:20", "PHOENIX", "D5")]

def scene_board(t, f):
    img = Image.new("RGBA", (W, H), (8, 9, 14, 255))
    dr = ImageDraw.Draw(img)
    tag(img, t)
    x0, x1, y0 = 70, W - 70, 640
    dr.rounded_rectangle((x0 - 10, y0 - 130, x1 + 10, y0 + len(FLIGHTS) * 92 + 30), 24, fill=(18, 20, 26), outline=(40, 44, 54), width=4)
    fh = font(MONO, 40); fr = font(MONO, 44)
    dr.text((x0 + 20, y0 - 100), "TIME   DESTINATION   GATE  STATUS", font=fh, fill=(140, 150, 165))
    for i, (tm, dest, gate) in enumerate(FLIGHTS):
        y = y0 + i * 92
        mine = i == 0
        if mine:
            dr.rectangle((x0, y - 8, x1, y + 70), fill=(40, 34, 10))
        flip_t = 2.35 + i * 0.16
        cancelled = t >= flip_t
        flipping = flip_t - 0.08 <= t < flip_t + 0.06
        dr.text((x0 + 20, y + 6), tm, font=fr, fill=AMBER)
        dr.text((x0 + 185, y + 6), dest, font=fr, fill=AMBER)
        dr.text((x0 + 555, y + 6), gate, font=fr, fill=AMBER)
        if flipping:
            dr.rectangle((x0 + 690, y + 4, x1 - 16, y + 62), fill=(60, 60, 64))
        elif cancelled:
            dr.text((x0 + 700, y + 6), "CANCEL", font=fr, fill=RED)
        else:
            dr.text((x0 + 700, y + 6), "ON TIME", font=fr, fill=(110, 230, 120))
    if t < 2.2:
        pop(img, text_layer("GATE B12. YOUR FLIGHT IS ON TIME.", 96, WHITE, maxw=900), W / 2, 1600, t, 0.1)
    else:
        pop(img, text_layer("THEN EVERY FLIGHT GETS CANCELLED.", 96, RED, maxw=900, glow=(120, 0, 0)), W / 2, 1600, t, 2.2)
    return finish(img, f, shake=6 if 2.35 < t < 3.8 else 0)

def scene_terminal(t, f):
    img = Image.new("RGBA", (W, H), BG + (255,))
    dr = ImageDraw.Draw(img)
    vx, vy = W / 2, 900
    # ceiling/floor gradient
    for y in range(0, H, 8):
        k = abs(y - vy) / H
        c = int(14 + 60 * k)
        dr.rectangle((0, y, W, y + 8), fill=(c // 2, c // 2 + 4, c))
    # perspective lines
    for i in range(-6, 7):
        dr.line([(vx, vy), (vx + i * 380, H)], fill=(40, 48, 60), width=3)
        dr.line([(vx, vy), (vx + i * 380, 0)], fill=(30, 34, 44), width=2)
    # ceiling lights flicker
    for k in range(7):
        z = ((k + t * 0.6) % 7) / 7
        y = vy - (vy - 60) * z ** 1.6; hw = 30 + 260 * z ** 1.6
        if y < 640: continue
        on = random.Random(int(t * 12) * 13 + k).random() > 0.18
        dr.rectangle((vx - hw, y - 6 - 10 * z, vx + hw, y + 6), fill=(230, 235, 255) if on else (60, 60, 70))
    # back wall
    dr.rectangle((vx - 90, vy - 120, vx + 90, vy + 60), fill=(26, 30, 40))
    # red alarm wash
    a = int(60 + 60 * (math.sin(t * 9) + 1) / 2)
    img.alpha_composite(Image.new("RGBA", (W, H), (190, 0, 0, a)))
    dr = ImageDraw.Draw(img)
    # zombie approaching from vanishing point
    zp = ease_out(max(0, (t - 1.9) / 3.6))
    zh = 110 + 640 * zp
    zground = vy + 60 + (H - 330 - vy - 60) * zp
    hd, r = person(dr, vx - zh * 0.08, zground, zh, t * 3.0, col=(4, 6, 5), zombie=True)
    if zp > 0.02:
        er = max(3, r * 0.22)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        for ex in (-0.35, 0.35):
            gd.ellipse((hd[0] + ex * r - er * 3, hd[1] - er * 3, hd[0] + ex * r + er * 3, hd[1] + er * 3), fill=GREEN + (160,))
        glow = glow.filter(ImageFilter.GaussianBlur(10)); img.alpha_composite(glow)
        dr = ImageDraw.Draw(img)
        for ex in (-0.35, 0.35):
            dr.ellipse((hd[0] + ex * r - er, hd[1] - er, hd[0] + ex * r + er, hd[1] + er), fill=GREEN)
    # runners crossing in foreground
    for k in range(6):
        sp = 1000 + 160 * k
        x = -250 + t * sp - k * 260
        if x > W + 300 or x < -300: continue
        hh = 430 + 50 * (k % 3)
        person(dr, x, H - 90 - 50 * (k % 2), hh, t * 14 + k, col=(2, 2, 4))
    band = Image.new("RGBA", (W, 700), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
    for y in range(700): bd.line([(0, y), (W, y)], fill=(0, 0, 0, int(215 * (1 - y / 700) ** 0.8)))
    img.alpha_composite(band)
    if t < 1.9:
        pop(img, text_layer("PEOPLE START RUNNING.", 110, WHITE, maxw=900), W / 2, 420, t, 0.1)
    else:
        pop(img, text_layer("SOMEONE BY SECURITY IS... BITING.", 104, GREEN, maxw=900, glow=(20, 80, 0)), W / 2, 420, t, 1.9)
    tag(img, t)
    return finish(img, f, shake=4 + 8 * zp)

OPTS = [("A", "HIDE IN THE COCKPIT OF YOUR PLANE"), ("B", "BARRICADE YOURSELF IN DUTY FREE"), ("C", "SPRINT OUT ONTO THE TARMAC")]

def scene_choice(t, f):
    img = Image.new("RGBA", (W, H), (12, 8, 10, 255))
    beat = (t % 0.75) / 0.75
    img.alpha_composite(Image.new("RGBA", (W, H), (160, 0, 0, int(70 * (1 - beat) ** 3))))
    dr = ImageDraw.Draw(img)
    tag(img, t)
    pop(img, text_layer("YOU HAVE 10 SECONDS.", 112, RED, maxw=940, glow=(110, 0, 0)), W / 2, 360, t, 0.05)
    pop(img, text_layer("WHERE DO YOU GO?", 112, WHITE, maxw=940), W / 2, 500, t, 0.55)
    for i, (letter, txt) in enumerate(OPTS):
        t0 = 1.1 + i * 0.4
        if t < t0: continue
        p = ease_out((t - t0) / 0.4)
        y = 720 + i * 230
        xo = (1 - p) * W
        dr = ImageDraw.Draw(img)
        dr.rounded_rectangle((70 + xo, y, W - 70 + xo, y + 190), 34, fill=(24, 26, 34), outline=(70, 76, 92), width=4)
        dr.rounded_rectangle((100 + xo, y + 30, 230 + xo, y + 160), 26, fill=GREEN)
        put(img, text_layer(letter, 100, BG, ARCHIVO), 165 + xo, y + 92)
        put(img, text_layer(txt, 50, WHITE, ARCHIVO, maxw=700, lh=0.95), 615 + xo, y + 95)
    # countdown
    if t >= 2.6:
        n = 10 - int((t - 2.6) / 0.62)
        n = max(n, 1)
        frac = ((t - 2.6) % 0.62) / 0.62
        cx, cy, R = W / 2, 1530, 120
        dr = ImageDraw.Draw(img)
        dr.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(60, 20, 24), width=16)
        dr.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * (1 - frac), fill=RED, width=16)
        put(img, text_layer(str(n), 130, WHITE), cx, cy - 4, scale=1.0 + 0.25 * (1 - ease_out(frac * 3)))
    return finish(img, f, shake=3 if t > 2.6 else 0)

def scene_end(t, f):
    img = Image.new("RGBA", (W, H), (4, 4, 6, 255))
    dr = ImageDraw.Draw(img)
    # glitch bars
    if t < 0.35:
        rr = random.Random(f)
        for _ in range(14):
            y = rr.randint(0, H); dr.rectangle((0, y, W, y + rr.randint(4, 40)), fill=rr.choice([RED, GREEN, (40, 40, 50)]))
    pop(img, text_layer("ONLY ONE OF THESE KEEPS YOU ALIVE.", 112, WHITE, maxw=900), W / 2, 640, t, 0.3)
    pul = 1 + 0.04 * math.sin(t * 8) if t > 1.6 else 1
    if t >= 1.3:
        p = (t - 1.3) / 0.35
        put(img, text_layer("COMMENT A, B OR C", 118, GREEN, maxw=1000, glow=(30, 120, 0)), W / 2, 1050, scale=(0.6 + 0.4 * ease_back(p) if p < 1 else pul), alpha=min(1, p * 2.5))
    pop(img, text_layer("MOST VOTES DECIDES PART 2", 64, (200, 200, 210), ARCHIVO, maxw=880), W / 2, 1330, t, 2.1)
    tag(img, t)
    return finish(img, f, shake=14 if t < 0.35 else 0)

SCENES = [("s1", scene_hook, 3.6), ("s2", scene_board, 5.4), ("s3", scene_terminal, 5.6), ("s4", scene_choice, 9.0), ("s5", scene_end, 4.4)]

def render(name, fn, dur, only_frames=None):
    n = int(round(dur * FPS))
    if only_frames is not None:
        for tt in only_frames:
            Image.fromarray(fn(tt, int(tt * FPS))).save(f"{OUT}/preview_{name}_{tt:.1f}.jpg", quality=85)
        return
    tmp = f"{OUT}/{name}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(fn(i / FPS, i)[..., :3].tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"{OUT}/{name}.mp4")
    else:
        sys.exit(f"render failed {name}")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "preview":
        picks = {"s1": [2.5], "s2": [1.5, 3.9], "s3": [1.0, 5.4], "s4": [5.0], "s5": [3.0]}
        for name, fn, dur in SCENES:
            render(name, fn, dur, picks[name])
    else:
        which = sys.argv[2:] or [s[0] for s in SCENES]
        for name, fn, dur in SCENES:
            if name in which:
                render(name, fn, dur); print("done", name, flush=True)
