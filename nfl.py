"""NFL matchup battle Short: python3 nfl.py LIONS BEARS ["Sun 4:25"]
3 balls per team bounce in a breaking arena; a ball that escapes is eliminated; last team with a ball inside wins."""
import os, sys, random, json
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ROOT, "race"))
import laststand as L
from flags import TEAMS
A, B = sys.argv[1].upper(), sys.argv[2].upper(); assert A in TEAMS and B in TEAMS
PER = 3
names = [f"{A}#{i}" for i in range(PER)] + [f"{B}#{i}" for i in range(PER)]
teams = [0] * PER + [1] * PER
pa, pb = TEAMS[A][0], TEAMS[B][0]
theme = dict(top=[int(c * 0.25) for c in pa], bot=[int(c * 0.25) for c in pb], accent=[255, 215, 60])
rnd = random.Random(hash((A, B)) & 0xffff)
base = dict(names=names, teams=teams, team_names=[A, B], shape=rnd.choice(["circle", "hex", "oct"]), R=430, pieces=4, hp=3,
            rot=rnd.uniform(0, 6.28), g=450, vmin=850, sudden=20, spin=rnd.choice([-1, 1]) * 0.65, theme=theme, key=rnd.randint(55, 64),
            headline=f"{A} vs {B}", pick="PICK ONE BEFORE KICKOFF", cta="WHO WINS FOR REAL? COMMENT")
def score(seed):
    r = L.simulate(dict(base, seed=seed), record=False)
    if r["end"] is None or r["winner"] is None: return None
    end = r["end"]; ot = r["out_t"]
    # time when it became 1 v 1
    evs = sorted((t, teams[i]) for i, t in enumerate(ot) if t > 0)
    ca, cb = PER, PER; t11 = None
    for t, tm in evs:
        if tm == 0: ca -= 1
        else: cb -= 1
        if ca == 1 and cb == 1 and t11 is None: t11 = t
    duel = (end - t11) if t11 else 0
    return (seed, end, duel)
if __name__ == "__main__":
    best = None
    for attempt in range(8):
        seeds = [rnd.randint(1, 10 ** 6) for _ in range(16)]
        with Pool(os.cpu_count() or 2) as p: res = [x for x in p.map(score, seeds) if x]
        good = [x for x in res if 16 <= x[1] <= 30 and x[2] >= 2.5]
        if good: best = max(good, key=lambda x: x[2] - abs(x[1] - 22) * 0.2); break
        if res and all(x[1] < 16 for x in res): base["hp"] += 1
    if not best: sys.exit("no good battle found")
    seed = best[0]
    os.makedirs(os.path.join(ROOT, "videos"), exist_ok=True)
    out = os.path.join(ROOT, "videos", f"nfl_{A.lower()}_{B.lower()}.mp4")
    r = L.render(dict(base, seed=seed, tmp=f"/tmp/nfl_{A}_{B}_", out=out))
    print("RESULT " + json.dumps(dict(file=out, seed=seed, duel=best[2], **r)))
