"""python3 make.py cfg.json [still t1 t2 ...]   Renders a 3-way string battle (names and colours only, never logos)."""
import sys, os, json, math, subprocess, wave, random
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sim import run, R, BR, HZ
F=os.path.join(HERE,'..','fonts'); ANTON=F+'/Anton-Regular.ttf'
W,H,FPS=1080,1920,30; CX,CY=540,945
cfg=json.load(open(sys.argv[1])); N=cfg['names']; C=[tuple(v/255 for v in c) for c in cfg['colors']]
LW=cfg.get('lw',1.8); DOT=cfg.get('dot',5)
S=run(cfg['seed'],rec=True,**cfg['sim']); fr=S['frames']; ev=S['ev']; win=S['win']; end=S['end']
outs=S['outs']
# output time -> sim time, slowed around each knockout
SD=S.get('sd')
def lowest(k):
    f=fr[min(k,len(fr)-1)]; q=[(len(f[1][i]),i) for i in range(len(N)) if f[2][i]]
    return min(q) if len(q)>1 else (99,0)
tmap=[]; t=0
while t<end+.7:
    tmap.append(t); k=int(t*HZ); near=any(o-.42<t<o+.18 for o,_ in outs); lo=min(lowest(k)[0],lowest(k+20)[0])
    v=.3 if near else ((1.15 if SD and t>SD else .8) if lo<=2 and t>3 else (1.5 if lo>=7 else 1.15)); t+=v/FPS
main=tmap
# cold open: the eventual winner nearly dying, then cut to the start
cn=[len(f[1][win]) for f in fr]; k0=int(outs[0][0]*HZ)+40; k1=int(end*HZ)-50
low=min(cn[k0:k1]); runs=[]; q=k0
while q<k1:
    if cn[q]<=low+1:
        e=q
        while e<k1 and cn[e]<=low+1: e+=1
        if min(cn[q:e])==low: runs.append((e-q,q))
        q=e
    else: q+=1
rl,rs=max([x for x in runs if x[0]>4] or [(30,k0)])  # freeze-slow through the whole near-death, stop before it recovers
teaser=[(rs+1+(rl-2)*i/int(1.3*FPS))/HZ for i in range(int(1.3*FPS))]; NT=len(teaser)
tmap=teaser+main; NB=len(tmap); NF=NB+int(1.3*FPS); tm=np.array(main)
def ot(ts): return NT/FPS+float(np.interp(ts,tm,np.arange(len(main))/FPS))
print('length',round(NF/FPS,1),'winner',N[win],'outs',[(round(ot(o),1),N[i]) for o,i in outs])
_c={}
def T(s,size,col=(255,255,255),stroke=0):
    k=(s,size,col,stroke)
    if k not in _c:
        f=ImageFont.truetype(ANTON,size); b=f.getbbox(s,stroke_width=stroke)
        im=Image.new('RGBA',(b[2]-b[0]+4,b[3]-b[1]+4)); ImageDraw.Draw(im).text((2-b[0],2-b[1]),s,font=f,fill=col+(255,),stroke_width=stroke,stroke_fill=(0,0,0,255))
        a=np.asarray(im).astype(np.uint16); p=a[...,:3]*a[...,3:]//255
        o=np.dstack([p[...,2],p[...,1],p[...,0],a[...,3]]).astype(np.uint8).copy()
        _c[k]=(cairo.ImageSurface.create_for_data(bytearray(o.tobytes()),cairo.FORMAT_ARGB32,im.width,im.height,im.width*4),im.width,im.height)
    return _c[k]
def put(c,s,x,y,size,col=(255,255,255),stroke=0,a=1,sc=1,maxw=960):
    im,w,h=T(s,size,tuple(col),stroke); sc=sc*min(1,maxw/w)
    c.save(); c.translate(x,y); c.scale(sc,sc); c.set_source_surface(im,-w/2,-h/2); c.paint_with_alpha(max(0,min(1,a))); c.restore()
def rr(c,x,y,w,h,r):
    c.new_path(); c.arc(x+w-r,y+r,r,-1.571,0); c.arc(x+w-r,y+h-r,r,0,1.571); c.arc(x+r,y+h-r,r,1.571,3.1416); c.arc(x+r,y+r,r,3.1416,4.712); c.close_path()
