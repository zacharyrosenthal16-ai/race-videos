"""Daily YouTube Short: 'Last Flag Standing'. Every day a new mix of countries, arena shape, colors and title.
Usage:  python3 daily.py            -> make today's video, push it, print UPLOAD_JSON
        python3 daily.py record ID  -> save the YouTube id of the latest video
        python3 daily.py rollback   -> upload failed: drop the latest video from history
"""
import json, os, sys, subprocess, random, datetime
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "race"))
import laststand as L
from flags import FLAGS

REPO_RAW = "https://raw.githubusercontent.com/zacharyrosenthal16-ai/race-videos/main/videos/"
STATE = os.path.join(ROOT, "state_flags.json")
THEMES = [dict(top=[20, 24, 60], bot=[60, 20, 70], accent=[255, 215, 60]),
          dict(top=[10, 40, 45], bot=[10, 70, 60], accent=[120, 255, 200]),
          dict(top=[50, 15, 20], bot=[90, 30, 20], accent=[255, 180, 80]),
          dict(top=[15, 15, 20], bot=[40, 40, 55], accent=[120, 200, 255]),
          dict(top=[40, 10, 60], bot=[10, 20, 70], accent=[255, 120, 220])]
SHAPES = {"circle": 3, "hex": 3, "oct": 3, "square": 4}
HEADLINES = ["WHICH COUNTRY IS LAST?", "LAST FLAG INSIDE WINS", "WHICH FLAG SURVIVES?", "PICK A COUNTRY"]

def load():
    if os.path.exists(STATE): return json.load(open(STATE))
    return {"n": 0, "history": []}
def save(st): json.dump(st, open(STATE, "w"), indent=1)
def git(*a): subprocess.run(["git", "-C", ROOT] + list(a), check=True)
def push(msg):
    git("config", "user.email", "race-bot@users.noreply.github.com"); git("config", "user.name", "race-bot")
    git("add", "-A"); git("commit", "-m", msg)
    subprocess.run(["git", "-C", ROOT, "-c", "push.negotiate=true", "push", "origin", "HEAD:main"], check=True)

def trial(cfg):
    r = L.quick(cfg)
    return (cfg["seed"], r)

def make(dry=False):
    st = load(); rnd = random.Random()
    n = rnd.choice([6, 8, 8, 10])
    recent = set(sum([h["names"] for h in st["history"][-2:]], []))
    pool = [k for k in FLAGS if k not in recent] if len(FLAGS) - len(recent) >= n else list(FLAGS)
    names = rnd.sample(pool, n)
    last_shape = st["history"][-1]["shape"] if st["history"] else None
    shape = rnd.choice([s for s in SHAPES if s != last_shape])
    base = dict(names=names, shape=shape, R=430, pieces=4, hp=SHAPES[shape], rot=rnd.uniform(0, 6.28), g=450, vmin=850, sudden=22,
                spin=rnd.choice([-1, 1]) * rnd.uniform(0.5, 0.85), theme=rnd.choice(THEMES), key=rnd.randint(55, 64),
                headline=rnd.choice(HEADLINES))
    best = None
    for attempt in range(6):
        seeds = [rnd.randint(1, 10 ** 6) for _ in range(16)]
        with Pool(max(1, os.cpu_count() or 2)) as p:
            res = p.map(trial, [dict(base, seed=s) for s in seeds])
        good = [(s, r) for s, r in res if r and 17 <= r["end"] <= 32 and r["duel"] >= 3.0]
        if good:
            best = max(good, key=lambda x: x[1]["duel"] - abs(x[1]["end"] - 24) * 0.2); break
        base["hp"] = base["hp"] + (1 if all(r and r["end"] < 17 for s, r in res if r) else 0)
    if not best: raise SystemExit("no good race found")
    st["n"] += 1; k = st["n"]
    fname = f"flags{k}.mp4"
    os.makedirs(os.path.join(ROOT, "videos"), exist_ok=True)
    cfg = dict(base, seed=best[0], tmp="/tmp/ls_", out=os.path.join(ROOT, "videos", fname))
    out = subprocess.run([sys.executable, os.path.join(ROOT, "race", "laststand.py"), "/dev/stdin"], input=json.dumps(cfg).encode(),
                         check=True, capture_output=True).stdout.decode().strip().splitlines()[-1]
    info = json.loads(out)
    vids = sorted((f for f in os.listdir(os.path.join(ROOT, "videos")) if f.endswith(".mp4")), key=lambda f: os.path.getmtime(os.path.join(ROOT, "videos", f)))
    for f in vids[:-3]: os.remove(os.path.join(ROOT, "videos", f))
    shape_word = {"circle": "Ring", "hex": "Hexagon", "oct": "Octagon", "square": "Box"}[shape]
    titles = [f"{n} Flags, 1 Breaking {shape_word}: Which Country Is Last? 🌍 #shorts",
              f"Pick a country before the {shape_word.lower()} breaks 👇 #shorts #satisfying",
              f"Last flag inside wins 🌎 Which one is yours? #shorts #satisfying",
              f"{n} countries, 1 {shape_word.lower()}… who survives? 😳 #shorts #physics"]
    title = titles[k % len(titles)]
    desc = (f"{n} countries bounce inside a breaking {shape_word.lower()}. Every escape rebuilds the walls. Last flag inside wins.\n"
            f"Tonight's countries: {', '.join(n_.title() for n_ in names)}\n"
            f"Comment your country 👇\n\n#shorts #flags #countries #satisfying #physics #simulation")
    tags = ["flags", "countries", "country ball", "satisfying", "physics simulation", "last one standing", "marble race", "shorts"]
    st["history"].append(dict(date=datetime.date.today().isoformat(), k=k, names=names, shape=shape, winner=info["winner"], file=fname, title=title, youtube_id=None))
    save(st)
    if dry:
        print("DRY", json.dumps(dict(file=cfg["out"], title=title, winner=info["winner"], dur=info["dur"]))); return
    push(f"Flags #{k}: {shape}, {n} countries")
    print("UPLOAD_JSON " + json.dumps(dict(video_url=REPO_RAW + fname, title=title[:100], description=desc, tags=tags)))

if __name__ == "__main__":
    if sys.argv[1:2] == ["rollback"]:
        st = load(); h = st["history"].pop()
        if h.get("youtube_id"): raise SystemExit("latest video was uploaded; not rolling back")
        st["n"] -= 1; save(st); push(f"rollback flags #{h['k']} (upload failed)")
    elif sys.argv[1:2] == ["record"]:
        st = load(); st["history"][-1]["youtube_id"] = sys.argv[2]; save(st); push("record youtube id " + sys.argv[2])
    else:
        make(dry=sys.argv[1:2] == ["dry"])
