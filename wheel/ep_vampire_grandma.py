"""A vampire hunts you, your grandma saves you. python3 ep_vampire_grandma.py [still t..|part a b out]  (t = seconds in the original voice track)"""
import sys,os,re,json,subprocess,wave
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from toon import *
WK=HERE+'/work/vampire_grandma'; FPS=30
LN="""0.02 One 0.30 wheel 0.64 picks 1.00 what 1.26 hunts 1.62-2.0 you 2.06 THE 2.62-2.96 VAMPIRE
3.88 The 4.04 other 4.26 picks 4.68 what 4.92 saves 5.28-5.6 you 6.14 YOUR 6.30-6.76 GRANDMA
7.50 He 7.66 hasn't 8.02 eaten 8.28 in 8.58 300 9.02-9.4 years 9.70 She 10.54 puts 10.80 garlic 11.22 in 11.50-12.00 everything
12.70 Do 12.88 you 13.10 survive 13.54 the 13.78-14.24 night?
14.64 You 14.82 wake 15.08 up 15.28 in 15.42 a 15.50-15.86 coffin 16.56 It 16.68 is 16.84 not 17.16 your 17.48-17.88 coffin
V 18.34 You're 18.58 in 18.70 my 18.92-19.28 bed.
19.68 Survival 20.20-20.7 odds: 20.98-21.4 30%
21.52 So 22.56 you 22.94-23.32 run 23.90 You 24.08 pass 24.36 a 24.52-24.76 mirror 25.30 Good 25.52-26.0 news: 26.20 you're 26.40-26.70 alone 27.28 Bad 27.56-28.0 news: 28.20 Vampires 28.96 don't 29.24 show 29.48 up 29.72 in 29.86-30.14 mirrors
30.88 His 31.08 eyes 31.50 start 31.88 to 32.04-32.4 glow 32.64 Your 33.14 legs 33.50 stop 33.86-34.2 working 34.28 Three 35.04-35.62 percent
V 35.96 Nobody 36.28 is 36.60 coming 36.84 for 37.16-37.44 you.
37.80 Then 38.02 the 38.38 castle 38.76 door 39.18 creaks 39.64-40.08 open
G 40.50-41.18 Shoes.
41.38 The 41.56 vampire 41.92 looks 42.36-42.7 down 42.76 He 43.40 takes 43.70 off 43.88 his 44.08-44.42 shoes
V 44.92 Look 45.10 into 45.38 my 45.58-46.12 eyes!
G 46.44 Not 46.64 without 46.88 my 47.10-47.6 glasses, 47.82-47.98 dear.
48.40 They 48.54 are 48.72 on 48.90 her 49.08-49.4 head 49.44 So 50.18 he 50.48 goes 50.80 for 51.02 the 51.16-51.74 bite 52.00 Big 52.26-52.6 mistake. 52.70 She 53.46 is 53.68-54.1 81 54.16 years 54.48-54.8 old 54.82 and 55.14 90 55.48 percent 55.88-56.74 garlic
V 56.80 Oh 57.00-57.40 no.
58.04 He 58.16 turns 58.52 into 58.78 a 59.00-59.60 bat 59.86 Then 60.16 a 60.46 very 60.80 sick 61.20-61.80 bat 62.16 Then 62.46-63.48 dust 63.74 She 63.92 sweeps 64.36 him 64.54-64.80 up
65.30 Survival 65.80-66.4 odds: 66.56-67.3 99%
67.40 You 68.24 ask 68.54 how 68.72 she 68.90 found 69.20-69.60 you 69.98 She 70.08 holds 70.40 up 70.54 her 70.70-71.12 phone
G 71.40 41 72.00 missed 72.56-73.10 calls.
73.38-73.9 Follow 73.98 before 74.38 she 74.64 calls 74.88 your 75.08-75.86 mother"""
LINES=[]
for l in LN.split('\n'):
    who='N'
    if l[1]==' ' and l[0] in 'VG': who,l=l[0],l[2:]
    m=re.findall(r'([\d.]+)(?:-([\d.]+))? (\S+)',l); ws=[[float(a),float(b) if b else None,w] for a,b,w in m]
    for i,w in enumerate(ws): w[1]=w[1] or ws[i+1][0]
    LINES.append((who,ws))
# captions: up to 3 words at a time
CAP=[]
for who,ws in LINES:
    i=0
    while i<len(ws):
        g=[ws[i]]; i+=1
        while i<len(ws) and len(g)<3 and sum(len(q[2]) for q in g)+len(ws[i][2])<15 and ws[i][0]-g[-1][1]<.3 and not ws[i][2][0].isupper(): g.append(ws[i]); i+=1
        CAP.append((g[0][0],g[-1][1]+.12,who,g))
def talk(t,who): return max([abs(sin(t*21))*.9+.1 for w,ws in LINES if w==who for a,b,_ in ws if a<=t<=b] or [0])
# tighten silences: long pauses become short ones, comic pauses keep a beat
allw=sorted((a,b) for _,ws in LINES for a,b,_ in ws); KEEP=[]; cur=0.
for (a,b),(a2,b2) in zip(allw,allw[1:]):
    g=a2-b; lim=.30
    if any(abs(b-x)<.1 for x in(41.18,57.4)): lim=.42
    if g>lim: KEEP.append((cur,b+lim*.6)); cur=a2-lim*.4
KEEP.append((cur,76.0)); SP=1.05; TAIL=.5
DUR=sum(b-a for a,b in KEEP)/SP+TAIL; NF=int(DUR*FPS)
def src(o):
    o*=SP
    for a,b in KEEP:
        if o<b-a: return a+o
        o-=b-a
    return 75.95+o
def out(s):
    o=0
    for a,b in KEEP:
        if s<a: return o/SP
        if s<=b: return (o+s-a)/SP
        o+=b-a
    return o/SP
