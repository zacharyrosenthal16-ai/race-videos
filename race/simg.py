import math
import numpy as np

FPS = 30
R0 = 6.0
RADII = [70, 105, 140, 175, 210, 245, 275]
CAP = 1800

class Arena:
    def __init__(self, mode, hp, speed, grow, seed):
        self.rng = np.random.default_rng(seed)
        a = self.rng.uniform(0, 2 * np.pi)
        self.p = np.array([[0.0, 0.0]]); self.v = np.array([[math.cos(a), math.sin(a)]]) * speed
        self.r = np.array([R0]); self.w = np.array([1.0]); self.mode = mode; self.grow = grow; self.speed = speed
        self.hp = list(hp); self.hp0 = list(hp); self.k = 0
        self.breaks = []; self.hits = []; self.done = None

    def step(self, t, dt):
        self.p += self.v * dt
        if self.k >= len(RADII): return
        R = RADII[self.k]
        d = np.hypot(self.p[:, 0], self.p[:, 1])
        n = self.p / np.maximum(d, 1e-6)[:, None]
        vn = (self.v * n).sum(1)
        hit = (d >= R - self.r) & (vn > 0)
        if not hit.any(): return
        idx = np.where(hit)[0]
        if self.mode == "grow" and self.r[0] >= R - 1.5:
            if t - getattr(self, "_lastpress", -1) < 1 / 30: 
                self.p[idx] = n[idx] * (R - self.r[idx] - 0.3)[:, None]; return
            self._lastpress = t
        self.v[idx] -= 2 * vn[idx, None] * n[idx]
        self.p[idx] = n[idx] * (R - self.r[idx] - 0.3)[:, None]
        dmg = float((self.w[idx] * (self.r[idx] / R0) ** 2).sum())
        self.hp[self.k] -= dmg
        self.hits.append((t, len(idx), dmg))
        if self.mode == "split":
            room = max(0, CAP - len(self.p))
            if len(idx) > room: self.w[idx[room:]] *= 2.0     # beyond the drawn cap, each dot stands for twice as many balls
            src = idx[:room]
            th = self.rng.uniform(0.3, 0.7, len(src)) * self.rng.choice([-1, 1], len(src))
            c, s = np.cos(th), np.sin(th); vv = self.v[src]
            nv = np.stack([vv[:, 0] * c - vv[:, 1] * s, vv[:, 0] * s + vv[:, 1] * c], 1)
            self.p = np.concatenate([self.p, self.p[src]]); self.v = np.concatenate([self.v, nv]); self.r = np.concatenate([self.r, self.r[src]]); self.w = np.concatenate([self.w, self.w[src]])
        if self.mode == "grow":
            maxr = RADII[self.k] - 1.0
            self.r = np.minimum(self.r * self.grow, maxr)
        if self.hp[self.k] <= 0:
            self.breaks.append((t, self.k)); self.k += 1
            if self.k >= len(RADII): self.done = t

def run(hp, speed, grow, seed, tmax=20, record=False):
    A = Arena("split", hp, speed, grow, seed); B = Arena("grow", hp, speed, grow, seed + 77)
    sub = 6; dt = 1 / FPS / sub; t = 0.0; rec = []; end = None
    for fi in range(int(tmax * FPS)):
        for _ in range(sub):
            t += dt; A.step(t, dt); B.step(t, dt)
        if record: rec.append((A.p.copy(), A.r.copy(), B.p.copy(), B.r.copy(), A.k, B.k, list(A.hp), list(B.hp), float(A.w.sum())))
        first = min([x for x in (A.done, B.done) if x is not None], default=None)
        if first is not None and end is None: end = first + 1.8
        if end is not None and t >= end: break
    return A, B, rec

if __name__ == "__main__":
    res = []
    for base in (40, 80, 150):
        for mult in (1.6, 2.2):
            hp = [int(base * mult ** i) for i in range(len(RADII))]
            for speed in (180, 240):
                for grow in (1.04, 1.07, 1.10):
                    for seed in range(6):
                        A, B, _ = run(hp, speed, grow, seed)
                        def at(X, s): return sum(1 for b in X.breaks if b[0] <= s)
                        first = min([x for x in (A.done, B.done) if x], default=None)
                        if not first or not (10 <= first <= 15): continue
                        # count lead changes
                        lead = []; prev = 0; ch = 0
                        for s in np.arange(0.5, first, 0.25):
                            d = at(A, s) - at(B, s); sg = (d > 0) - (d < 0)
                            if sg != 0 and prev != 0 and sg != prev: ch += 1
                            if sg != 0: prev = sg
                        loser = B if A.done == first else A
                        res.append((ch, round(first, 1), "split" if A.done == first else "grow", len(RADII) - loser.k, base, mult, speed, grow, seed))
    res.sort(key=lambda r: (-r[0], r[3]))
    for r in res[:15]: print(r)
    print(len(res))
