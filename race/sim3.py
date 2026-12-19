import math, numpy as np
import simg, sims
FPS = 30
RADII = simg.RADII
def run(hp, spd, grow, gain, seeds, power=2.0, tmax=22, record=False):
    P = sims.Split(hp, spd, seeds[0])
    G = simg.Arena("grow", hp, spd, grow, seeds[1])
    O = sims.Speed(hp, spd, gain, seeds[2], power)
    rec = []; t = 0.0; end = None; sub = 6; dt = 1 / FPS / sub
    for fi in range(int(tmax * FPS)):
        P.frame(t)
        for s in range(sub): G.step(t + (s + 1) * dt, dt)
        O.frame(t)
        t += 1 / FPS
        if record: rec.append(dict(pp=P.p.copy(), pk=P.k, php=list(P.hp), pc=float(P.w.sum()),
                                   gp=G.p.copy(), gr=G.r.copy(), gk=G.k, ghp=list(G.hp),
                                   op=(O.x, O.y), ot=list(O.trail), ok=O.k, ohp=list(O.hp), osx=O.speedx()))
        dones = [x for x in (P.done, G.done, O.done) if x]
        if len(dones) >= 2 and end is None: end = max(dones) + 1.8
        if len(dones) == 1 and end is None and t > dones[0] + 3.0: end = t
        if end is not None and t >= end: break
    return P, G, O, rec
def score(P, G, O):
    ds = sorted([(x.done, n) for x, n in ((P, "P"), (G, "G"), (O, "O")) if x.done])
    if not ds: return None
    first = ds[0][0]
    margin = ds[1][0] - first if len(ds) > 1 else 9
    def at(X, s): return sum(1 for b in X.breaks if b[0] <= s)
    leaders = []
    for s in np.arange(0.5, first, 0.25):
        c = [at(P, s), at(G, s), at(O, s)]; m = max(c)
        if c.count(m) == 1: leaders.append("PGO"[c.index(m)])
    ch = sum(1 for i in range(1, len(leaders)) if leaders[i] != leaders[i - 1])
    return first, margin, ch, ds[0][1], len(set(leaders))
if __name__ == "__main__":
    res = []
    for base in (80, 150, 300):
        for mult in (2.2, 3.0):
            hp = [int(base * mult ** i) for i in range(len(RADII))]
            for grow in (1.1, 1.14, 1.2):
                for gain in (1.06, 1.08, 1.1):
                    for sd in range(3):
                        P, G, O, _ = run(hp, 240, grow, gain, (sd, sd + 10, sd + 20))
                        sc = score(P, G, O)
                        if not sc: continue
                        first, margin, ch, win, nlead = sc
                        if 11 <= first <= 16 and margin < 0.6:
                            res.append((nlead, ch, round(margin, 2), round(first, 1), win, base, mult, grow, gain, sd))
    res.sort(key=lambda r: (-r[0], -r[1], r[2]))
    for r in res[:15]: print(r)
    print(len(res))