# ------------------------------------------------------------------ wheel
RED=['WEREWOLF','A CLOWN','KRAKEN','THE VAMPIRE','BANSHEE','MINOTAUR','A SWAMP','YETI']; BLUE=['ZEUS','A GOOSE','BIGFOOT','YOUR GRANDMA','A KNIGHT','YOUR DENTIST','ONE DUCK','A WIZARD']
RED[6]='MUMMY'
def wheel(c,cx,cy,r,names,ang,pals,win,hot):
    n=len(names); glow(c,cx,cy,r*1.35,pals[0],.35)
    for i in range(n):
        a0=ang+i*2*pi/n-pi/n; c.new_path(); c.move_to(cx,cy); c.arc(cx,cy,r,a0,a0+2*pi/n); c.close_path()
        k=pals[i%2] if not(hot and i==win) else (1,.82,.2); fs(c,k,8)
        c.save(); c.translate(cx,cy); c.rotate(ang+i*2*pi/n); put(c,names[i],r*.63,0,52,(255,255,255) if not(hot and i==win) else (30,10,30),5 if not(hot and i==win) else 0,maxw=r*.62); c.restore()
    c.new_path(); c.arc(cx,cy,r,0,2*pi); c.set_source_rgb(*hx('ffc93c')); c.set_line_width(20); c.stroke_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    for i in range(24): ell(c,cx+cos(i*pi/12)*r,cy+sin(i*pi/12)*r,7,7); c.set_source_rgb(1,1,.9); c.fill()
    ell(c,cx,cy,46,46); fs(c,hx('ffc93c'),8)
def wang(t,t0,t1,win,n):  # lands with the winner at the top pointer
    end=-pi/2-win*2*pi/n; u=cl((t-t0)/(t1-t0)); return end-(1-u)**2.6*(2*pi*5+.6)
def scene_wheel(c,t):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.20,.03,.07); g.add_color_stop_rgb(.5,.04,.02,.07); g.add_color_stop_rgb(1,.03,.07,.24); c.set_source(g); c.paint()
    k=ease(seg(t,3.3,3.65))
    c.save(); c.translate(0,-H*k)
    w=t>=2.1; wheel(c,540,900,430,RED,wang(t,-1.4,2.1,3,8),[hx('c32232'),hx('7e1226')],3,w)
    c.new_path(); c.move_to(540,500); c.line_to(495,415); c.line_to(585,415); c.close_path(); fs(c,(1,1,1),9)
    put(c,'WHAT HUNTS YOU',540,300,110,(255,90,90),10)
    if w:
        u=max(.05,back(seg(t,2.1,2.4))); glow(c,540,1000,700,(1,.2,.25),.5*u); vampire(c,540,1560,1.25*u,t,0,.6*u,arms='cape'); put(c,'THE VAMPIRE',540,1640,190,(255,120,130),14,sc=u)
    c.translate(0,H)
    w=t>=6.0; wheel(c,540,900,430,BLUE,wang(t,3.2,6.0,3,8),[hx('2360c9'),hx('153a86')],3,w)
    c.new_path(); c.move_to(540,500); c.line_to(495,415); c.line_to(585,415); c.close_path(); fs(c,(1,1,1),9)
    put(c,'WHAT SAVES YOU',540,300,110,(110,180,255),10)
    if w:
        u=max(.05,back(seg(t,6.0,6.3))); glow(c,540,1000,700,(.3,.6,1),.5*u); grandma(c,540,1540,1.65*u,t); put(c,'YOUR GRANDMA',540,1640,180,(170,215,255),14,sc=u)
    c.restore()
def scene_vs(c,t):
    foc=0 if t<9.55 else (1 if t<12.35 else .5)
    d={0:180,1:-180,.5:0}[foc]; p0={0:0,1:180,.5:-180}[foc]; u=ease(seg(t,{0:7.15,1:9.55,.5:12.35}[foc],{0:7.45,1:9.85,.5:12.65}[foc])); dx=p0+(d-p0)*u
    for side,(ca,cb) in enumerate(((hx('5a0f22'),hx('a01f38')),(hx('0d2250'),hx('2458b0')))):
        c.save(); c.new_path()
        P=[(0,0),(700+dx,0),(380+dx,H),(0,H)] if side==0 else [(700+dx,0),(W,0),(W,H),(380+dx,H)]
        for q in P: c.line_to(*q)
        c.close_path(); c.clip(); c.set_source_rgb(*ca); c.paint(); cx0,cy0=(270,860) if side==0 else (810,860)
        for i in range(12): a=i*pi/6+t*.25; c.move_to(cx0,cy0); c.line_to(cx0+cos(a)*2200,cy0+sin(a)*2200); c.line_to(cx0+cos(a+pi/12)*2200,cy0+sin(a+pi/12)*2200); c.close_path(); c.set_source_rgb(*cb); c.fill()
        if side==0: vampire(c,290+dx*.6,1440,1.2+.1*(foc==0)*u,t,.5+.5*sin(t*6) if 8<t<9.4 else 0,.5,arms='hip')
        else:
            grandma(c,790+dx*.55,1420,1.35+.15*(foc==1)*u,t,0,'hip','happy' if foc==1 else 'open')
            if foc==1:
                for i in range(16):
                    z=(t-10.5)*900-i*95; 
                    if z>0: garlic(c,330+(i*263)%760,-80+z,.95+.25*(i%3),t*3+i)
        c.restore()
    c.move_to(700+dx,0); c.line_to(380+dx,H); c.set_source_rgb(1,1,1); c.set_line_width(14); c.stroke()
    if foc==.5: put(c,'DO YOU',540,860,190,(255,255,255),16,sc=back(seg(t,12.65,12.95))); put(c,'SURVIVE?',540,1060,230,(255,214,70),18,sc=back(seg(t,13.05,13.35)))
    else: put(c,'VERY HUNGRY' if foc==0 else 'EXTRA GARLIC',540,330,150,(255,130,140) if foc==0 else (170,215,255),13,sc=back(u))
