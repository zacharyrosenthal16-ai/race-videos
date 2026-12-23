"""Free narration with Chatterbox (open source, runs on CPU, about 30s per line).
Usage: python3 tts_free.py WORKDIR lines.json   where lines.json = {"text": [...]}
Setup once per machine:
  pip install --break-system-packages torch torchaudio --index-url https://download.pytorch.org/whl/cpu
  pip install --break-system-packages chatterbox-tts
Writes WORKDIR/l{i}.wav (24 kHz mono, trimmed, sped up 1.05x) and WORKDIR/vo.json."""
import sys, os, json, subprocess, warnings
warnings.filterwarnings("ignore")
import torch, torchaudio, soundfile as sf
from chatterbox.tts import ChatterboxTTS
wd, spec = sys.argv[1], json.load(open(sys.argv[2]))
os.makedirs(wd, exist_ok=True)
torch.manual_seed(7)
m = ChatterboxTTS.from_pretrained(device="cpu")
d = []
for i, line in enumerate(spec["text"]):
    say = line.replace("...", ",")  # long pauses sound unnatural in this model
    w = m.generate(say, exaggeration=0.6, cfg_weight=0.4)
    raw = os.path.join(wd, f"raw{i}.wav"); out = os.path.join(wd, f"l{i}.wav")
    torchaudio.save(raw, w, m.sr)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af",
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=1.05",
        "-ar", "24000", "-ac", "1", out], check=True)
    a, sr = sf.read(out); d.append(round(len(a) / sr + 0.05, 3))
    print(i, d[-1], flush=True)
json.dump({"text": spec["text"], "dur": d, "sr": 24000}, open(os.path.join(wd, "vo.json"), "w"))
print("durations", d, "total", round(sum(d), 2))
