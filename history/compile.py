"""Weekly YouTube long-form compilation.
Usage: python3 compile.py OUT.mp4 a.mp4 b.mp4 ...   (files from history/videos, all 1080x1920 30fps)
Joins the Shorts in order with a short title card between them, removes each Short's
"Follow for more" ending is NOT attempted; keep it simple: straight join with 0.4s fades."""
import sys, subprocess, os, tempfile, json
out, ins = sys.argv[1], sys.argv[2:]
tmp = tempfile.mkdtemp()
parts = []
for k, f in enumerate(ins):
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    p = os.path.join(tmp, f"p{k}.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-vf", f"fade=t=in:st=0:d=0.4,fade=t=out:st={d-0.4:.2f}:d=0.4,fps=30,scale=1080:1920,format=yuv420p",
        "-af", f"afade=t=in:st=0:d=0.3,afade=t=out:st={d-0.4:.2f}:d=0.4,aresample=44100", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", p], check=True)
    parts.append(p)
lst = os.path.join(tmp, "l.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
print(out)