def odds(c,v,t0,t,col=None):
    a=ease(seg(t,t0,t0+.2)); col=col or ((90,220,120) if v>60 else ((255,200,60) if v>20 else (255,70,60)))
    c.save(); c.translate(0,-260*(1-a)); c.new_path(); x,y,w,h=90,150,900,150
    c.rectangle(x,y,w,h); c.set_source_rgba(.04,.03,.07,.88); c.fill_preserve(); c.set_source_rgb(1,1,1); c.set_line_width(6); c.stroke()
    put(c,'SURVIVAL ODDS',x+225,y+46,50); c.rectangle(x+30,y+88,w-60,36); c.set_source_rgb(.2,.19,.25); c.fill(); c.rectangle(x+30,y+88,(w-60)*v/100,36); c.set_source_rgb(*[q/255 for q in col]); c.fill()
    put(c,f'{v:.0f}%',x+w-130,y+44,78,col,sc=1+.12*max(0,sin(t*10)) if v<20 else 1); c.restore()
def shake(c,t,t0,p=26):
    d=t-t0
    if 0<=d<.35: c.translate(p*(1-d/.35)*sin(d*90),p*(1-d/.35)*cos(d*70))
def bang(c,x,y,t,t0,s='BONK!'):
    d=t-t0
    if 0<=d<.6:
        u=max(.05,back(d/.14)); c.save(); c.translate(x,y); c.scale(u,u); c.new_path()
        for i in range(20): r=190 if i%2 else 270; c.line_to(cos(i*pi/10)*r,sin(i*pi/10)*r*.7)
        c.close_path(); fs(c,(1,.85,.2),12); c.restore(); put(c,s,x,y,120,(220,40,40),10,sc=u,rot=-.1)
def cam(c,z,x,y): c.translate(x,y); c.scale(z,z); c.translate(-x,-y)
def coffin(c,x,y,s,lid=0,inside=None,rot=0):
    """standing coffin, centre x, bottom y, 900*s tall; lid slides right 0..1"""
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    def shp(k=1): c.new_path(); [c.line_to(a*k,-450+(b+450)*k) for a,b in((-130,-900),(130,-900),(240,-650),(150,0),(-150,0),(-240,-650))]; c.close_path()
    shp(); fs(c,hx('5b3322'),14); shp(.88); fs(c,hx('a3142f'),9)
    c.save(); shp(.88); c.clip()
    for i in range(-4,5):
        for j in range(8): ell(c,i*64+(32 if j%2 else 0),-60-j*110,7,7); c.set_source_rgb(*hx('6d0a1e')); c.fill()
    curve(c,[(-130,-790),(0,-812),(130,-790),(138,-660),(0,-640),(-138,-660)]); fs(c,hx('f1e9ef'),8)
    c.restore()
    if inside: inside()
    if lid<1:
        c.save(); c.translate(lid*560,lid*40); c.rotate(lid*.25); shp(); fs(c,hx('6f4029'),14); shp(.84); c.set_source_rgb(*hx('4a2818')); c.set_line_width(8); c.stroke()
        c.rectangle(-26,-720,52,300); fs(c,hx('ffc93c'),8); c.restore()
    c.restore()
def spiral(c,x,y,r,t,a=1):
    c.new_path()
    for i in range(90): q=i/90; th=q*6*pi-t*9; c.line_to(x+cos(th)*r*q,y+sin(th)*r*q)
    c.set_source_rgba(1,.25,.35,a); c.set_line_width(r*.07); c.stroke()
def mirror(c,x,y,w,h,inner):
    curve(c,[(x-w/2-50,y-h/2),(x-w*.3,y-h/2-70),(x,y-h/2-130),(x+w*.3,y-h/2-70),(x+w/2+50,y-h/2),(x+w/2+62,y),(x+w/2+50,y+h/2+40),(x,y+h/2+70),(x-w/2-50,y+h/2+40),(x-w/2-62,y)]); fs(c,hx('d9a437'),13)
    ell(c,x,y-h/2-74,30,30); fs(c,hx('b3122e'),8)
    c.save(); ell(c,x,y,w/2,h/2); c.clip(); g=cairo.LinearGradient(x-w/2,y-h/2,x+w/2,y+h/2); g.add_color_stop_rgb(0,.55,.68,.85); g.add_color_stop_rgb(.5,.80,.90,.98); g.add_color_stop_rgb(1,.45,.56,.76); c.set_source(g); c.paint(); inner()
    for q in(0,110): c.new_path(); c.move_to(x-w*.45+q,y+h*.3); c.line_to(x+w*.05+q,y-h*.5); c.line_to(x+w*.05+q+46,y-h*.5); c.line_to(x-w*.45+q+46,y+h*.3); c.close_path(); c.set_source_rgba(1,1,1,.22); c.fill()
    c.restore(); ell(c,x,y,w/2,h/2); c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
def door(c,x,fl,w,h,k):
    """double door; k = how far open"""
    def arch(W_): c.new_path(); c.move_to(x-W_/2,fl); c.line_to(x-W_/2,fl-h*.62); c.curve_to(x-W_/2,fl-h*.95,x-W_*.2,fl-h,x,fl-h*1.04); c.curve_to(x+W_*.2,fl-h,x+W_/2,fl-h*.95,x+W_/2,fl-h*.62); c.line_to(x+W_/2,fl); c.close_path()
    arch(w+90); fs(c,hx('5c5878'),12); arch(w); g=cairo.LinearGradient(0,fl-h,0,fl); g.add_color_stop_rgb(0,.55,.72,1); g.add_color_stop_rgb(1,1,.96,.8); c.set_source(g); c.fill()
    return arch
def leaves(c,x,fl,w,h,k,arch):
    c.save(); arch(w); c.clip()
    for sd in(-1,1):
        ww=w/2*(1-k*.86); x0=x-w/2 if sd<0 else x+w/2-ww; c.rectangle(x0,fl-h*1.1,ww,h*1.1); fs(c,hx('6a3c26'),12)
        for i in range(1,4): c.move_to(x0+ww*i/4,fl-h*1.1); c.line_to(x0+ww*i/4,fl); 
        c.set_source_rgb(*hx('40210f')); c.set_line_width(7); c.stroke()
        for yy in(.22,.72): c.rectangle(x0,fl-h*yy,ww,26); fs(c,hx('3a3a48'),6)
        hx_=x0+ww-26 if sd<0 else x0+26
        c.new_path(); c.arc(hx_,fl-h*.45,20*(1-k*.6),0,2*pi); c.set_source_rgb(*hx('ffc93c')); c.set_line_width(10); c.stroke()
    c.restore(); arch(w); c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
