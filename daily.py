"""Daily ring race: pick a close finish, render it, push it, print upload info as JSON.
Usage:  python3 daily.py            -> make today's race
        python3 daily.py record ID  -> save the YouTube video id of the latest race
"""
import json, os, sys, subprocess, random, datetime, itertools
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "race"))
import sim3

REPO_RAW = "https://raw.githubusercontent.com/zacharyrosenthal16-ai/race-videos/main/videos/"
STATE = os.path.join(ROOT, "state.json")
COLOR = {"P": "PINK", "G": "GREEN", "O": "ORANGE"}
NR = len(sim3.RADII)

def load():
    if os.path.exists(STATE): return json.load(open(STATE))
    return {"season": 2, "round": 0, "to_win": 7, "wins": {"P": 0, "G": 0, "O": 0}, "last_winner": None, "history": []}

def save(st): json.dump(st, open(STATE, "w"), indent=1)

def git(*a): subprocess.run(["git", "-C", ROOT] + list(a), check=True)

def push(msg):
    git("config", "user.email", "race-bot@users.noreply.github.com"); git("config", "user.name", "race-bot")
    git("add", "-A"); git("commit", "-m", msg)
    subprocess.run(["git", "-C", ROOT, "-c", "push.negotiate=true", "push", "origin", "HEAD:main"], check=True)

def trial(args):
    base, grow, gain, sd = args
    HP = [int(base * 3.4 ** i) for i in range(NR)]
    P, G, O, _ = sim3.run(HP, 240, grow, gain, (sd * 3 + 1, sd * 3 + 41, sd * 3 + 81), tmax=22)
    ds = sorted([(x.done or 99, n) for x, n in ((P, "P"), (G, "G"), (O, "O"))])
    if ds[1][0] >= 99: return None
    return dict(base=base, grow=grow, gain=gain, sd=sd, winner=ds[0][1], second=ds[1][1], t=ds[0][0], margin=ds[1][0] - ds[0][0])

def search(st):
    rnd = random.Random()
    for attempt in range(6):
        off = rnd.randint(100, 100000)
        grid = list(itertools.product((180, 200, 230), (1.22, 1.24, 1.26), (1.036, 1.038, 1.042), range(off, off + 6)))
        with Pool(max(1, os.cpu_count() or 2)) as p: res = [r for r in p.map(trial, grid) if r]
        good = [r for r in res if 0.008 <= r["margin"] <= 0.09 and 8.5 <= r["t"] <= 19]
        if not good: continue
        def score(r):
            s = r["margin"]
            if r["winner"] == st["last_winner"]: s += 0.2
            lead = max(st["wins"].values())
            if lead > 0 and st["wins"][r["winner"]] == lead and list(st["wins"].values()).count(lead) == 1: s += 0.05
            return s
        good.sort(key=score)
        return good[0]
    raise SystemExit("no close race found")

def make():
    st = load()
    if max(st["wins"].values()) >= st["to_win"]:
        st["season"] += 1; st["round"] = 0; st["wins"] = {"P": 0, "G": 0, "O": 0}
    best = search(st)
    s, r, w = st["season"], st["round"] + 1, best["winner"]
    wins = st["wins"]; cw = COLOR[w]; m = best["margin"]
    lead = max(wins.values())
    if lead == 0: story = f"FIRST TO {st['to_win']} WINS SEASON {s}"
    elif list(wins.values()).count(lead) > 1: story = f"TIED AT THE TOP {wins['P']}-{wins['G']}-{wins['O']}"
    else:
        lk = max(wins, key=wins.get); story = f"{COLOR[lk]} LEADS {wins['P']}-{wins['G']}-{wins['O']}"
    new = dict(wins); new[w] += 1
    champ = new[w] >= st["to_win"]
    win_text = f"{cw} WINS SEASON {s}!" if champ else f"{cw} WINS BY {m:.2f}s"
    next_text = f"SEASON {s + 1} TOMORROW" if champ else f"ROUND {r + 1} TOMORROW"
    os.makedirs(os.path.join(ROOT, "videos"), exist_ok=True)
    fname = f"s{s}r{r}.mp4"
    tmp = "/tmp/race_"
    cfg = dict(best, wins=wins, to_win=st["to_win"], round_text=f"SEASON {s}: ROUND {r}", story_text=story,
               win_text=win_text, next_text=next_text, out=os.path.join(ROOT, "videos", fname), tmp=tmp)
    json.dump(cfg, open(tmp + "cfg.json", "w"))
    subprocess.run([sys.executable, os.path.join(ROOT, "race", "ring.py"), tmp + "cfg.json"], check=True)
    # keep the repo small: only the newest 3 videos
    vids = sorted((f for f in os.listdir(os.path.join(ROOT, "videos")) if f.endswith(".mp4")), key=lambda f: os.path.getmtime(os.path.join(ROOT, "videos", f)))
    for f in vids[:-3]: os.remove(os.path.join(ROOT, "videos", f))
    sec = COLOR[best["second"]].title()
    titles = [f"{cw.title()} won by {m:.2f} seconds 😳 Team {cw.lower()} or team {sec.lower()}? #shorts #satisfying",
              f"Lost by {m:.2f} seconds 😭 {sec} fans, was that robbery? #shorts #satisfying",
              f"Photo finish! {cw.title()} by {m:.2f}s 😳 Who are you riding with? #shorts #physics"]
    if champ: title = f"{cw.title()} wins Season {s} by {m:.2f}s 🏆 Who takes Season {s + 1}? #shorts #satisfying"
    else: title = titles[r % len(titles)]
    desc = (f"Season {s}, Round {r}. Pink splits, green grows, orange speeds up. First to {st['to_win']} wins wins the season.\n"
            f"Standings: Pink {new['P']} · Green {new['G']} · Orange {new['O']}\n"
            f"Comment your color for the next round 👇\n\n#shorts #satisfying #physics #simulation #oddlysatisfying").replace("wins wins", "wins")
    tags = ["satisfying", "physics simulation", "ball race", "photo finish", "oddly satisfying", "simulation", "shorts"]
    st.update(round=r, wins=new, last_winner=w)
    st["history"].append(dict(date=datetime.date.today().isoformat(), season=s, round=r, winner=w, margin=round(m, 3), file=fname, title=title, youtube_id=None))
    save(st)
    push(f"Season {s} round {r}: {cw} by {m:.2f}s")
    print("UPLOAD_JSON " + json.dumps(dict(video_url=REPO_RAW + fname, title=title[:100], description=desc, tags=tags)))

if __name__ == "__main__":
    if sys.argv[1:2] == ["rollback"]:
        # upload failed: undo the last round so the season stays in order on YouTube
        st = load(); h = st["history"].pop()
        if h.get("youtube_id"): raise SystemExit("last round was uploaded; not rolling back")
        st["round"] -= 1; st["wins"][h["winner"]] -= 1
        st["last_winner"] = st["history"][-1]["winner"] if st["history"] else None
        save(st); push(f"rollback round {h['round']} (upload failed)")
    elif sys.argv[1:2] == ["record"]:
        st = load(); st["history"][-1]["youtube_id"] = sys.argv[2]; save(st); push("record youtube id " + sys.argv[2])
    else:
        make()
