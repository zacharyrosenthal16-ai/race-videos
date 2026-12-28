"""Daily YouTube upload of the crush-physics Short (Zach's pick, 2026-12-28: YouTube gets the crushing videos, not flags).
  python3 physics/youtube.py            -> picks today's physics video (makes one with make.py if none), prints UPLOAD_JSON {...}
  python3 physics/youtube.py record ID  -> records the YouTube id for that video, commits and pushes
State: physics/uploads.json (list of {date, file, title, youtube_id})."""
import os, sys, json, datetime, subprocess, re
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
STATE = os.path.join(HERE, "uploads.json")
RAW = "https://raw.githubusercontent.com/zacharyrosenthal16-ai/race-videos/main/videos/"
def git(*a, check=True): return subprocess.run(["git", "-C", REPO] + list(a), check=check, capture_output=True, text=True).stdout
def load(): return json.load(open(STATE)) if os.path.exists(STATE) else []
def save(st): json.dump(st, open(STATE, "w"), indent=1, ensure_ascii=False)
def push(msg, *paths):
    git("add", *paths); git("commit", "-m", msg + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
    git("pull", "--rebase", "-q"); git("push", "-q")

def caption(fname):
    m = re.match(r"physics_([a-z]+)(?:-([a-z]+))?_\d+\.mp4", fname); theme, mode = m.group(1), m.group(2) or "classic"
    titles = {"press": "Will it survive the press? 😳", "spikes": "Will it dodge the spikes? 😳", "jaws": "Can it escape the shark? 🦈", "blades": "Will it dodge the blades? 😳"}
    noun = {"press": ("press", "is"), "spikes": ("spikes", "are"), "jaws": ("shark", "is"), "blades": ("blades", "are")}[theme]
    mt = {"hunter": f"The {noun[0]} {noun[1]} hunting it 😳", "spin": f"Can it dodge the spinning {noun[0]}? 😳",
          "cross": "2 sharks. 1 ball. 🦈" if theme == "jaws" else f"{noun[0].capitalize()} from 4 sides 😳", "wreck": "Can it dodge the wrecking ball? 😳"}
    t = mt.get(mode, titles[theme])
    return dict(title=f"{t} Wait for 1,000… #shorts #satisfying"[:100],
                description="It dodges... until it doesn't. Every hit splits it. What happens at 1,000? 👀\n#shorts #satisfying #physics #simulation #oddlysatisfying",
                tags=["satisfying", "oddly satisfying", "physics simulation", "ball simulation", "crusher", theme, "1000 balls", "shorts"])

def pick():
    git("pull", "--rebase", "-q", check=False)
    done = {u["file"] for u in load()}
    today = datetime.date.today().isoformat()
    vd = os.path.join(REPO, "videos")
    # physics videos committed today (by the 12:47 crush routine) that are not uploaded yet, newest first
    names = [l.strip().split("/")[-1] for l in git("log", f"--since={today} 00:00", "--name-only", "--diff-filter=A", "--format=", "--", "videos/").splitlines() if l.strip()]
    cands = [f for f in names if f.startswith("physics_") and f not in done and os.path.exists(os.path.join(vd, f))]
    if not cands:
        out = subprocess.run([sys.executable, os.path.join(HERE, "make.py")], cwd=REPO, check=True, capture_output=True, text=True).stdout
        f = os.path.basename(json.loads(out.split("CAPTION_JSON ", 1)[1].splitlines()[0])["file"])
        push(f"Add physics short for YouTube: {f} ({today})", "videos/" + f)
        cands = [f]
    f = cands[0]
    print("UPLOAD_JSON " + json.dumps(dict(file=f, video_url=RAW + f, **caption(f)), ensure_ascii=False))

if __name__ == "__main__":
    if sys.argv[1:2] == ["record"]:
        f, vid = sys.argv[3] if len(sys.argv) > 3 else None, sys.argv[2]
        st = load(); st.append(dict(date=datetime.date.today().isoformat(), file=f, youtube_id=vid)); save(st)
        push("record physics youtube id " + vid, "physics/uploads.json")
    else:
        pick()
