"""Usage: python3 fetch_vo.py WORKDIR lines.json
lines.json = {"text": [...lines...], "urls": [...per-line audioUrl from vidiq_voiceover_generate result.lines...]}
Downloads each line, trims silence, speeds up 1.1x, writes WORKDIR/l{i}.wav and WORKDIR/vo.json."""
import sys, json, subprocess, os, soundfile as sf
wd, spec = sys.argv[1], json.load(open(sys.argv[2]))
os.makedirs(wd, exist_ok=True); d = []
for i, u in enumerate(spec["urls"]):
    raw = os.path.join(wd, f"raw{i}.mp3"); out = os.path.join(wd, f"l{i}.wav")
    subprocess.run(["curl", "-s", "-f", "-o", raw, u], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af",
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=1.1",
        "-ar", "24000", "-ac", "1", out], check=True)
    a, sr = sf.read(out); d.append(round(len(a) / sr + 0.05, 3))
json.dump({"text": spec["text"], "dur": d, "sr": 24000}, open(os.path.join(wd, "vo.json"), "w"))
print("durations", d, "total", round(sum(d), 2))
