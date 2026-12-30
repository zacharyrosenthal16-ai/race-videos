"""Make one 3-way string battle end to end.
python3 brands/auto.py '{"slug":"phones_1","names":["IPHONE","SAMSUNG","GOOGLE"],"ball":[["IPHONE"],["SAMSUNG"],["GOOGLE"]],"colors":[[..],[..],[..]],"title":"IPHONE vs SAMSUNG vs GOOGLE"}'
Default is ~18-22 seconds, --short is ~13-16. Picks a random dramatic battle (nobody chooses the winner), renders, compresses, logs. Prints RESULT_JSON."""
import sys, os, json, random, subprocess, datetime
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sim import run
import numpy as np
from multiprocessing import Pool
P=dict(start=12,add0=8,add2=7,cr=.75,dens=.15,maxs=20,speed=820,sd=3.2)
SHORT='--short' in sys.argv
LO,HI,FA,FB=(10,14,4,7) if SHORT else (14,20,6,10)
def good(s):
    r=run(s,**P)
    if not r['end'] or not LO<r['end']<HI or not FA<r['outs'][0][0]<FB or r['end']<r['sd']+1.5: return None
    h=r['hist']; w=r['win']; d=int(r['outs'][0][0]*10); al=np.where(h>0,h,99)
    low=al.min(1); flat=0; best=0
    for x in low[15:]: flat=flat+1 if x>=7 else 0; best=max(best,flat)
    ok=best<=16 and h[d+4:-6,w].min()<=2 and (h[d:].argmax(1)==w).mean()<.6
    return s if ok else None
if __name__=='__main__':
    spec=json.loads(sys.argv[1]); slug=spec.pop('slug'); base=random.randrange(10**6,10**8)
    seed=None
    with Pool() as p:
        for x in p.imap_unordered(good,range(base,base+60000),chunksize=10):
            if x: seed=x; break
        p.terminate()
    assert seed,'no battle found'
    cfg=dict(sub="ONLY ONE SURVIVES",lw=6,dot=10,low=1,seed=seed,sim=P,out=f"battle_{slug}.mp4"); cfg.update(spec)
    cf=os.path.join(HERE,'cfg',slug+'.json'); os.makedirs(os.path.dirname(cf),exist_ok=True); json.dump(cfg,open(cf,'w'))
    subprocess.run([sys.executable,HERE+'/make.py',cf],check=True)
    out=os.path.abspath(os.path.join(HERE,'..','videos',cfg['out'])); tmp=out[:-4]+'_s.mp4'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',out,'-c:v','libx264','-preset','medium','-crf','21','-maxrate','6M','-bufsize','12M','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.5','-ar','44100','-c:a','aac','-b:a','192k','-movflags','+faststart',tmp],check=True); os.replace(tmp,out)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',out,'-vf',"select='eq(n,20)+eq(n,60)+eq(n,200)+eq(n,420)',scale=360:-1,tile=4x1",'-frames:v','1',f'/tmp/{slug}.png'],check=True)
    r=run(seed,**P)
    print('RESULT_JSON '+json.dumps(dict(file=out,bytes=os.path.getsize(out),winner=cfg['names'][r['win']],sheet=f'/tmp/{slug}.png')))