def dust(c,x,y,s,k=1):
    curve(c,[(x-150*s,y),(x-90*s,y-50*s*k),(x-20*s,y-105*s*k),(x+40*s,y-90*s*k),(x+110*s,y-36*s*k),(x+160*s,y),(x,y+14*s)]); fs(c,hx('a9a3b8'),10)
    random.seed(3)
    for i in range(14): ell(c,x+random.uniform(-90,90)*s,y-random.uniform(5,48)*s*k,5*s,4*s); c.set_source_rgb(*hx('77718a')); c.fill()
def puff(c,x,y,t,t0,col=(.85,.82,.95),r=1,d0=.75):
    d=(t-t0)/d0
    if 0<=d<1:
        R=(90+260*ease(d))*r
        for e in(10,0):
            for i in range(12): a=i*pi/6+.3; ell(c,x+cos(a)*R,y+sin(a)*R*.85,(110+18*(i%2))*r*(1-d)+e,(100+18*(i%2))*r*(1-d)+e); c.set_source_rgb(*(INK if e else col)); c.fill()
        ell(c,x,y,230*r*(1-d),220*r*(1-d)); c.set_source_rgb(*col); c.fill()
def statcard(c,t):
    """she is 81 years old and 90 percent garlic"""
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.05,.14,.34); g.add_color_stop_rgb(1,.10,.32,.62); c.set_source(g); c.paint()
    for i in range(0,20): c.move_to(0,i*100+(t*40)%100); c.line_to(W,i*100+(t*40)%100); c.move_to(i*100,0); c.line_to(i*100,H)
    c.set_source_rgba(1,1,1,.07); c.set_line_width(4); c.stroke()
    put(c,'YOUR GRANDMA',540,190,140,(255,255,255),13)
    grandma(c,330,1400,1.6,t,0,'hip','open' if t<55.8 else 'happy',look=1)
    k=ease(seg(t,53.0,56.1)); x0,y0,w,h=700,560,250,800
    c.rectangle(x0,y0,w,h); fs(c,(.07,.1,.2),12,(1,1,1)); c.save(); c.rectangle(x0+8,y0+8,w-16,h-16); c.clip(); yy=y0+h-h*.9*k
    c.rectangle(x0,yy,w,h); c.set_source_rgb(*hx('e9dfc6')); c.fill()
    for r in range(9):
        for q in range(3): 
            gy=y0+h-50-r*88
            if gy>yy-10: garlic(c,x0+48+q*78+(18 if r%2 else 0),gy,.62,.2*sin(r*3+q))
    c.restore(); c.rectangle(x0,y0,w,h); c.set_source_rgb(1,1,1); c.set_line_width(10); c.stroke()
    put(c,'AGE: 81',330,420,120,(255,214,70),12,sc=back(seg(t,53.55,53.8)))
    put(c,f'{90*k:.0f}%',825,480,130,(255,214,70),12); put(c,'GARLIC' if t>55.3 else '???',825,1430,92,(255,255,255),11,maxw=300)