Z=np.ones(NF); PX=np.zeros((NF,2)); tg=np.array([0.,0.]); z=1.
for n in range(NF):
    ts=tmap[min(n,NB-1)]; k=min(len(fr)-1,int(ts*HZ)); l,i=lowest(k); al=fr[k][2]
    hot=(l<=2 and (n<NT or ts>3)) or any(o-.42<ts<o+.3 for o,_ in outs); base=(R/fr[k][3])**.35 if n>=NT else 1.1; two=sum(al)==2
    want=base*(1.28 if hot else 1.0)
    if any(0<=ts-o<.3 for o,_ in outs): i=[j for o,j in outs if 0<=ts-o<.3][0]
    p=fr[k][0][i]*(.55 if hot else 0)
    if hot and two and not any(0<=ts-o<.3 for o,_ in outs): p=np.mean([fr[k][0][j] for j in range(len(N)) if al[j]],axis=0)*.8
    if n==NT: z=1.; tg=np.array([0.,0.])
    z+=(want-z)*(.22 if hot else .1); tg=tg+(p-tg)*(.22 if hot else .1); Z[n]=z; PX[n]=tg
hits=[e for e in ev if e[1]=='hit']; cuts=[e for e in ev if e[1]=='cut']
def draw(c,n):
    ts=tmap[min(n,NB-1)]; k=min(len(fr)-1,int(ts*HZ)); pos,st,al,R=fr[k]; dead=bool(SD and ts>=SD and n>=NT); two=sum(al)==2
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.055,.06,.12); g.add_color_stop_rgb(1,.02,.02,.05); c.set_source(g); c.paint()
    sh=0
    for o,_ in outs:
        d=ts-o
        if 0<=d<.35: sh=14*(1-d/.35)
    c.save(); c.translate(CX+sh*math.sin(n*2.3),CY+sh*math.cos(n*3.1)); c.scale(Z[n],Z[n]); c.translate(-PX[n][0],-PX[n][1])
    g=cairo.RadialGradient(0,0,20,0,0,R); g.add_color_stop_rgb(0,*((.26,.05,.07) if dead else (.10,.11,.19))); g.add_color_stop_rgb(1,.035,.04,.08)
    c.arc(0,0,R,0,6.2832); c.set_source(g); c.fill()
    # strings
    for i in range(len(N)):
        if not al[i]: continue
        px,py=pos[i]; r,gg,b=[v+(1-v)*.12 for v in C[i]]
        for h in st[i]: c.move_to(px,py); c.line_to(R*math.cos(h),R*math.sin(h))
        c.set_source_rgba(r,gg,b,.20); c.set_line_width(LW*3); c.stroke_preserve(); c.set_source_rgba(r,gg,b,.85); c.set_line_width(LW); c.stroke()
    # snapped strings curl back to the ring
    for e in cuts:
        d=ts-e[0]
        if 0<=d<.28:
            px,py=pos[e[2]]; f=1-d/.28; c.set_source_rgba(1,1,1,.55*f); c.set_line_width(2)
            for h in e[4]:
                ax,ay=R*math.cos(h),R*math.sin(h); c.move_to(ax,ay); c.line_to(ax+(px-ax)*.4*f,ay+(py-ay)*.4*f)
            c.stroke()
    c.arc(0,0,R,0,6.2832); c.set_source_rgb(*((1,.22+.2*math.sin(n*.8),.2) if dead else (.93,.95,1))); c.set_line_width(14 if dead else 9); c.stroke()
    for i in range(len(N)):
        if al[i]:
            for h in st[i]: c.move_to(R*math.cos(h),R*math.sin(h)); c.arc(R*math.cos(h),R*math.sin(h),DOT,0,6.2832)
            c.set_source_rgb(*C[i]); c.fill()
    # trails, balls
    for i in range(len(N)):
        if not al[i]: continue
        for q in range(9,0,-1):
            p=fr[max(0,k-q*3)][0][i]; c.arc(p[0],p[1],BR*(1-q*.075),0,6.2832); c.set_source_rgba(*C[i],.13*(1-q/11)); c.fill()
        px,py=pos[i]
        g=cairo.RadialGradient(px,py,BR*.8,px,py,BR*1.9); g.add_color_stop_rgba(0,*C[i],.55); g.add_color_stop_rgba(1,*C[i],0); c.set_source(g); c.arc(px,py,BR*1.9,0,6.2832); c.fill()
        c.arc(px,py,BR,0,6.2832); c.set_source_rgb(*C[i]); c.fill_preserve(); c.set_source_rgb(1,1,1); c.set_line_width(6); c.stroke()
        L=cfg['ball'][i]
        for q,s in enumerate(L): put(c,s,px,py+(q-(len(L)-1)/2)*31,34 if len(L)==1 else 28,maxw=86)
    for e in hits:
        d=ts-e[0]
        if cfg.get('plus') and 0<=d<.6: put(c,f'+{e[3]}',(R-95)*math.cos(e[4]),(R-95)*math.sin(e[4])-40*d,46,tuple(int(255*(v+(1-v)*.45)) for v in C[e[2]]),5,1-d/.6)
    for o,i in outs:
        d=ts-o
        if 0<=d<1.1:
            p=fr[min(len(fr)-1,int(o*HZ))][0][i]; rg=random.Random(i+7)
            for _ in range(70):
                a=rg.uniform(0,6.283); v=rg.uniform(150,900); z=v*(1-math.exp(-3*d))/3*1.4
                c.arc(p[0]+math.cos(a)*z,p[1]+math.sin(a)*z+200*d*d,rg.uniform(4,15)*(1-d/1.1),0,6.2832); c.set_source_rgba(*(C[i] if rg.random()<.7 else (1,1,1)),1-d/1.1); c.fill()
            c.arc(p[0],p[1],BR+d*700,0,6.2832); c.set_source_rgba(1,1,1,max(0,.7-d)); c.set_line_width(10); c.stroke()
    c.restore()
    g=cairo.LinearGradient(0,0,0,470); g.add_color_stop_rgba(0,.04,.045,.09,1); g.add_color_stop_rgba(.88,.04,.045,.09,1); g.add_color_stop_rgba(1,.04,.045,.09,0); c.set_source(g); c.rectangle(0,0,W,470); c.fill()
    g=cairo.LinearGradient(0,1390,0,1480); g.add_color_stop_rgba(0,.03,.03,.07,0); g.add_color_stop_rgba(1,.03,.03,.07,.9); c.set_source(g); c.rectangle(0,1390,W,530); c.fill()
    # title
    put(c,cfg['title'],W/2,165,92); put(c,cfg['sub'],W/2,262,50,(255,214,70))
    # tug of war bar
    cnt=[len(s) if al[i] else 0 for i,s in enumerate(st)]
    # one fixed card per side: name and strings left
    for i in range(len(N)):
        bw=300; x=70+i*320; on=al[i]
        rr(c,x,300,bw,112,24); c.set_source_rgba(*(C[i] if on else (.2,.21,.26)),1); c.fill()
        put(c,N[i],x+bw/2,328,36,maxw=270,a=1 if on else .45)
        put(c,str(cnt[i]) if on else 'OUT',x+bw/2,378,56,a=1 if on else .6)
    # line under the ring
    y=1500; msg=None
    for o,i in outs[:-1]:
        if 0<=ts-o<1.1: msg=(f'{N[i]} OUT!',C[i])
    lo=(99,0)
    for q in range(max(0,k-40),k+1,4):
        for i in range(len(N)):
            if al[i] and len(fr[q][1][i])<=(3 if dead else cfg.get('low',12)): lo=(len(fr[q][1][i]),i)
    if n<NT:
        w=min(1,n/4); put(c,f'{N[win]}:',W/2,1450,84,sc=1.25-.25*w,stroke=8); put(c,f'{cnt[win]} STRING'+('S' if cnt[win]!=1 else '')+' LEFT...',W/2,1560,96,(255,214,70),8,sc=1.25-.25*w)
    elif msg: put(c,msg[0],W/2,y,84,tuple(int(255*(v+(1-v)*.4)) for v in msg[1]),8)
    elif ts<2: put(c,'PICK ONE. NOW.',W/2,y,100,(255,214,70),8)
    elif ts<3.6: put(c,'CUT ALL THEIR STRINGS',W/2,y,80)
    elif SD and 0<=ts-SD<1.3: put(c,'SUDDEN DEATH',W/2,y-20,120,(255,70,60),10,sc=1+.06*math.sin(n*.9)); put(c,'NO NEW STRINGS',W/2,y+90,60)
    elif sum(al)>1 and lo[0]<=(3 if dead else cfg.get('low',12)): put(c,f'{N[lo[1]]}: {lo[0]} LEFT!',W/2,y,76,tuple(int(255*(v+(1-v)*.4)) for v in C[lo[1]]),8,sc=1+.05*math.sin(n*.9))
    elif n<NB and two: put(c,'THE RING IS SHRINKING',W/2,y,84,(255,214,70))
    elif n<NB and sum(al)>2: put(c,'WHO YOU GOT?' if sum(al)>2 else 'THE RING IS SHRINKING',W/2,y,84,(255,214,70))
    if n>=NB-6:
        u=min(1,(n-NB+6)/8); c.set_source_rgba(.02,.02,.05,.72*u); c.paint()
        g=cairo.RadialGradient(W/2,820,60,W/2,820,620); g.add_color_stop_rgba(0,*C[win],.8*u); g.add_color_stop_rgba(1,*C[win],0); c.set_source(g); c.paint()
        rg=random.Random(3); d=(n-NB+6)/FPS
        for _ in range(90):
            x0=rg.uniform(0,W); y0=rg.uniform(-900,300)+d*rg.uniform(450,900); c.save(); c.translate(x0,y0); c.rotate(rg.uniform(0,6)+d*5); c.set_source_rgba(*rg.choice(C+[(1,1,1),(1,.84,.27)]),u); c.rectangle(-9,-6,18,12); c.fill(); c.restore()
        put(c,N[win],W/2,790,190,stroke=10,a=u,sc=1+.25*(1-u)); put(c,'WINS!',W/2,990,150,(255,214,70),10,u); put(c,'WHO SHOULD BATTLE NEXT?',W/2,1190,64,a=u)
