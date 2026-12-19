import math
import numpy as np

FPS = 30
R0 = 6.0
RADII = [70, 105, 140, 175, 210, 245, 275]
CAP = 1800

class Split:
    def __init__(self, hp, speed, seed):
        self.rng = np.random.default_rng(seed)
        a = self.rng.uniform(0, 2 * np.pi)
        self.p = np.array([[0.0, 0.0]]); self.v = np.array([[math.cos(a), math.sin(a)]]) * speed
        self.w = np.array([1.0]); self.hp = list(hp); self.hp0 = list(hp); self.k = 0
        self.breaks = []; self.hits = []; self.done = None
    def frame(self, t0):
        sub = 6; dt = 1 / FPS / sub
        for s in range(sub):
            t = t0 + (s + 1) * dt
            self.p += self.v * dt
            if self.k >= len(RADII): continue
            R = RADII[self.k]
            d = np.hypot(self.p[:, 0], self.p[:, 1]); n = self.p / np.maximum(d, 1e-6)[:, None]
            vn = (self.v * n).sum(1); hit = (d >= R - R0) & (vn > 0)
            if not hit.any(): continue
            idx = np.where(hit)[0]
            self.v[idx] -= 2 * vn[idx, None] * n[idx]; self.p[idx] = n[idx] * (R - R0 - 0.3)
            dmg = float(self.w[idx].sum()); self.hp[self.k] -= dmg; self.hits.append((t, len(idx), dmg))
            room = max(0, CAP - len(self.p))
            if len(idx) > room: self.w[idx[room:]] *= 2.0
            src = idx[:room]
            th = self.rng.uniform(0.3, 0.7, len(src)) * self.rng.choice([-1, 1], len(src))
            c, s_ = np.cos(th), np.sin(th); vv = self.v[src]
            nv = np.stack([vv[:, 0] * c - vv[:, 1] * s_, vv[:, 0] * s_ + vv[:, 1] * c], 1)
            self.p = np.concatenate([self.p, self.p[src]]); self.v = np.concatenate([self.v, nv]); self.w = np.concatenate([self.w, self.w[src]])
            if self.hp[self.k] <= 0:
                self.breaks.append((t, self.k)); self.k += 1
                if self.k >= len(RADII): self.done = t

class Speed:
    def __init__(self, hp, speed, gain, seed, power=2.0):
        r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi)
        self.x, self.y = 0.0, 0.0; self.vx, self.vy = math.cos(a) * speed, math.sin(a) * speed
        self.v0 = speed; self.gain = gain; self.power = power; self.rng = r
        self.hp = list(hp); self.hp0 = list(hp); self.k = 0; self.breaks = []; self.hits = []; self.done = None
        self.trail = []
    def speedx(self): return math.hypot(self.vx, self.vy) / self.v0
    def frame(self, t0):
        sp = math.hypot(self.vx, self.vy)
        sub = max(6, int(math.ceil(sp / FPS / 3.0)))
        dt = 1 / FPS / sub
        pts = []
        for s in range(sub):
            t = t0 + (s + 1) * dt
            self.x += self.vx * dt; self.y += self.vy * dt
            if self.k < len(RADII):
                R = RADII[self.k]; d = math.hypot(self.x, self.y)
                if d >= R - R0:
                    nx, ny = self.x / d, self.y / d; vn = self.vx * nx + self.vy * ny
                    if vn > 0:
                        self.vx -= 2 * vn * nx; self.vy -= 2 * vn * ny
                        # small random deflection so it doesn't lock into a pattern
                        ang = self.rng.uniform(-0.12, 0.12); c, s_ = math.cos(ang), math.sin(ang)
                        self.vx, self.vy = self.vx * c - self.vy * s_, self.vx * s_ + self.vy * c
                        self.x, self.y = nx * (R - R0 - 0.3), ny * (R - R0 - 0.3)
                        dmg = (math.hypot(self.vx, self.vy) / self.v0) ** self.power
                        self.hp[self.k] -= dmg; self.hits.append((t, 1, dmg))
                        self.vx *= self.gain; self.vy *= self.gain
                        if self.hp[self.k] <= 0:
                            self.breaks.append((t, self.k)); self.k += 1
                            if self.k >= len(RADII): self.done = t
            if s % max(1, sub // 24) == 0: pts.append((self.x, self.y))
        self.trail = pts

def run(hp, speed, gain, seed, tmax=22, record=False, power=2.0):
    A = Split(hp, speed, seed); B = Speed(hp, speed, gain, seed + 50, power)
    rec = []; end = None; t = 0.0
    for fi in range(int(tmax * FPS)):
        A.frame(t); B.frame(t); t += 1 / FPS
        if record: rec.append((A.p.copy(), A.k, list(A.hp), float(A.w.sum()), (B.x, B.y), list(B.trail), B.k, list(B.hp), B.speedx()))
        first = min([x for x in (A.done, B.done) if x is not None], default=None)
        if first is not None and end is None: end = max(A.done or 0, B.done or 0) if (A.done and B.done) else first + 2.5
        if A.done and B.done: end = min(end, max(A.done, B.done) + 1.8)
        if end is not None and t >= end: break
    return A, B, rec

if __name__ == "__main__":
    import sys
    res = []
    for base in (80, 150, 300):
        for mult in (2.2, 3.0):
            hp = [int(base * mult ** i) for i in range(len(RADII))]
            for spd in (220, 260):
                for gain in (1.06, 1.1, 1.14):
                    for seed in range(3):
                        A, B, _ = run(hp, spd, gain, seed)
                        if not (A.done or B.done): continue
                        first = min(x for x in (A.done, B.done) if x)
                        if not (11 <= first <= 16): continue
                        margin = abs((A.done or 99) - (B.done or 99))
                        def at(X, s): return sum(1 for b in X.breaks if b[0] <= s)
                        prev = 0; ch = 0
                        for s in np.arange(0.5, first, 0.25):
                            d = at(A, s) - at(B, s); sg = (d > 0) - (d < 0)
                            if sg != 0 and prev != 0 and sg != prev: ch += 1
                            if sg != 0: prev = sg
                        res.append((round(margin, 2), ch, round(first, 1), "split" if A.done == first else "speed", base, mult, spd, gain, seed))
    res.sort(key=lambda r: (r[0], -r[1]))
    for r in res[:15]: print(r)
    print(len(res))