def draw(c,t):
    c.save()
    if t<7.15: scene_wheel(c,t)
    elif t<14.45: scene_vs(c,t)
    elif t<18.15:                                     # the coffin
        z=1+.10*seg(t,14.45,16.2) if t<16.3 else 1
        if t<16.3: cam(c,1.5*z,540,1000)
        castle(c,t,0,.7); L=ease(seg(t,14.7,15.35))
        def ins():
            c.save(); c.translate(0,-60); you(c,0,-30,1.62,t,'closed' if t<15.3 else 'wide',(sin(t*4) if t<16.3 else (-1 if t<17 else 1),0),'wavy'); c.restore()
        coffin(c,540,1600,1.35 if t<16.3 else 1.2,L,ins)
        if t>=16.3:
            u=back(seg(t,16.75,17.0)); c.save(); c.translate(540,360); c.rotate(-.05); c.scale(max(.05,u),max(.05,u)); c.rectangle(-400,-90,800,180); fs(c,hx('ffc93c'),12); c.restore(); put(c,'PROPERTY OF: VAMPIRE',540,360,104,(40,20,30),0,sc=max(.05,u),maxw=740,rot=-.05)
        vignette(c,.6)
    elif t<19.55:                                     # you're in my bed
        castle(c,t,200,.45); cam(c,1+.14*seg(t,18.15,19.5),540,760); glow(c,540,760,800,(.9,.1,.25),.35); vampire(c,540,2180,2.35,t,talk(t,'V'),.6,'angry',look=0); vignette(c,.75)
    elif t<21.5:
        castle(c,t,200,.75); coffin(c,320,1560,1.05,1,lambda:you(c,0,-70,1.6,t,'wide',(1,-.4),'scream','up')); vampire(c,800,1560,1.2,t,0,.5,arms='hip',look=-1); vignette(c,.5); odds(c,60-30*ease(seg(t,20.3,21.0)),19.6,t)
    elif t<23.75:                                     # run
        cm=200+(t-21.5)*900; castle(c,t,cm,.85)
        for i in range(7): yy=520+i*170; xx=(i*397-t*2600)%1500-200; c.move_to(xx,yy); c.line_to(xx+210,yy); c.set_source_rgba(1,1,1,.28); c.set_line_width(8); c.stroke()
        vampire(c,210+30*sin(t*3),1520-20*abs(sin(t*6)),1.1,t,.7,.8,'angry','reach',look=1,tilt=.06); you(c,700,1740,1.5,t,'wide',(1,0),'scream','fwd',t*17,lean=.12); vignette(c,.45); odds(c,30,0,t)
    elif t<30.75:                                     # the mirror
        rv=ease(seg(t,28.15,28.55)); castle(c,t,2200,.8,carpet=False)
        cam(c,1.28-.28*rv,540,980)
        mx=540-150*rv
        mirror(c,mx,860,560,860,lambda:(c.save(),c.translate(mx,0),c.scale(-1,1),you(c,0,1390,1.55,t,'open' if t<28.2 else 'wide',(0 if t<28.6 else -1,0),'smile' if 25.3<t<28 else 'o','wave' if 25.3<t<27.3 else 'down'),c.restore()))
        if t>28.1: vampire(c,880+500*(1-rv),1620,1.25,t,.0 if t<29 else .5+.5*sin(t*7),.6,'smug','cape' if t>29.0 else 'down',look=-1)
        # you from behind: cap and shoulders
        bx=mx-20; c.save(); c.translate(bx,1830); c.scale(1.9,1.9); curve(c,[(-82,40),(-76,-150),(0,-182),(76,-150),(82,40)]); fs(c,YOU['coat']); ell(c,0,-250,92,86); fs(c,YOU['hat']); curve(c,[(-90,-232),(0,-206),(90,-232),(86,-196),(0,-172),(-86,-196)]); fs(c,YOU['hat2'],8); c.restore()
        if 25.9<t<27.2: put(c,'ALONE!',540,415,160,(120,235,140),15,sc=back(seg(t,26.15,26.4)),rot=-.06)
        if 27.4<t<28.15: put(c,'. . .',540,415,200,(255,255,255),14)
        vignette(c,.5)
    elif t<32.6:                                      # eyes glow
        castle(c,t,2400,.3); cam(c,1+.35*seg(t,30.75,32.6),540,700); k=ease(seg(t,31.1,32.1)); glow(c,540,760,900,(1,.05,.15),.45*k); vampire(c,540,2350,2.7,t,0,.3+.9*k,'angry','reach'); vignette(c,.8)
    elif t<35.9:                                      # legs stop
        castle(c,t,2400,.65,tint=(1,.3,.25)); cam(c,1+.12*seg(t,32.6,35.9),540,1400); glow(c,540,1300,700,(1,.1,.2),.35)
        for q in(-1,1): spiral(c,540+q*330,900,200,t,.5)
        j=5*sin(t*55) if t<34.2 else 0
        you(c,540+j,1720,2.3,t,'wide',(0,1 if t<34.2 else -1),'wavy' if t<34.2 else 'scream','down' if t<34.2 else 'up')
        if t>33.1:
            for q in(-1,1): put(c,'STUCK',540+q*330,1300,84,(255,214,70),10,sc=back(seg(t,33.2,33.5)),rot=q*.15)
        vignette(c,.6,(.3,0,0)); odds(c,30-27*ease(seg(t,33.6,35.0)),0,t)
    elif t<37.6:
        castle(c,t,2400,.35); cam(c,1+.15*seg(t,35.9,37.6),540,800); glow(c,540,800,900,(1,.05,.15),.3); vampire(c,540,2050,2.15,t,talk(t,'V'),.7,'smug','cape'); vignette(c,.75)
    elif t<40.3:                                      # the door
        k=ease(seg(t,38.3,40.0)); castle(c,t,2700,.45); cam(c,1+.18*seg(t,38.4,40.3),540,1150); arch=door(c,540,1440,620,1010,k); gs=1.15
        c.save(); arch(620); c.clip(); glow(c,540,1100,700,(1,1,.9),.9); grandma(c,540,1425,gs,0,0,'bag','open'); c.set_source_rgba(.06,.05,.12,.86); 
        c.restore(); c.save(); arch(620); c.clip(); c.push_group(); grandma(c,540,1425,gs,0,0,'bag','open'); p=c.pop_group(); c.set_source_rgb(.07,.05,.14); c.mask(p); c.restore()
        leaves(c,540,1440,620,1010,k,arch)
        c.new_path(); c.move_to(540-310*k,1446); c.line_to(540+310*k,1446); c.line_to(540+520*k,1920); c.line_to(540-520*k,1920); c.close_path(); c.set_source_rgba(1,.96,.8,.30*k); c.fill()
        vignette(c,.6)
    elif t<41.32:                                     # shoes.
        g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.35,.55,.95); g.add_color_stop_rgb(1,.95,.86,.7); c.set_source(g); c.paint(); c.save(); c.translate(540,800)
        for i in range(14): a=i*pi/7+t*.2; c.move_to(0,0); c.line_to(cos(a)*1800,sin(a)*1800); c.line_to(cos(a+pi/14)*1800,sin(a+pi/14)*1800); c.close_path(); c.set_source_rgba(1,1,1,.13); c.fill()
        c.restore(); cam(c,1+.07*seg(t,40.3,40.6),540,800); grandma(c,540,2130,2.9,t,talk(t,'G'),'hip','open',brow=.9); 
        if t>40.48: put(c,'"SHOES."',540,1480,260,(255,255,255),20,sc=back(seg(t,40.48,40.68)))
    elif t<42.72:                                     # looks down
        if t<42.0: castle(c,t,2700,.7); cam(c,1.05,540,800); vampire(c,540,2100,2.2,t,0,.1,'down' if t>41.8 else 'confused',tilt=.05); vignette(c,.55)
        else:
            castle(c,t,2700,.8,floor=900); cam(c,1+.1*seg(t,42,42.7),540,1200)
            random.seed(5)
            for i in range(9): ell(c,80+i*115,1430+(i%3)*60,34+6*(i%2),16); c.set_source_rgb(*hx('6b4a2a')); c.fill()
            for sd in(-1,1): limb(c,[(540+sd*150,-60),(540+sd*160,600),(540+sd*165,1060)],190,VAM['suit'],lw=10); shoe(c,540+sd*175,1230,sd,4)
            put(c,'MUD?!',540,520,210,(255,214,70),16,sc=back(seg(t,42.1,42.3)),rot=-.06)
    elif t<44.7:                                      # takes them off
        castle(c,t,2700,.85); off=t>43.55; vampire(c,400,1620,1.35,t,0,.1,'down' if t<44.1 else 'confused','hip',shoes=not off,look=1); 
        if off:
            u=back(seg(t,43.55,43.85)); shoe(c,640,1640-160*(1-u),1,1.5); shoe(c,760,1640-160*(1-u),1,1.5); put(c,'NICE SOCKS',400,330,140,(255,214,70),13,sc=back(seg(t,43.9,44.15)))
        grandma(c,880,1750,1.25,t,0,'point','open',brow=.9,flip=-1); vignette(c,.45)
    elif t<46.3:                                      # hypnosis
        castle(c,t,2700,.45,tint=(1,.3,.25)); c.translate(4*sin(t*70),3*cos(t*61)); glow(c,300,830,600,(1,.1,.2),.6)
        vampire(c,290,1600,1.3,t,talk(t,'V'),1.2,'angry','reach',shoes=False,look=1)
        for i in range(5): u=((t*1.5+i/5)%1); spiral(c,340+u*420,790+u*300,70+120*u,t,.95*(1-u*.4))
        grandma(c,840,1740,1.3,t,0,'bag','open',look=-1,flip=-1); vignette(c,.6)
    elif t<48.3:                                      # not without my glasses
        castle(c,t,2900,.7); cam(c,1+.08*seg(t,46.3,48.3),540,900); grandma(c,540,2060,2.6,t,talk(t,'G'),'hip','squint',tilt=.05*sin(t*3)); 
        vignette(c,.45)
    elif t<49.42:                                     # on her head
        castle(c,t,2900,.7); k=ease(seg(t,48.35,48.7)); cam(c,1+.55*k,540,800); grandma(c,540,2060,2.6,t,0,'hip','squint'); c.restore(); c.save()
        b=20*sin(t*14); c.save(); c.translate(810,330+b); c.rotate(.62); c.new_path(); [c.line_to(*q) for q in((-34,-150),(34,-150),(34,20),(84,20),(0,120),(-84,20),(-34,20))]; c.close_path(); fs(c,(1,.84,.27),12); c.restore()
    elif t<51.95:                                     # goes for the bite
        u=ease(seg(t,50.2,51.5)); castle(c,t,2900+300*u,.5,tint=(1,.3,.25)); cam(c,1+.15*u,600,900)
        vampire(c,230+270*u,1620-120*sin(u*pi),1.35,t,.4+.6*u,.9,'angry','cape' if t<50.3 else 'fwd',shoes=False,look=1,tilt=.20*u); grandma(c,850,1740,1.35,t,0,'bag','squint' if t<51.2 else 'open',look=-1,flip=-1); vignette(c,.6,(.25,0,0))
    elif t<52.68:
        c.set_source_rgb(.06,.02,.05); c.paint(); glow(c,540,900,1000,(1,.1,.2),.6); shake(c,t,52.0,36); put(c,'BIG',540,760,360,(255,255,255),24,sc=back(seg(t,51.95,52.12))); put(c,'MISTAKE',540,1080,330,(255,80,80),22,sc=back(seg(t,52.22,52.4)))
    elif t<56.76: statcard(c,t)
    elif t<57.95:
        castle(c,t,3200,.6,tint=(.5,1,.3)); cam(c,1+.12*seg(t,56.76,57.9),540,800); k=ease(seg(t,56.8,57.3)); glow(c,540,800,800,(.5,.9,.2),.4*k); vampire(c,540,2150,2.3,t,.9 if t>57 else .4,0,'shock','face',shoes=False,sick=k); vignette(c,.55)
    elif t<63.66:                                     # bat, sick bat, dust
        castle(c,t,3200,.8)
        if t<58.5: vampire(c,500,1600,1.25,t,.4,0,'shock','face',shoes=False,sick=1)
        elif t<59.85: bat(c,500+60*sin(t*5),900+50*sin(t*9),1.7,t); put(c,'BAT',540,330,210,(255,255,255),16,sc=back(seg(t,58.95,59.15)))
        elif t<62.45: q=seg(t,59.85,62.3); bat(c,500+190*sin(t*6),850+430*q*q+40*sin(t*13),1.7,t,1,8); put(c,'SICK BAT',540,330,210,(170,230,90),16,sc=back(seg(t,60.75,60.95)))
        else: dust(c,500,1480,1.6,ease(seg(t,62.5,62.85))); shoe(c,760,1490,1,1.4); shoe(c,880,1490,1,1.4); put(c,'DUST',540,330,230,(215,210,235),16,sc=back(seg(t,62.5,62.7)))
        puff(c,500,1000,t,58.45); puff(c,500,1300,t,62.35,hx('a9a3b8'),1.2,.9)
        if t<62.3: grandma(c,920,1780,1.05,t,0,'bag','open',look=-1,flip=-1)
        vignette(c,.45)
    elif t<65.25:                                     # sweeps him up
        castle(c,t,3200,.95); sw=sin((t-63.66)*9); k=1-.75*seg(t,63.9,65.2); dust(c,690+20*sw,1500,1.3*max(.3,k),k); grandma(c,350,1500,1.75,t,0,'broom','happy',sweep=.6+.5*sw)
        for i in range(10): d=(t*2+i*.37)%1; ell(c,740+d*300,1470-240*d*(.5+.5*((i*37)%10)/10)-i*6,12*(1-d)+3,10*(1-d)+3); c.set_source_rgba(.75,.72,.83,1-d); c.fill()
        vignette(c,.4)
    elif t<67.38: castle(c,t,3200,1.); you(c,290,1740,1.5,t,'open',(1,-.2),'smile','up' if t>66.5 else 'down'); grandma(c,760,1740,1.55,t,0,'bag','happy'); vignette(c,.4); odds(c,3+96*ease(seg(t,65.5,66.7)),65.25,t)
    elif t<69.9: castle(c,t,3500,.9); you(c,300,1740,1.75,t,'wide',(1,-.2),'o','wave'); grandma(c,790,1740,1.55,t,0,'bag','open',look=-1); put(c,'HOW?!',300,800,150,(255,255,255),13,sc=back(seg(t,68.5,68.8)),rot=-.08); vignette(c,.4)
    elif t<71.3: castle(c,t,3500,.8); u=ease(seg(t,69.9,70.6)); cam(c,1+.55*ease(seg(t,70.5,71.3)),730,900); grandma(c,500,1740,1.95,t,0,'phone' if t>70.05 else 'bag','open',brow=.9); vignette(c,.45)
    elif t<73.3:                                      # the phone
        castle(c,t,3500,.4); k=ease(seg(t,71.3,71.55)); c.save(); c.translate(540,880+900*(1-k)); c.rotate(.03*sin(t*30)*(1 if t<72.6 else 0))
        def rr(w,h,r): c.new_path(); c.arc(w/2-r,-h/2+r,r,-pi/2,0); c.arc(w/2-r,h/2-r,r,0,pi/2); c.arc(-w/2+r,h/2-r,r,pi/2,pi); c.arc(-w/2+r,-h/2+r,r,pi,1.5*pi); c.close_path()
        rr(720,1240,80); fs(c,hx('1a1a22'),14); rr(650,1160,50); c.set_source_rgb(.94,.96,1); c.fill(); c.save(); rr(650,1160,50); c.clip()
        c.rectangle(-325,-580,650,330); c.set_source_rgb(*hx('e5323f')); c.fill(); n=int(1+40*ease(seg(t,71.5,72.5))); put(c,str(n),0,-450,210); put(c,'MISSED CALLS',0,-305,74)
        for i in range(9):
            y=-190+i*120-420*ease(seg(t,71.6,72.9)); y=(y+190)%1080-190 if y<-190 else y
            c.rectangle(-325,y-58,650,112); c.set_source_rgb(*((.94,.96,1) if i%2 else (.86,.90,.98))); c.fill(); ell(c,-250,y,38,38); c.set_source_rgb(*hx('ff7fa6')); c.fill(); put(c,'G',-250,y,50); put(c,'GRANDMA',-60,y-2,56,(40,40,60)); put(c,'MISSED',220,y-2,44,(229,50,63))
        c.rectangle(-325,-580,650,330); c.set_source_rgb(*hx('e5323f')); c.fill(); put(c,str(n),0,-450,210); put(c,'MISSED CALLS',0,-305,74)
        c.restore(); c.restore(); vignette(c,.4)
    else:
        castle(c,t,3500,.9); grandma(c,760,1740,1.75,t,0,'call','open',look=-1,glasses='eyes'); you(c,300,1740,1.65,t,'wide',(1,-.3),'scream' if t>74.9 else 'wavy','up' if t>74.9 else 'down'); u=max(.05,back(seg(t,73.35,73.6))); c.save(); c.translate(540,360); p=1+.05*sin(t*9); c.scale(u*p,u*p); c.rectangle(-300,-95,600,190); fs(c,hx('ff3355'),14,(1,1,1)); c.restore(); put(c,'FOLLOW',540,360,150,sc=u*p); vignette(c,.4)
    c.restore()
    for a,b,who,g in CAP:
        ws=[k[2] for k in g]
        if a<=t<b and not any(k in('THE','VAMPIRE','YOUR','GRANDMA','Shoes.','mistake.','Big') for k in ws) and not (71.3<t<73.2) and not (51.95<t<52.68):
            tw=[T(w[2].upper(),104,(255,255,255),12)[1] for w in g]; tot=sum(tw)+22*(len(g)-1); sc=min(1,980/tot); x=540-tot*sc/2
            for w,q in zip(g,tw):
                on=w[0]<=t<w[1]+.03; col=((255,214,70) if who=='N' else ((255,130,140) if who=='V' else (255,170,205))) if on else (255,255,255)
                put(c,w[2].upper(),x+q*sc/2,1590 if t>=7.15 else 1790,104,col,12,sc=sc*(1.08 if on else 1)); x+=(q+22)*sc
            break
