"""Usage: python3 build.py WORKDIR "Output Name"
WORKDIR holds render.py, vo.json, l*.wav. Renders audio + frames in 2 parallel chunks, joins,
writes ../videos/<slug>.mp4 (relative to this file) and prints its path. Keeps the newest 24 videos (about a week at 3 a day, used by compile.py)."""
import sys, os, subprocess, glob, re
wd, name = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
def run(*a): subprocess.run(list(a), cwd=wd, check=True)
nf = int(subprocess.run(["python3", "render.py", "nf"], cwd=wd, capture_output=True, text=True, check=True).stdout.split()[0])
run("python3", "render.py", "audio")
h = nf // 2
p1 = subprocess.Popen(["python3", "render.py", "frames", "0", str(h)], cwd=wd)
p2 = subprocess.Popen(["python3", "render.py", "frames", str(h), str(nf)], cwd=wd)
assert p1.wait() == 0 and p2.wait() == 0
open(os.path.join(wd, "l.txt"), "w").write(f"file c0.mp4\nfile c{h}.mp4\n")
slug = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-").lower()
out = os.path.join(here, "videos", slug + ".mp4")
run("ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-i", "l.txt", "-i", "a.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out)
vids = sorted(glob.glob(os.path.join(here, "videos", "*.mp4")), key=os.path.getmtime)
for v in vids[:-24]: os.remove(v)
print(out)