def flash(c,n):
    if NT<=n<NT+5: c.set_source_rgba(1,1,1,.8*(1-(n-NT)/5)); c.paint()
def frame(n):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); draw(c,n); flash(c,n); s.flush(); return s
def audio(path):
    sr=44100; A=np.zeros(int((NF/FPS+.1)*sr))
    def add(ts,x,v):
        i=int(ts*sr); m=min(len(x),len(A)-i)
        if m>0 and i>=0: A[i:i+m]+=x[:m]*v
    def drop(f0,f1,d,k=9):
        q=np.arange(int(d*sr))/sr; f=f1+(f0-f1)*np.exp(-q*30); return np.sin(6.2832*np.cumsum(f)/sr)*np.exp(-q*k)
    def saw(f,d,cut=6):
        q=np.arange(int(d*sr))/sr; return sum(np.sin(6.2832*f*h*q)/h for h in range(1,cut))*np.exp(-q*5/d)*np.minimum(1,q/.004)
    def pl(f,d):
        q=np.arange(int(d*sr))/sr; return np.sin(6.2832*f*q)*np.exp(-q*7/d)*np.minimum(1,q/.003)
    kick=drop(170,46,.3,10); clap=drop(420,190,.1,28)+.5*drop(900,500,.1,50); boom=drop(120,30,1.4,3)
    T0=NT/FPS; tf=ot(outs[0][0]); ts_=ot(SD) if SD else 1e9; te=ot(end)
    # cold open: heartbeat + rising tone
    for i in range(4): add(i*T0/4,kick,.9); add(i*T0/4+.11,kick,.5)
    q=np.arange(int(T0*sr))/sr; add(0,np.sin(6.2832*(90*q+150*q*q))*(q/T0),.28); add(T0,boom,.9)
    t=T0; b=0; root=[55,55,65.41,49]
    while t<te:
        bpm=128 if t<tf else (150 if t<ts_ else 178); st=60/bpm
        add(t,kick,.75)
        if b%2: add(t,clap,.4)
        f=root[(b//8)%4]*(2**(3/12) if t>ts_ else 1)
        for z in (0,.5) if t<tf else (0,.25,.5,.75): add(t+z*st,saw(f*(2 if z in(.25,.75) else 1),st*.45),.2)
        if b%4==3: add(t+st*.5,pl(f*8,.15),.12)
        t+=st; b+=1
    for e in hits:
        if ot(e[0])<te: add(ot(e[0]),drop(500+90*e[2],180,.09,25),.22)
    for o,_ in outs: add(ot(o),boom,1.1); add(ot(o),pl(1320,.5),.18)
    if SD:
        q=np.arange(int(.9*sr))/sr; add(ts_-.9,np.sin(6.2832*(160*q+320*q*q))*(q/.9)**2,.35); add(ts_,boom,1.); 
        for i in range(3): add(ts_+i*.16,saw(233,.13),.4)
    for i,x in enumerate((0,4,7,12)): add(NB/FPS-.15+i*.07,saw(220*2**(x/12),.6),.28)
    A=np.tanh(A*1.1); A=A/np.abs(A).max()*.88
    with wave.open(path,'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((A*32767).astype('<i2').tobytes())
if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[2]=='still':
        ims=[]
        for x in sys.argv[3:]:
            s=frame(min(NF-1,int(float(x)*FPS))); ims.append(Image.frombuffer('RGBA',(W,H),bytes(s.get_data()),'raw','BGRA',0,1).convert('RGB').resize((540,960)))
        o=Image.new('RGB',(540*len(ims),960)); [o.paste(m,(540*i,0)) for i,m in enumerate(ims)]; o.save('/tmp/st.png')
    elif len(sys.argv)>2 and sys.argv[2]=='part':
        a,b,out=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(bytes(frame(n).get_data()))
        p.stdin.close(); sys.exit(p.wait())
    else:
        out=os.path.join(HERE,'..','videos',cfg['out']); m=NF//2
        ps=[subprocess.Popen([sys.executable,__file__,sys.argv[1],'part',str(a),str(b),f'/tmp/bp{i}.mp4']) for i,(a,b) in enumerate([(0,m),(m,NF)])]
        assert all(p.wait()==0 for p in ps); audio('/tmp/b.wav'); open('/tmp/bl.txt','w').write("file '/tmp/bp0.mp4'\nfile '/tmp/bp1.mp4'\n")
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/bl.txt','-i','/tmp/b.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True); print(out)