def frame(n):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); draw(c,src(n/FPS)); s.flush(); return s
# ------------------------------------------------------------------ sound
def audio(path):
    sr=44100; raw=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',WK+'/vo.mp3','-f','s16le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout
    v=np.frombuffer(raw,'<i2').astype(np.float32)/32768; parts=[]
    for a,b in KEEP:
        p=v[int(a*sr):int(b*sr)].copy(); f=min(200,len(p)//2); p[:f]*=np.linspace(0,1,f); p[-f:]*=np.linspace(1,0,f); parts.append(p)
    with wave.open('/tmp/vk.wav','w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.concatenate(parts)*32000).astype('<i2').tobytes())
    raw=subprocess.run(['ffmpeg','-nostdin','-v','error','-i','/tmp/vk.wav','-af',f'atempo={SP}','-f','s16le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout
    v=np.frombuffer(raw,'<i2').astype(np.float32)/32768; N=int((NF/FPS+.05)*sr); A=np.zeros(N); v=v[:N]; A[:len(v)]=v/np.abs(v).max()*.85
    B=np.zeros(N)
    def add(ts,x,g):
        i=int(ts*sr); m=min(len(x),N-i)
        if i>=0 and m>0: B[i:i+m]+=x[:m]*g
    def q(d): return np.arange(int(d*sr))/sr
    def drop(f0,f1,d,k): z=q(d); return np.sin(6.2832*np.cumsum(f1+(f0-f1)*np.exp(-z*25))/sr)*np.exp(-z*k)
    def bell(f,d): z=q(d); return (np.sin(6.2832*f*z)+.5*np.sin(6.2832*f*2.76*z)*np.exp(-z*4))*np.exp(-z*5/d)*np.minimum(1,z/.003)
    def bass(f,d): z=q(d); return sum(np.sin(6.2832*f*h*z)/h**1.3 for h in(1,2,3,4))*np.exp(-z*3/d)*np.minimum(1,z/.01)
    boom=drop(130,32,1.3,3.2); kick=drop(150,48,.25,11); tick=drop(2200,1500,.03,90)
    for t0,t1,st in((0,2.1,-1.4),(3.5,6.0,3.2)):
        last=None
        for i in range(int(out(t0)*200),int(out(t1)*200)):
            a=int(wang(src(i/200),st,t1,3,8)/(pi/8))
            if last is not None and a!=last: add(i/200,tick,.28)
            last=a
    for x in(2.1,6.0): add(out(x),boom,.6); [add(out(x)+i*.05,bell(523*2**(k/12),.7),.10) for i,k in enumerate((0,3,7) if x<3 else (0,4,7))]
    bt=60/108; k=0; root=[49,49,46.25,51.9]
    while k*bt<NF/FPS:
        s=src(k*bt); quiet=(27.3<s<28.15) or (37.6<s<41.3) or (46.3<s<49.4)
        if not quiet:
            add(k*bt,bass(root[(k//8)%4],bt*.9),.13)
            if k%2==0: add(k*bt,kick,.22)
            if s<57.9: add(k*bt+bt/2,bell(root[(k//8)%4]*8*(1 if k%4 else 1.189),.3),.022)
            else: add(k*bt+bt/2,bell(root[(k//8)%4]*8*(1.26 if k%4 else 1.5),.35),.03)
        k+=1
    def noise(d,k): z=q(d); return np.random.default_rng(2).normal(0,.35,len(z))*np.exp(-z*k)
    def creak(d,f): z=q(d); ph=np.cumsum(f+f*.35*np.sin(z*5)+8*np.sin(z*60))/sr; return (np.sign(np.sin(6.2832*ph))*.3+np.sin(6.2832*ph*3)*.2)*np.minimum(1,z*8)*np.minimum(1,(d-z)*8)*(.5+.5*np.sin(6.2832*19*z))
    for i in range(14): add(out(10.55)+i*.09,drop(520+40*(i%4),180,.07,40),.16)
    add(out(14.7),creak(.55,120),.22); add(out(15.35),boom,.5); add(out(18.15),boom,.6)
    for i in range(13): add(out(21.6)+i*.165,drop(240,90,.07,35),.3)
    [add(out(26.2)+i*.07,bell(784*2**(k/12),.5),.09) for i,k in enumerate((0,4,7))]; add(out(28.2),boom,.75); [add(out(28.25),bell(f,1.2),.06) for f in(233,247,349)]
    z=q(1.4); add(out(31.0),np.sin(6.2832*(140*z+90*z*z))*np.minimum(1,z*3)*np.minimum(1,(1.4-z)*6),.12)
    add(out(33.2),drop(300,70,.35,9),.6); add(out(35.0),boom,.5)
    add(out(38.35),creak(1.5,95),.30); add(out(40.0),boom,.35); add(out(40.48),boom,.7)
    add(out(42.0),drop(200,60,.2,14),.5)
    for x in(43.55,43.72): add(out(x),drop(260,80,.15,20),.6)
    z=q(1.5); add(out(44.75),(np.sin(6.2832*(220*z+14*np.sin(z*30)))+.5*np.sin(6.2832*331*z))*np.minimum(1,z*6)*np.minimum(1,(1.5-z)*6),.10)
    add(out(48.75),bell(1318,.6),.14); add(out(50.2),drop(900,160,.9,3),.12); add(out(51.97),boom,.9); add(out(52.22),boom,.7)
    for i in range(11): add(out(53.1)+i*.25,bell(392*2**(i/12),.25),.07)
    add(out(58.45),noise(.4,9),.3); add(out(58.5),drop(200,700,.3,6),.25)
    for i in range(6): add(out(58.7)+i*.17,noise(.07,45),.28)
    add(out(60.0),drop(700,120,2.0,1.4),.16); add(out(62.35),noise(.7,5),.35); add(out(62.4),boom,.6)
    for i in range(4): add(out(63.75)+i*.33,noise(.22,13),.3)
    [add(out(66.55)+i*.07,bell(523*2**(k/12),.7),.10) for i,k in enumerate((0,4,7,12))]
    for i in range(12): add(out(71.45)+i*.085,bell(1046 if i%2 else 1318,.12),.08)
    add(out(72.55),boom,.6); [add(out(73.4)+i*.07,bell(659*2**(k/12),.6),.09) for i,k in enumerate((0,5,9))]
    env=np.convolve(np.abs(A),np.ones(4410)/4410,'same'); B*=1-.45*np.clip(env*8,0,1)
    M=np.tanh((A+B)*1.05); M=M/np.abs(M).max()*.92
    with wave.open(path,'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((M*32767).astype('<i2').tobytes())
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='still':
        ims=[]
        for x in a[1:]:
            s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); draw(cairo.Context(s),float(x)); s.flush(); ims.append(Image.frombuffer('RGBA',(W,H),bytes(s.get_data()),'raw','BGRA',0,1).convert('RGB').resize((360,640)))
        n=8; o=Image.new('RGB',(360*min(n,len(ims)),640*((len(ims)+n-1)//n))); [o.paste(m,(360*(i%n),640*(i//n))) for i,m in enumerate(ims)]; o.save('/tmp/w.png'); print('dur',round(DUR,1))
    elif a and a[0]=='part':
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',a[3]],stdin=subprocess.PIPE)
        for n in range(int(a[1]),int(a[2])): p.stdin.write(bytes(frame(n).get_data()))
        p.stdin.close(); sys.exit(p.wait())
    else:
        m=NF//2; ps=[subprocess.Popen([sys.executable,__file__,'part',str(x),str(y),f'/tmp/wp{i}.mp4']) for i,(x,y) in enumerate([(0,m),(m,NF)])]
        assert all([p.wait()==0 for p in ps]); audio('/tmp/w.wav'); open('/tmp/wl.txt','w').write("file '/tmp/wp0.mp4'\nfile '/tmp/wp1.mp4'\n"); o=HERE+'/../videos/wheel_vampire_grandma.mp4'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','/tmp/wl.txt','-i','/tmp/w.wav','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5','-ar','44100','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o],check=True); print(o)
