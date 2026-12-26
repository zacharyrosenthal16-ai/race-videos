import numpy as np, wave
import sys
SR=44100; NF=int(sys.argv[1]); T=NF/30; N=int(SR*T); out=np.zeros(N); rng=np.random.default_rng(4)
ev=np.loadtxt("events.txt"); offs=ev[:,2]; flags=ev[:,3].astype(int); NS=len(ev)
closes=[i for i in range(1,NS) if offs[i]<1 and offs[i-1]>=1]  # frame index +1 for render offset
def add(sig,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(sig))
    if 0<=i<N: out[i:j]+=sig[:j-i]*g
def env(d,a=0.005,dec=8):
    t=np.arange(int(SR*d))/SR; return t,np.minimum(1,t/a)*np.exp(-t*dec)
def tone(f,d,dec):
    t,e=env(d,0.002,dec); return np.sin(2*np.pi*f*t)*e
def clang():
    t,e=env(0.9,0.001,6); s=sum(np.sin(2*np.pi*f*t)*a for f,a in [(180,1),(431,.6),(797,.4),(1210,.3),(2140,.15)])
    n=rng.normal(0,1,len(t))*np.exp(-t*40)
    return np.tanh((s*e+n*0.8)*1.5)
def thump():
    t=np.arange(int(SR*0.4))/SR; f=40+110*np.exp(-t*30); return np.tanh(3*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8))
def hiss(d):
    t=np.arange(int(SR*d))/SR; n=rng.normal(0,1,len(t)); 
    f=200+t/d*900; w=np.sin(2*np.pi*np.cumsum(f)/SR)
    return (n*0.35+w*0.4)*(t/d)**1.5
def whoosh():
    t=np.arange(int(SR*0.35))/SR; n=rng.normal(0,1,len(t)); k=np.convolve(n,np.ones(30)/30,'same')
    return k*np.sin(np.pi*t/0.35)*3
def pop(f):
    return tone(f,0.25,14)+0.5*tone(f*1.5,0.25,18)
for c in closes:
    tc=c/30
    add(hiss(0.5),tc-0.5,0.18)
    add(clang(),tc,0.45); add(thump(),tc,0.7)
    fl=flags[c]
    if fl>0:
        n=int(ev[c,1]); f=330*2**(np.log10(max(n,2))*0.85)
        add(pop(f),tc+0.02,0.35); add(pop(f*1.26),tc+0.09,0.25)
    else:
        add(whoosh(),tc-0.12,0.25)
# soft ticking bounce for single ball phase
# riser into final
e=NS/30; s=e-4.0; tt=np.arange(int(SR*(e-s)))/SR; f=50+tt/(e-s)*170
add((np.sin(2*np.pi*np.cumsum(f)/SR)*0.6+rng.normal(0,.3,len(tt))*(tt/(e-s)))*(tt/(e-s))**2,s,0.3)
# bass pulse
t=0.0
TH=closes[3]/30 if len(closes)>3 else 7.8
while t<NS/30-0.1:
    rate=1.0 if t<TH else 1.0+ (t-TH)/max(1,NS/30-TH)*5
    add(thump(),t,0.22); t+=1/rate
tb=np.arange(int(SR*2.4))/SR
boom=np.tanh(3*np.sin(2*np.pi*np.cumsum(36+70*np.exp(-tb*6))/SR)*np.exp(-tb*1.5))+rng.normal(0,1,len(tb))*np.exp(-tb*5)*0.6
add(boom,NS/30,0.95)
add(tone(880,1.3,3)+0.5*tone(1320,1.3,3.5),(NS+56)/30,0.15)
out=out/np.abs(out).max()*0.9
w=wave.open("audio.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
print(closes)
