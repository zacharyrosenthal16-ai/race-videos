import sys, math, subprocess, functools, colorsys, os, json
import numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","history","lib"))
from textkit import text_layer, ANTON
W,H,FPS=1080,1920,30; CX,CY,R,HW=540.0,1010.0,440.0,105.0; REST=R+30
THEME=os.environ.get('THEME','press')
HOOKS={'press':'WILL IT SURVIVE THE PRESS?','spikes':'WILL IT DODGE THE SPIKES?','jaws':'CAN IT ESCAPE THE SHARK?','blades':'WILL IT DODGE THE BLADES?'}
MODE=os.environ.get('MODE','classic')
NOUN={'press':('PRESS','IS'),'spikes':('SPIKES','ARE'),'jaws':('SHARK','IS'),'blades':('BLADES','ARE')}[THEME]
MODE_HOOKS={'hunter':f'THE {NOUN[0]} {NOUN[1]} HUNTING IT','spin':f'DODGE THE SPINNING {NOUN[0]}?',
 'cross':('2 SHARKS. 1 BALL.' if THEME=='jaws' else f'{NOUN[0]} FROM 4 SIDES?!'),
 'wreck':'CAN IT DODGE THE WRECKING BALL?'}
HOOK=os.environ.get('HOOK',MODE_HOOKS.get(MODE,HOOKS.get(THEME,'WHAT HAPPENS AT 1,000?')))
SC=1.0 if MODE in ('classic','wreck') else 0.8
RING=tuple(json.loads(os.environ.get('RING','[0.85,0.92,1.0]')))
raw=np.fromfile("frames.bin",dtype=np.float32); ints=raw.view(np.int32)
frames=[]; offs=[]; angs=[]; offs2=[]; p=0
while p<len(raw):
    n=int(ints[p]); offs.append(float(raw[p+1])); angs.append(float(raw[p+2])); offs2.append(float(raw[p+3])); p+=4; frames.append(raw[p:p+4*n].reshape(n,4)); p+=4*n
CLOSE=[min(a,b) for a,b in zip(offs,offs2)]
NS=len(frames)
ev=np.loadtxt("events.txt",dtype=float); flags={int(r[0]):int(r[3]) for r in ev}
fin=np.fromfile("final.bin",dtype=np.float32)[1:].reshape(-1,6)
EX0=NS; EX1=EX0+54; NF=EX1+30
crush_frames=sorted(f for f,v in flags.items() if v>0)
slam_close=[i for i in range(1,NS) if CLOSE[i]<1 and CLOSE[i-1]>=1]
def colr(i):
    h=(i*0.6180339)%1.0; return colorsys.hsv_to_rgb(h,0.72,1.0)
COLS=[colr(i) for i in range(1300)]; COLS[0]=(0.45,0.9,1.0)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","race"))
TEAM=os.environ.get('TEAM'); OPP=os.environ.get('OPP'); TEAMC=OPPC=None
if TEAM or OPP:
    from flags import TEAMS
    if TEAM:
        TEAMC=TEAMS[TEAM]; p=[v/255 for v in TEAMC[0]]; q=[v/255 for v in TEAMC[1]]
        lift=lambda c: tuple(min(1,v*0.85+0.15) for v in c)
        COLS=[lift(q) if i%3==2 else lift(p) for i in range(1300)]
    if OPP: OPPC=TEAMS[OPP]
@functools.lru_cache(None)
def tl(txt,size,color,glow):
    return np.asarray(text_layer(txt,size,color=color,fpath=ANTON,maxw=1000,glow=glow)).astype(np.float32)/255.0
def blend(fr,layer,cx,cy,alpha=1.0,scale=1.0):
    if scale!=1.0: layer=cv2.resize(layer,None,fx=scale,fy=scale)
    h,w=layer.shape[:2]; x0=int(cx-w/2); y0=int(cy-h/2)
    xa,ya=max(0,x0),max(0,y0); xb,yb=min(W,x0+w),min(H,y0+h)
    L=layer[ya-y0:yb-y0,xa-x0:xb-x0]; a=L[...,3:4]*alpha
    reg=fr[ya:yb,xa:xb].astype(np.float32)/255.0
    fr[ya:yb,xa:xb]=np.clip((reg*(1-a)+L[...,:3][...,::-1]*a)*255,0,255).astype(np.uint8)
yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt((xx-CX)**2+(yy-CY-60)**2)/1100
BGI=np.clip(np.stack([24-12*d,12-6*d,14-8*d],-1),0,255).astype(np.uint8)
def plate_shape(cr,face,top=True,alpha=1.0):
    _plate_shape(cr,face,top,alpha)
    if OPPC and THEME!='jaws': team_plate(cr,face,top,alpha)
def team_plate(cr,face,top,alpha):
    p=[v/255 for v in OPPC[0]]; q=[v/255 for v in OPPC[1]]
    a,b={'press':(78,18),'spikes':(78,46),'blades':(78,14)}.get(THEME,(78,18))
    y0,y1=(face-a,face-b) if top else (face+b,face+a)
    cr.rectangle(CX-HW,y0,2*HW,y1-y0); cr.set_source_rgba(*p,alpha); cr.fill()
    cr.rectangle(CX-HW,(y0 if top else y1-6),2*HW,6); cr.set_source_rgba(*q,alpha); cr.fill()
    cr.select_font_face('Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); fs=min(40,(y1-y0)-6); cr.set_font_size(fs)
    ab=OPPC[2]; e=cr.text_extents(ab); cr.move_to(CX-e[2]/2-e[0],(y0+y1)/2-e[3]/2-e[1])
    cr.set_source_rgba(1,1,1,alpha); cr.show_text(ab)
def _plate_shape(cr,face,top=True,alpha=1.0):
    s=-1 if top else 1; ph=78
    y0=face+s*ph; ya,yb=min(face,y0),max(face,y0)
    def rod(c1,c2):
        if top: cr.rectangle(CX-26, ya-95, 52, 95)
        else: cr.rectangle(CX-26, yb, 52, 95)
        g=cairo.LinearGradient(CX-26,0,CX+26,0); g.add_color_stop_rgba(0,*c1,alpha); g.add_color_stop_rgba(.5,*c2,alpha); g.add_color_stop_rgba(1,*c1,alpha)
        cr.set_source(g); cr.fill()
    if THEME=='jaws':
        # front-facing shark: top = head dome with eyes, bottom = chin; pink gums and big teeth meet in the middle
        Wd=HW+30
        if top:
            cr.move_to(CX-22,face-108); cr.line_to(CX+30,face-112); cr.line_to(CX-4,face-190); cr.close_path(); cr.set_source_rgba(.28,.37,.47,alpha); cr.fill()
            cr.move_to(CX-Wd,face-12); cr.curve_to(CX-Wd,face-150,CX+Wd,face-150,CX+Wd,face-12); cr.close_path()
            g=cairo.LinearGradient(0,face-140,0,face); g.add_color_stop_rgba(0,.30,.40,.50,alpha); g.add_color_stop_rgba(1,.55,.64,.72,alpha)
            cr.set_source(g); cr.fill()
            for sx in (-1,1):
                ex=CX+sx*(Wd-32); ey=face-62
                cr.arc(ex,ey,15,0,2*math.pi); cr.set_source_rgba(.02,.02,.03,alpha); cr.fill()
                cr.arc(ex-4,ey-4,4,0,2*math.pi); cr.set_source_rgba(1,1,1,alpha); cr.fill()
                cr.arc(CX+sx*28,face-105,4,0,2*math.pi); cr.set_source_rgba(.1,.12,.15,alpha); cr.fill()
            cr.rectangle(CX-Wd+18,face-30,2*(Wd-18),20); cr.set_source_rgba(.85,.35,.42,alpha); cr.fill()
            n=6; w=2*HW/n
            for k in range(n):
                x=CX-HW+k*w; cr.move_to(x+1,face-14); cr.line_to(x+w-1,face-14); cr.line_to(x+w/2,face+12); cr.close_path()
                cr.set_source_rgba(.98,.97,.92,alpha); cr.fill_preserve(); cr.set_source_rgba(.55,.5,.45,alpha); cr.set_line_width(1.5); cr.stroke()
        else:
            cr.move_to(CX-Wd,face+12); cr.curve_to(CX-Wd,face+115,CX+Wd,face+115,CX+Wd,face+12); cr.close_path()
            g=cairo.LinearGradient(0,face,0,face+100); g.add_color_stop_rgba(0,.80,.84,.87,alpha); g.add_color_stop_rgba(1,.95,.96,.97,alpha)
            cr.set_source(g); cr.fill()
            cr.rectangle(CX-Wd+18,face+10,2*(Wd-18),20); cr.set_source_rgba(.85,.35,.42,alpha); cr.fill()
            n=6; w=2*HW/n
            for k in range(n):
                x=CX-HW+k*w+w/2; cr.move_to(x-w/2+1,face+14); cr.line_to(x+w/2-1,face+14); cr.line_to(x,face-12); cr.close_path()
                cr.set_source_rgba(.98,.97,.92,alpha); cr.fill_preserve(); cr.set_source_rgba(.55,.5,.45,alpha); cr.set_line_width(1.5); cr.stroke()
        return
    if THEME=='spikes':
        rod((.3,.3,.33),(.8,.8,.85))
        bya,byb=(ya,face-46) if top else (face+46,yb)
        cr.rectangle(CX-HW,bya,2*HW,byb-bya); cr.set_source_rgba(.3,.31,.35,alpha); cr.fill()
        n=5; w=2*HW/n
        for k in range(n):
            x=CX-HW+k*w
            tip=face+2 if top else face-2; base=face-46 if top else face+46
            g=cairo.LinearGradient(x,0,x+w,0); g.add_color_stop_rgba(0,.45,.47,.52,alpha); g.add_color_stop_rgba(.5,.95,.96,1,alpha); g.add_color_stop_rgba(1,.4,.42,.47,alpha)
            cr.move_to(x+2,base); cr.line_to(x+w-2,base); cr.line_to(x+w/2,tip); cr.close_path(); cr.set_source(g); cr.fill()
        return
    if THEME=='blades':
        rod((.3,.3,.33),(.8,.8,.85))
        cr.rectangle(CX-HW,ya,2*HW,ph); g=cairo.LinearGradient(0,ya,0,yb)
        g.add_color_stop_rgba(0,.6,.63,.7,alpha); g.add_color_stop_rgba(1,.25,.27,.32,alpha); cr.set_source(g); cr.fill()
        n=14; w=2*HW/n
        for k in range(n):
            x=CX-HW+k*w; e=face
            if top: cr.move_to(x,e-14); cr.line_to(x+w,e-14); cr.line_to(x+w,e)
            else: cr.move_to(x,e+14); cr.line_to(x+w,e+14); cr.line_to(x+w,e)
            cr.close_path(); cr.set_source_rgba(.92,.94,.98,alpha); cr.fill()
        cr.set_source_rgba(.9,.15,.15,alpha); cr.rectangle(CX-HW,(ya+yb)/2-4,2*HW,8); cr.fill()
        return
    rod((.35,.37,.42),(.9,.92,.96))
    cr.rectangle(CX-HW,ya,2*HW,ph)
    g=cairo.LinearGradient(0,ya,0,yb)
    g.add_color_stop_rgba(0,.55,.58,.64,alpha); g.add_color_stop_rgba(.5,.32,.34,.39,alpha); g.add_color_stop_rgba(1,.2,.21,.25,alpha)
    cr.set_source(g); cr.fill()
    sy=face-18 if top else face
    cr.save(); cr.rectangle(CX-HW,sy,2*HW,18); cr.clip()
    cr.set_source_rgba(1,.78,.05,alpha); cr.paint()
    cr.set_source_rgba(.05,.05,.05,alpha)
    for k in range(-12,12):
        x=CX-HW+k*28; cr.move_to(x,sy+18); cr.line_to(x+14,sy+18); cr.line_to(x+32,sy); cr.line_to(x+18,sy); cr.close_path(); cr.fill()
    cr.restore()
    cr.set_line_width(3); cr.set_source_rgba(.1,.1,.12,alpha); cr.rectangle(CX-HW,ya,2*HW,ph); cr.stroke()
def crusher(cr,th,off,alpha,fly=0.0):
    cr.save(); cr.translate(CX,CY); cr.rotate(th); cr.translate(-CX,-CY)
    cr.save(); cr.translate(0,-fly); plate_shape(cr,CY-off,True,alpha); cr.restore()
    cr.save(); cr.translate(0,fly); plate_shape(cr,CY+off,False,alpha); cr.restore()
    cr.restore()
def crushers(fi):
    if fi<NS: return [(angs[fi],offs[fi])]+([(math.pi/2,offs2[fi])] if MODE=='cross' else [])
    return [(angs[NS-1],0.0)]+([(math.pi/2,0.0)] if MODE=='cross' else [])
def laser(gc,th,off,fi):
    # hunter: red aiming line along the crusher's axis
    if off<60: return
    a=0.25+0.2*math.sin(fi*0.9); ext=min(off,R)-8
    c,s_=math.cos(th),math.sin(th); ax,ay=-s_,c
    gc.save(); gc.set_dash([18,12],fi*3.0); gc.set_line_width(3); gc.set_source_rgba(1,.15,.12,a)
    gc.move_to(CX-ax*ext,CY-ay*ext); gc.line_to(CX+ax*ext,CY+ay*ext); gc.stroke(); gc.restore()
    gc.set_source_rgba(1,.2,.15,a+0.2); gc.arc(CX,CY,7,0,2*math.pi); gc.fill()
WPY=CY-R; WLEN=600.0; WRB=80.0
SPIKY=THEME in ('spikes','blades')
def wball(cr,ph,alpha,drop=(0.0,0.0),trail=()):
    bx=CX+WLEN*math.sin(ph)+drop[0]; by=WPY+WLEN*math.cos(ph)+drop[1]
    # chain: oval links from the pivot to the ball
    if drop==(0.0,0.0):
        n=22
        for k in range(n):
            u=(k+.5)/n; x=CX+(bx-CX)*u; y=WPY+(by-WRB*math.cos(ph)-WPY)*u
            cr.save(); cr.translate(x,y); cr.rotate(-ph+(math.pi/2 if k%2 else 0)); cr.scale(1,0.55)
            cr.arc(0,0,11,0,2*math.pi); cr.restore(); cr.set_line_width(5); cr.set_source_rgba(.62,.64,.7,alpha); cr.stroke()
    for j,(tp,ta) in enumerate(trail):
        tx=CX+WLEN*math.sin(tp); ty=WPY+WLEN*math.cos(tp)
        cr.arc(tx,ty,WRB,0,2*math.pi); cr.set_source_rgba(.75,.8,.9,ta*alpha); cr.fill()
    if SPIKY:
        for k in range(12):
            a=k*math.pi/6+ph
            cr.move_to(bx+math.cos(a-.18)*WRB*.92,by+math.sin(a-.18)*WRB*.92); cr.line_to(bx+math.cos(a)*(WRB+30),by+math.sin(a)*(WRB+30))
            cr.line_to(bx+math.cos(a+.18)*WRB*.92,by+math.sin(a+.18)*WRB*.92); cr.close_path(); cr.set_source_rgba(.85,.86,.9,alpha); cr.fill()
    g=cairo.RadialGradient(bx-WRB*.4,by-WRB*.4,WRB*.08,bx,by,WRB)
    g.add_color_stop_rgba(0,.78,.8,.86,alpha); g.add_color_stop_rgba(.45,.32,.34,.4,alpha); g.add_color_stop_rgba(1,.08,.08,.1,alpha)
    cr.arc(bx,by,WRB,0,2*math.pi); cr.set_source(g); cr.fill()
    cr.arc(bx,by,WRB,0,2*math.pi); cr.set_line_width(3); cr.set_source_rgba(0,0,0,alpha*.6); cr.stroke()
    # mount on the ring
    if drop==(0.0,0.0):
        cr.rectangle(CX-46,WPY-34,92,30); cr.set_source_rgba(.25,.26,.3,alpha); cr.fill()
        cr.arc(CX,WPY,15,0,2*math.pi); cr.set_source_rgba(.75,.77,.82,alpha); cr.fill()
    return bx,by
def balls_draw(cr,arr):
    for x,y,r,c in arr:
        if -40<x<W+40 and -40<y<H+40:
            col=COLS[int(c)%1300]
            if TEAMC:
                p=[v/255 for v in TEAMC[0]]; q=[v/255 for v in TEAMC[1]]
                lum=lambda c: 0.3*c[0]+0.59*c[1]+0.11*c[2]
                if lum(p)<0.22: p=[v*0.55+0.35 for v in p]
                if lum(q)<0.22: q=[v*0.55+0.35 for v in q]
                cr.arc(x,y,r,0,2*math.pi); cr.set_source_rgb(*(q if int(c)%3==2 else p)); cr.fill()
                if r>6:
                    cr.arc(x,y,r*0.86,0,2*math.pi); cr.set_line_width(max(1.5,r*0.16)); cr.set_source_rgb(*(p if int(c)%3==2 else q)); cr.stroke()
                if r>24:
                    cr.select_font_face('Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); ab=TEAMC[2]; cr.set_font_size(r*(0.85 if len(ab)<=2 else 0.62))
                    e=cr.text_extents(ab); cr.move_to(x-e[2]/2-e[0],y-e[3]/2-e[1]); cr.text_path(ab)
                    cr.set_source_rgb(0,0,0); cr.set_line_width(max(2,r*0.08)); cr.stroke_preserve(); cr.set_source_rgb(1,1,1); cr.fill()
                continue
            if r>14:
                g=cairo.RadialGradient(x-r*.35,y-r*.35,r*.1,x,y,r)
                g.add_color_stop_rgb(0,min(1,col[0]+.5),min(1,col[1]+.5),min(1,col[2]+.5)); g.add_color_stop_rgb(1,col[0]*.75,col[1]*.75,col[2]*.75)
                cr.set_source(g)
            else: cr.set_source_rgb(*col)
            cr.arc(x,y,r,0,2*math.pi); cr.fill()
            if TEAMC and r>24:
                cr.select_font_face('Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); ab=TEAMC[2]; cr.set_font_size(r*(0.9 if len(ab)<=2 else 0.7))
                e=cr.text_extents(ab); cr.move_to(x-e[2]/2-e[0],y-e[3]/2-e[1]); cr.text_path(ab)
                cr.set_source_rgb(0,0,0); cr.set_line_width(max(2,r*0.08)); cr.stroke_preserve(); cr.set_source_rgb(1,1,1); cr.fill()
rng=np.random.default_rng(2)
def count_color(n):
    if n<10: return (140,230,255)
    if n<100: return (255,205,80)
    if n<500: return (235,120,255)
    if n<1000: return (130,255,140)
    return (255,140,50)
def draw(fi):
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); cr=cairo.Context(surf)
    glowsurf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); gc=cairo.Context(glowsurf); gc.set_source_rgb(0,0,0); gc.paint()
    shake=(0,0); flash=0.0; ring_a=1; ring_s=1.0; spark=0
    if fi<NS:
        arr=frames[fi]; off=offs[fi]; count=len(arr)
        for sc in slam_close:
            if 0<=fi-sc<4: m=(4-(fi-sc))*5; shake=(rng.uniform(-m,m),rng.uniform(-m,m))
        if flags.get(fi,0)>0: spark=1
        for cf in crush_frames:
            if 0<=fi-cf<6: spark=max(spark,1-(fi-cf)/6)
        if fi>=crush_frames[-1]: shake=(rng.uniform(-6,6),rng.uniform(-6,6))
        plates_a=1
    elif fi<EX1:
        t=(fi-EX0)/FPS; count=len(fin); flash=max(0,1-t*2.4); off=0; ring_a=0; plates_a=0
        X0,Y0,VX,VY,RR,CC=fin.T; dx=X0-CX; dy=Y0-CY; dd=np.sqrt(dx*dx+dy*dy)+1; sp=520+(1-dd/R)*420
        arr=np.stack([X0+(dx/dd*sp+VX*.35)*t, Y0+(dy/dd*sp+VY*.35)*t+420*t*t, RR, CC],1)
        if fi<EX0+6: shake=(rng.uniform(-20,20),rng.uniform(-20,20))
        # plates flying off
        if MODE=='wreck': wball(cr,angs[NS-1],max(0,1-t*1.2),drop=(260*t*math.copysign(1,angs[NS-1]),700*t+900*t*t))
        else:
            for th,_ in crushers(fi): crusher(cr,th,0.0,max(0,1-t),fly=900*t+500*t*t)
        for s in range(16):
            a0=s*2*math.pi/16; am=a0+math.pi/16; o=650*t
            gc.set_line_width(9); gc.set_source_rgba(1,.6,.35,max(0,1-t*.9))
            gc.arc(CX+math.cos(am)*o,CY+math.sin(am)*o+300*t*t,R,a0+.03,a0+2*math.pi/16-.03); gc.stroke()
    else:
        k=(fi-EX1)/(NF-1-EX1); count=1; off=REST; ring_a=k; ring_s=.7+.3*(1-(1-k)**3); plates_a=k
        a0=frames[0][0]; arr=np.array([[a0[0],a0[1],a0[2]*min(1,k*1.4),0]]) if k>0.25 else np.zeros((0,4))
    cr.translate(shake[0],shake[1]+60); gc.translate(shake[0],shake[1]+60)
    if SC!=1.0:  # rotated crushers reach sideways past the screen edge: shrink the play area about the ring centre
        for c in (cr,gc): c.translate(CX,CY); c.scale(SC,SC); c.translate(-CX,-CY)
    if ring_a>0:
        gc.set_line_width(7); gc.set_source_rgba(*RING,ring_a); gc.arc(CX,CY,R*ring_s,0,2*math.pi); gc.stroke()
    balls_draw(gc,arr)
    if fi<NS or fi>=EX1:
        cl=crushers(fi) if fi<NS else [(0.0 if MODE!='spin' else angs[NS-1] % math.pi,REST)]+([(math.pi/2,REST)] if MODE=='cross' else [])
        if fi>=EX1 and MODE=='hunter': cl=[(angs[0],REST)]
        if fi>=EX1 and MODE=='spin': cl=[(angs[0],REST)]
        if MODE=='wreck':
            ph=angs[fi] if fi<NS else angs[0]
            tr=[(angs[fi-j],0.18*(1-j/5)) for j in range(1,5) if fi<NS and fi-j>=0 and abs(angs[fi-j]-angs[fi-j+1])>0.02]
            wx,wy=wball(cr,ph,plates_a,trail=tr[::-1])
        else:
            if MODE=='hunter' and fi<NS: laser(gc,cl[0][0],cl[0][1],fi)
            for th,o in cl: crusher(cr,th,o,plates_a)
    if spark>0 and MODE=='wreck':
        ph=angs[min(fi,NS-1)]; bx=CX+WLEN*math.sin(ph); by=WPY+WLEN*math.cos(ph)
        gc.set_line_width(10*spark); gc.set_source_rgba(1,.95,.8,spark); gc.arc(bx,by,WRB+14+30*(1-spark),0,2*math.pi); gc.stroke()
    elif spark>0:
        th=min(crushers(min(fi,NS-1)),key=lambda c:c[1])[0]
        gc.save(); gc.translate(CX,CY); gc.rotate(th); gc.set_source_rgba(1,1,.85,spark); gc.rectangle(-HW-30,-4,2*HW+60,8); gc.fill(); gc.restore()
    surf.flush(); glowsurf.flush()
    a=np.ndarray((H,W,4),np.uint8,buffer=glowsurf.get_data())[...,:3].copy()
    pl=np.ndarray((H,W,4),np.uint8,buffer=surf.get_data())
    small=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); g=cv2.resize(cv2.GaussianBlur(small,(0,0),5),(W,H))
    fr=cv2.addWeighted(cv2.add(BGI,a),1.0,g,(0.6 if TEAMC else 1.4),0)
    # composite plates (premultiplied ARGB) over
    al=pl[...,3:4].astype(np.float32)/255.0
    fr=np.clip(fr*(1-al)+pl[...,:3],0,255).astype(np.uint8)
    if flash>0: fr=cv2.addWeighted(fr,1-flash*.7,np.full_like(fr,255),flash*.7,0)
    txt=f"{min(count,999) if fi<NS else count:,}"
    if fi<NS and count>999: txt="999"
    col=count_color(count if fi>=NS or count<1000 else 999)
    sc=1.0
    for cf in crush_frames:
        if 0<=fi-cf<5: sc=1+0.18*(1-(fi-cf)/5)
    if EX0<=fi<EX1: sc=1+0.35*max(0,1-(fi-EX0)/10)
    if fi<EX0: blend(fr,tl(HOOK,62,(255,255,255),None),CX,110,alpha=.92)
    blend(fr,tl(txt,170,col,col),CX,235,scale=sc)
    if EX0<=fi<EX1: blend(fr,tl("LIMIT BROKEN",58,(255,200,120),(255,120,40)),CX,360)
    else: blend(fr,tl("MAX 999",44,(200,200,210),None),CX,350,alpha=.85)
    return cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)
def chunk(a,b,out):
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",out+".tmp.mp4"],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(draw(i).tobytes())
    p.stdin.close(); p.wait(); os.rename(out+".tmp.mp4",out)
if __name__=="__main__":
    print("NF",NF,"NS",NS, "slams",slam_close)
    if sys.argv[1]=="still":
        fs=list(map(int,sys.argv[2:]))
        ims=[cv2.resize(cv2.cvtColor(draw(f),cv2.COLOR_RGB2BGR),(270,480)) for f in fs]
        rows=[np.hstack(ims[i:i+4]) for i in range(0,len(ims),4)]
        cv2.imwrite("sheet.jpg",np.vstack(rows))
    else: chunk(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
