"""Make one crush-physics Short.  python3 physics/make.py [theme] [seed]
Themes rotate by date if not given. Output: videos/physics_<theme>_<n>.mp4 and a line CAPTION_JSON {...}"""
import os, sys, subprocess, json, datetime, random, re, shutil, colorsys
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
THEMES=["press","spikes","jaws","blades"]
day=datetime.date.today().toordinal()
theme=sys.argv[1] if len(sys.argv)>1 else THEMES[day%len(THEMES)]
work=os.path.join("/tmp","physics_"+theme); shutil.rmtree(work,ignore_errors=True); os.makedirs(work)
subprocess.run(["gcc","-O3","-march=native","-ffast-math",os.path.join(HERE,"sim.c"),"-o",os.path.join(work,"sim"),"-lm"],check=True)
def good(out):
    sl=[(int(m.group(1)),float(m.group(2)),int(m.group(3))) for m in re.finditer(r"slam (\d+) t=([\d.]+) n=(\d+)",out)]
    if len(sl)<8: return False
    # 3 misses, then a real hit by ~9s, first miss before 3s, end under 19.5s
    return sl[0][1]<3.0 and all(s[2]==1 for s in sl[:3]) and sl[3][2]>=2 and sl[3][1]<9.0 and sl[-1][1]<19.5
seeds=[int(sys.argv[2])] if len(sys.argv)>2 else random.Random(day).sample(range(1,400),120)
for sd in seeds:
    r=subprocess.run([os.path.join(work,"sim"),str(sd)],cwd=work,capture_output=True,text=True)
    if good(r.stderr): print("seed",sd,r.stderr.replace("\n"," ")); break
else: sys.exit("no good seed")
h=random.Random(day*7+1).random(); ring=list(colorsys.hsv_to_rgb(h,0.25,1.0))
env=dict(os.environ,THEME=theme,RING=json.dumps(ring))
nf=int(subprocess.run([sys.executable,"-c","import render;print(render.NF)"],cwd=work,env=dict(env,PYTHONPATH=HERE),capture_output=True,text=True).stdout.strip().split()[-1])
half=nf//2
ps=[subprocess.Popen([sys.executable,os.path.join(HERE,"render.py"),"chunk",str(a),str(b),p],cwd=work,env=env,stdout=subprocess.DEVNULL) for a,b,p in [(0,half,"a.mp4"),(half,nf,"b.mp4")]]
for p in ps: p.wait(); assert p.returncode==0
subprocess.run([sys.executable,os.path.join(HERE,"audio.py"),str(nf)],cwd=work,check=True,stdout=subprocess.DEVNULL)
open(os.path.join(work,"list.txt"),"w").write("file a.mp4\nfile b.mp4\n")
os.makedirs(os.path.join(REPO,"videos"),exist_ok=True)
n=len([f for f in os.listdir(os.path.join(REPO,"videos")) if f.startswith("physics_")])+1
out=os.path.join(REPO,"videos",f"physics_{theme}_{n}.mp4")
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-i","list.txt","-i","audio.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",out],cwd=work,check=True)
titles={"press":"Will it survive the press? 😳","spikes":"Will it dodge the spikes? 😳","jaws":"Can it escape the shark? 🦈","blades":"Will it dodge the blades? 😳"}
cap={"file":out,"theme":theme,"seed":sd,
 "tiktok":f"{titles[theme]} Wait for 1,000… #satisfying #physics #simulation #oddlysatisfying #fyp",
 "youtube_title":f"{titles[theme]} Wait for 1,000… #shorts #satisfying",
 "youtube_desc":"It dodges... until it doesn't. Every hit splits it. What happens at 1,000? 👀\n#shorts #satisfying #physics #simulation #oddlysatisfying"}
print("CAPTION_JSON "+json.dumps(cap))
