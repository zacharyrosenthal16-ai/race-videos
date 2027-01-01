"""A vampire hunts you, your little brother saves you. python3 ep_vampire_brother.py [still t..|part a b out]  (t = seconds in the voice track). Brother lines are pitched up 1.2x in vo.mp3."""
import sys,os,re,json,subprocess,wave
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from toon import *
from ep_vampire_grandma import wheel,wang,odds,shake,bang,cam,coffin,spiral,mirror,door,leaves,dust,puff
WK=HERE+'/work/vampire_brother'; FPS=30
LN="""0.02 One 0.26 wheel 0.52 picks 0.92 what 1.16 hunts 1.52-1.9 you 2.08 THE 2.48-2.86 VAMPIRE
3.66 The 3.86 other 4.08 picks 4.50 what 4.74 saves 5.10-5.5 you 5.76 YOUR 6.12 LITTLE 6.36-6.76 BROTHER
7.48 One 7.74 hasn't 8.16 eaten 8.36 in 8.68 300 9.34-9.92 years 10.58 The 10.68 other 10.94 just 11.40 ate 11.58 all 11.78 your 11.94 garlic 12.28-12.70 bread
13.26 Do 13.46 you 13.62 survive 14.12 the 14.34-14.58 night?
15.26 You 15.46 wake 15.70 up 15.92 in 16.04 a 16.14-16.50 coffin 17.26 It 17.42 is 17.60 not 17.90 your 18.26-18.68 coffin
V 19.14 You're 19.38 in 19.52 my 19.72-20.14 bed.
20.58 Survival 21.06-21.6 odds: 21.88-22.60 30%
23.28 So 23.54 you 23.90-24.24 run 24.90 You 25.04 pass 25.30 a 25.48-25.74 mirror 26.32 Good 26.56-27.0 news: 27.26 you're 27.44-27.72 alone 28.40 Bad 28.70-29.24 news: 29.50 Vampires 30.06 don't 30.40 show 30.62 up 30.84 in 31.00-31.28 mirrors
32.08 His 32.28 eyes 32.70 start 33.08 to 33.24-33.56 glow 34.16 Your 34.36 legs 34.72 stop 35.08-35.50 working 36.16 Three 36.40-36.76 percent
V 37.30 Nobody 37.64 is 37.96 coming 38.20 for 38.52-38.80 you.
39.16 Then 39.46 the 39.82 castle 40.18 door 40.62 creaks 41.08-41.46 open
B 41.84 What's 42.12 the 42.24-42.68 wifi?
43.10 The 43.30 vampire 43.58 does 44.04 not 44.28 have 44.66-45.36 wifi 45.78 Your 46.00 brother 46.34 is 46.66-47.32 disgusted
V 47.74 Look 47.92 into 48.18 my 48.44-49.00 eyes!
B 49.32 I'm 49.62 on 49.72 my 49.84-50.22 phone.
50.66 He 50.82 has 50.98 not 51.18 looked 51.38 up 51.64 in 51.84 four 52.20-52.66 years 53.42 So 53.70 the 54.06 vampire 54.38 goes 55.02 for 55.28 the 55.42-56.14 bite 56.28 Big 56.54-57.42 mistake. 57.60 Your 57.72 brother 58.10 is 58.40 90% 59.12 garlic 59.64-60.28 bread
V 60.34 Oh 60.58-61.04 no.
61.60 He 61.76 turns 62.12 into 62.36 a 62.56-63.08 bat 63.48 Then 63.80 a 64.04 very 64.48 sick 64.90-65.38 bat 65.88 Then 66.20-66.90 dust 67.60 Your 67.80 brother 68.12 got 68.44 it 68.62 all 68.82 on 69.04-69.42 video
70.10 Survival 70.62-71.2 odds: 71.36-72.26 99%
72.94 You 73.12 say 73.42 thank 73.76-74.06 you 74.66 He 74.80 holds 75.08 out 75.30 his 75.48-75.88 hand
B 76.20 Twenty 76.40-76.74 bucks.
77.02 Send 77.24 this 77.42 to 77.56 your 77.74-78.34 brother 78.79 You 78.98 owe 79.16-79.50 him"""
LINES=[]
for l in LN.split('\n'):
    who='N'
    if l[1]==' ' and l[0] in 'VB': who,l=l[0],l[2:]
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
    if any(abs(b-x)<.1 for x in(42.68,61.04)): lim=.42
    if g>lim: KEEP.append((cur,b+lim*.6)); cur=a2-lim*.4
KEEP.append((cur,79.6)); SP=1.08; TAIL=.5
DUR=sum(b-a for a,b in KEEP)/SP+TAIL; NF=int(DUR*FPS)
def src(o):
    o*=SP
    for a,b in KEEP:
        if o<b-a: return a+o
        o-=b-a
    return 79.55+o
def out(s):
    o=0
    for a,b in KEEP:
        if s<a: return o/SP
        if s<=b: return (o+s-a)/SP
        o+=b-a
    return o/SP
RED=['WEREWOLF','A CLOWN','KRAKEN','THE VAMPIRE','BANSHEE','MINOTAUR','MUMMY','YETI']; BLUE=['ZEUS','A GOOSE','BIGFOOT','YOUR LITTLE BROTHER','A KNIGHT','YOUR DENTIST','ONE DUCK','A WIZARD']
def ptr(c): c.new_path(); c.move_to(540,500); c.line_to(495,415); c.line_to(585,415); c.close_path(); fs(c,(1,1,1),9)
def scene_wheel(c,t):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.20,.03,.07); g.add_color_stop_rgb(.5,.04,.02,.07); g.add_color_stop_rgb(1,.03,.07,.24); c.set_source(g); c.paint()
    k=ease(seg(t,3.2,3.55)); c.save(); c.translate(0,-H*k)
    w=t>=2.05; wheel(c,540,900,430,RED,wang(t,-1.4,2.05,3,8),[hx('c32232'),hx('7e1226')],3,w); ptr(c); put(c,'WHAT HUNTS YOU',540,300,110,(255,90,90),10)
    if w: u=max(.05,back(seg(t,2.05,2.35))); glow(c,540,1000,700,(1,.2,.25),.5*u); vampire(c,540,1560,1.25*u,t,0,.6*u,arms='cape'); put(c,'THE VAMPIRE',540,1640,190,(255,120,130),14,sc=u)
    c.translate(0,H)
    w=t>=5.7; wheel(c,540,900,430,BLUE,wang(t,3.0,5.7,3,8),[hx('2360c9'),hx('153a86')],3,w); ptr(c); put(c,'WHAT SAVES YOU',540,300,110,(110,180,255),10)
    if w: u=max(.05,back(seg(t,5.7,6.0))); glow(c,540,1000,700,(.3,.6,1),.5*u); brother(c,540,1530,1.75*u,t); put(c,'YOUR LITTLE BROTHER',540,1640,180,(170,215,255),14,sc=u)
    c.restore()
def scene_vs(c,t):
    foc=0 if t<10.3 else (1 if t<12.95 else .5)
    d={0:180,1:-180,.5:0}[foc]; p0={0:0,1:180,.5:-180}[foc]; t0={0:7.1,1:10.3,.5:12.95}[foc]; u=ease(seg(t,t0,t0+.3)); dx=p0+(d-p0)*u
    for side,(ca,cb) in enumerate(((hx('5a0f22'),hx('a01f38')),(hx('0d2250'),hx('2458b0')))):
        c.save(); c.new_path()
        P=[(0,0),(700+dx,0),(380+dx,H),(0,H)] if side==0 else [(700+dx,0),(W,0),(W,H),(380+dx,H)]
        for q in P: c.line_to(*q)
        c.close_path(); c.clip(); c.set_source_rgb(*ca); c.paint(); cx0,cy0=(270,860) if side==0 else (810,860)
        for i in range(12): a=i*pi/6+t*.25; c.move_to(cx0,cy0); c.line_to(cx0+cos(a)*2200,cy0+sin(a)*2200); c.line_to(cx0+cos(a+pi/12)*2200,cy0+sin(a+pi/12)*2200); c.close_path(); c.set_source_rgb(*cb); c.fill()
        if side==0: vampire(c,290+dx*.6,1440,1.2+.1*(foc==0)*u,t,.5+.5*sin(t*6) if 8.2<t<10 else 0,.5,arms='hip')
        else:
            brother(c,800+dx*.55,1420,1.45+.2*(foc==1)*u,t,.5+.5*sin(t*14) if 11.2<t<12.7 else 0,'hip' if foc==1 else 'phone','open' if foc==1 else 'phone')
            if foc==1:
                for i in range(18):
                    z=(t-11.0)*1100-i*95
                    if z>0: bread(c,330+(i*263)%760,-80+z,.95+.25*(i%3),t*3+i)
        c.restore()
    c.move_to(700+dx,0); c.line_to(380+dx,H); c.set_source_rgb(1,1,1); c.set_line_width(14); c.stroke()
    if foc==.5: put(c,'DO YOU',540,860,190,(255,255,255),16,sc=back(seg(t,13.15,13.4))); put(c,'SURVIVE?',540,1060,230,(255,214,70),18,sc=back(seg(t,13.55,13.85)))
    else: put(c,'VERY HUNGRY' if foc==0 else 'VERY FULL',540,330,150,(255,130,140) if foc==0 else (170,215,255),13,sc=back(u))
def wifi(c,x,y,s,col,cross=0):
    c.save(); c.translate(x,y); c.scale(s,s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw,cc in((46,INK),(28,col)):
        for r in(70,130,190): c.new_path(); c.arc(0,0,r,1.25*pi,1.75*pi); c.set_source_rgb(*cc); c.set_line_width(lw); c.stroke()
        ell(c,0,-8,lw*.62,lw*.62); c.set_source_rgb(*cc); c.fill()
    if cross:
        for lw,cc in((48,INK),(28,(1,.25,.3))): c.move_to(-130*cross,20-110*(1-cross)); c.line_to(130*cross,-210*cross); c.set_source_rgb(*cc); c.set_line_width(lw); c.stroke()
    c.restore()
def sky(c,t):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.35,.55,.95); g.add_color_stop_rgb(1,.95,.86,.7); c.set_source(g); c.paint(); c.save(); c.translate(540,800)
    for i in range(14): a=i*pi/7+t*.2; c.move_to(0,0); c.line_to(cos(a)*1800,sin(a)*1800); c.line_to(cos(a+pi/14)*1800,sin(a+pi/14)*1800); c.close_path(); c.set_source_rgba(1,1,1,.13); c.fill()
    c.restore()
def statcard(c,t):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.05,.14,.34); g.add_color_stop_rgb(1,.10,.32,.62); c.set_source(g); c.paint()
    for i in range(0,20): c.move_to(0,i*100+(t*40)%100); c.line_to(W,i*100+(t*40)%100); c.move_to(i*100,0); c.line_to(i*100,H)
    c.set_source_rgba(1,1,1,.07); c.set_line_width(4); c.stroke()
    put(c,'YOUR BROTHER',540,230,150,(255,255,255),13); brother(c,330,1400,1.75,t,.5+.5*sin(t*16) if t>59.1 else 0,'phone','phone')
    k=ease(seg(t,57.5,59.4)); x0,y0,w,h=700,560,250,800
    c.rectangle(x0,y0,w,h); fs(c,(.07,.1,.2),12,(1,1,1)); c.save(); c.rectangle(x0+8,y0+8,w-16,h-16); c.clip(); yy=y0+h-h*.9*k; c.rectangle(x0,yy,w,h); c.set_source_rgb(*hx('ffe9b8')); c.fill()
    for r in range(8):
        for q in range(2):
            gy=y0+h-58-r*98
            if gy>yy-10: bread(c,x0+68+q*112,gy,.86,.2*sin(r*3+q))
    c.restore(); c.rectangle(x0,y0,w,h); c.set_source_rgb(1,1,1); c.set_line_width(10); c.stroke()
    put(c,f'{90*k:.0f}%',825,480,130,(255,214,70),12); put(c,'GARLIC BREAD' if t>59.0 else '???',800,1430,84,(255,255,255),11,maxw=400)
def draw(c,t):
    c.save()
    if t<7.1: scene_wheel(c,t)
    elif t<15.05: scene_vs(c,t)
    elif t<18.9:                                      # the coffin
        z=1+.10*seg(t,15.05,16.9) if t<16.95 else 1
        if t<16.95: cam(c,1.5*z,540,1000)
        castle(c,t,0,.7); L=ease(seg(t,15.25,15.9))
        def ins(): you(c,0,-90,1.62,t,'closed' if t<15.85 else 'wide',(sin(t*4) if t<16.95 else (-1 if t<17.7 else 1),0),'wavy')
        coffin(c,540,1600,1.35 if t<16.95 else 1.2,L,ins)
        if t>=16.95: u=max(.05,back(seg(t,17.4,17.65))); c.save(); c.translate(540,360); c.rotate(-.05); c.scale(u,u); c.rectangle(-400,-90,800,180); fs(c,hx('ffc93c'),12); c.restore(); put(c,'PROPERTY OF: VAMPIRE',540,360,104,(40,20,30),0,sc=u,maxw=740,rot=-.05)
        vignette(c,.6)
    elif t<20.4: castle(c,t,200,.45); cam(c,1+.14*seg(t,18.9,20.4),540,760); glow(c,540,760,800,(.9,.1,.25),.35); vampire(c,540,2180,2.35,t,talk(t,'V'),.6,'angry'); vignette(c,.75)
    elif t<23.1: castle(c,t,200,.75); coffin(c,320,1560,1.05,1,lambda:you(c,0,-70,1.6,t,'wide',(1,-.4),'scream','up')); vampire(c,800,1560,1.2,t,0,.5,arms='hip',look=-1); vignette(c,.5); odds(c,60-30*ease(seg(t,21.0,21.9)),20.45,t)
    elif t<24.7:                                      # run
        cm=200+(t-23.1)*900; castle(c,t,cm,.85)
        for i in range(7): yy=520+i*170; xx=(i*397-t*2600)%1500-200; c.move_to(xx,yy); c.line_to(xx+210,yy); c.set_source_rgba(1,1,1,.28); c.set_line_width(8); c.stroke()
        vampire(c,210+30*sin(t*3),1520-20*abs(sin(t*6)),1.1,t,.7,.8,'angry','reach',look=1,tilt=.06); you(c,700,1740,1.5,t,'wide',(1,0),'scream','fwd',t*17,lean=.12); vignette(c,.45); odds(c,30,0,t)
    elif t<31.9:                                      # the mirror
        rv=ease(seg(t,29.4,29.8)); castle(c,t,2200,.8,carpet=False); cam(c,1.28-.28*rv,540,980); mx=540-150*rv
        mirror(c,mx,860,560,860,lambda:(c.save(),c.translate(mx,0),c.scale(-1,1),you(c,0,1390,1.55,t,'open' if t<29.5 else 'wide',(0 if t<29.9 else -1,0),'smile' if 26.3<t<29.2 else 'o','wave' if 26.3<t<28.3 else 'down'),c.restore()))
        if t>29.35: vampire(c,880+500*(1-rv),1620,1.25,t,0 if t<30.3 else .5+.5*sin(t*7),.6,'smug','cape' if t>30.3 else 'down',look=-1)
        bx=mx-20; c.save(); c.translate(bx,1830); c.scale(1.9,1.9); curve(c,[(-82,40),(-76,-150),(0,-182),(76,-150),(82,40)]); fs(c,YOU['coat']); ell(c,0,-250,92,86); fs(c,YOU['hat']); curve(c,[(-90,-232),(0,-206),(90,-232),(86,-196),(0,-172),(-86,-196)]); fs(c,YOU['hat2'],8); c.restore()
        if 27.0<t<28.3: put(c,'ALONE!',540,415,160,(120,235,140),15,sc=back(seg(t,27.25,27.5)),rot=-.06)
        vignette(c,.5)
    elif t<34.05: castle(c,t,2400,.3); cam(c,1+.35*seg(t,31.9,34.05),540,700); k=ease(seg(t,32.3,33.4)); glow(c,540,760,900,(1,.05,.15),.45*k); vampire(c,540,2350,2.7,t,0,.3+.9*k,'angry','reach'); vignette(c,.8)
    elif t<37.2:                                      # legs stop
        castle(c,t,2400,.65,tint=(1,.3,.25)); cam(c,1+.12*seg(t,34.05,37.2),540,1400); glow(c,540,1300,700,(1,.1,.2),.35)
        for q in(-1,1): spiral(c,540+q*330,900,200,t,.5)
        st=t>35.6; you(c,540+(0 if st else 5*sin(t*55)),1720,2.3,t,'wide',(0,-1 if st else 1),'scream' if st else 'wavy','up' if st else 'down')
        if t>34.6:
            for q in(-1,1): put(c,'STUCK',540+q*330,1300,84,(255,214,70),10,sc=back(seg(t,34.7,35.0)),rot=q*.15)
        vignette(c,.6,(.3,0,0)); odds(c,30-27*ease(seg(t,35.0,36.4)),0,t)
    elif t<38.95: castle(c,t,2400,.35); cam(c,1+.15*seg(t,37.2,38.95),540,800); glow(c,540,800,900,(1,.05,.15),.3); vampire(c,540,2050,2.15,t,talk(t,'V'),.7,'smug','cape'); vignette(c,.75)
    elif t<41.68:                                     # the door
        k=ease(seg(t,39.5,41.3)); castle(c,t,2700,.45); cam(c,1+.18*seg(t,39.6,41.6),540,1150); arch=door(c,540,1440,620,1010,k)
        c.save(); arch(620); c.clip(); glow(c,540,1100,700,(1,1,.9),.9); c.push_group(); brother(c,540,1425,1.35,0); p=c.pop_group(); c.set_source_rgb(.07,.05,.14); c.mask(p); glow(c,540,1090,170,(.5,.9,1),.75); c.restore()
        leaves(c,540,1440,620,1010,k,arch)
        c.new_path(); c.move_to(540-310*k,1446); c.line_to(540+310*k,1446); c.line_to(540+520*k,1920); c.line_to(540-520*k,1920); c.close_path(); c.set_source_rgba(1,.96,.8,.30*k); c.fill(); vignette(c,.6)
    elif t<42.95:                                     # what's the wifi?
        sky(c,t); cam(c,1+.07*seg(t,41.68,41.95),540,800); brother(c,540,2080,2.9,t,talk(t,'B'),'phone','phone'); put(c,"\"WHAT'S",540,1400,200,(255,255,255),18,sc=back(seg(t,41.8,42.0))); put(c,'THE WIFI?"',540,1610,230,(120,220,255),20,sc=back(seg(t,42.1,42.3)))
    elif t<45.6:                                      # no wifi
        castle(c,t,2700,.7); cam(c,1.04,540,800); vampire(c,540,2050,1.95,t,0,.1,'confused',look=sin(t*5),tilt=.05*sin(t*4)); vignette(c,.55); wifi(c,540,500,1.25*max(.05,back(seg(t,43.0,43.25))),(.85,.88,1) if t<43.95 else (.5,.5,.58),ease(seg(t,43.95,44.2)))
    elif t<47.6:                                      # disgusted
        castle(c,t,2900,.75); cam(c,1+.14*seg(t,45.6,47.5),540,850); brother(c,540,2060,2.75,t,0,'hip','bored',brow=1,tilt=.06*sin(t*3)); vignette(c,.5)
        if t>46.5: put(c,'1 STAR',540,330,190,(255,214,70),15,sc=back(seg(t,46.6,46.85)),rot=-.05)
    elif t<49.22:                                     # hypnosis
        castle(c,t,2700,.45,tint=(1,.3,.25)); c.translate(4*sin(t*70),3*cos(t*61)); glow(c,300,830,600,(1,.1,.2),.6); vampire(c,290,1600,1.3,t,talk(t,'V'),1.2,'angry','reach',look=1)
        for i in range(5): u=((t*1.5+i/5)%1); spiral(c,340+u*420,790+u*280,70+120*u,t,.95*(1-u*.4))
        brother(c,830,1740,1.4,t); vignette(c,.6)
    elif t<50.5: castle(c,t,2900,.7); cam(c,1+.08*seg(t,49.2,50.5),540,900); brother(c,540,2000,2.7,t,talk(t,'B')); vignette(c,.45)
    elif t<53.1:                                      # four years
        castle(c,t,2900,.55); u=ease(seg(t,50.7,52.3)); brother(c,540,1560,1.9,t); 
        put(c,'DAYS SINCE HE LOOKED UP',540,260,92,(255,255,255),11); put(c,f'{int(1461*u):,}',540,430,230,(255,214,70),16)
        vignette(c,.45)
    elif t<56.2:                                      # goes for the bite
        u=ease(seg(t,54.3,55.8)); castle(c,t,2900+300*u,.5,tint=(1,.3,.25)); cam(c,1+.15*u,600,900); vampire(c,230+270*u,1620-120*sin(u*pi),1.35,t,.4+.6*u,.9,'angry','cape' if t<54.4 else 'fwd',look=1,tilt=.20*u); brother(c,850,1740,1.45,t); vignette(c,.6,(.25,0,0))
    elif t<57.45: c.set_source_rgb(.06,.02,.05); c.paint(); glow(c,540,900,1000,(1,.1,.2),.6); shake(c,t,56.28,36); put(c,'BIG',540,760,360,(255,255,255),24,sc=back(seg(t,56.2,56.4))); put(c,'MISTAKE',540,1080,330,(255,80,80),22,sc=back(seg(t,56.5,56.7)))
    elif t<60.3: statcard(c,t)
    elif t<61.5: castle(c,t,3200,.6,tint=(.5,1,.3)); cam(c,1+.12*seg(t,60.3,61.5),540,800); k=ease(seg(t,60.34,60.8)); glow(c,540,800,800,(.5,.9,.2),.4*k); vampire(c,540,2150,2.3,t,.9 if t>60.55 else .4,0,'shock','face',sick=k); vignette(c,.55)
    elif t<67.35:                                     # bat, sick bat, dust (he films)
        castle(c,t,3200,.8)
        if t<62.05: vampire(c,500,1600,1.25,t,.4,0,'shock','face',sick=1)
        elif t<63.4: bat(c,500+60*sin(t*5),900+50*sin(t*9),1.7,t); put(c,'BAT',540,330,210,(255,255,255),16,sc=back(seg(t,62.5,62.7)))
        elif t<66.1: q=seg(t,63.4,65.9); bat(c,480+170*sin(t*6),850+430*q*q+40*sin(t*13),1.7,t,1,8); put(c,'SICK BAT',540,330,210,(170,230,90),16,sc=back(seg(t,64.4,64.6)))
        else: dust(c,500,1480,1.6,ease(seg(t,66.15,66.5))); put(c,'DUST',540,330,230,(215,210,235),16,sc=back(seg(t,66.15,66.35)))
        puff(c,500,1000,t,62.0); puff(c,500,1300,t,66.0,hx('a9a3b8'),1.2,.9); brother(c,905,1780,1.15,t,0,'film' if t>62.9 else 'phone','open' if t>62.9 else 'phone',look=1 if t>62.9 else 0,flip=-1 if t>62.9 else 1); vignette(c,.45)
    elif t<69.9:                                      # the recording
        castle(c,t,3400,.5); brother(c,540,2440,2.6,t,0,'hip','open'); k=back(seg(t,67.4,67.75)); c.save(); c.translate(540,760+900*(1-k)); c.rotate(-.04+.015*sin(t*4)); c.rectangle(-330,-540,660,1000); fs(c,hx('1a1a22'),14); c.rectangle(-290,-490,580,900); c.save(); c.clip(); c.save(); c.scale(.56,.56); c.translate(-540,-880); castle(c,t,3200,.9); bat(c,540+150*sin(t*6),860+50*sin(t*13),1.9,t,1,8); c.restore()
        ell(c,-225,-430,20,20); c.set_source_rgb(1,.15,.2) if int(t*3)%2==0 else c.set_source_rgba(1,.15,.2,.25); c.fill(); put(c,'REC',-145,-430,70,(255,255,255),7); n=int(3+980000*ease(seg(t,68.1,69.7))); put(c,f'{n:,} VIEWS',0,330,84,(255,255,255),9,maxw=540); c.restore(); c.restore(); c.restore(); c.save(); vignette(c,.35)
    elif t<72.7: castle(c,t,3200,1.); you(c,290,1740,1.5,t,'open',(1,-.2),'smile','up' if t>71.3 else 'down'); brother(c,770,1740,1.6,t); vignette(c,.4); odds(c,3+96*ease(seg(t,70.3,71.5)),69.95,t)
    elif t<74.4: castle(c,t,3500,.9); you(c,300,1740,1.75,t,'open',(1,-.2),'smile','wave'); brother(c,790,1740,1.6,t,0,'phone','phone'); put(c,'THANK YOU!',330,790,130,(255,255,255),12,sc=back(seg(t,73.4,73.7)),rot=-.07); vignette(c,.4)
    elif t<76.1: castle(c,t,3500,.85); cam(c,1+.22*ease(seg(t,74.7,76)),640,1150); brother(c,430,1720,2.15,t,0,'hand' if t>74.8 else 'phone','bored' if t>74.8 else 'phone',brow=.5); vignette(c,.45)
    elif t<76.98: sky(c,t); cam(c,1+.07*seg(t,76.1,76.3),540,800); brother(c,540,2080,2.9,t,talk(t,'B'),'hand','bored',brow=.6); put(c,'"$20."',540,1480,300,(120,235,140),20,sc=back(seg(t,76.12,76.35)))
    else:
        castle(c,t,3500,.95); brother(c,760,1700,1.75,t,0,'hand' if t<78.7 else 'phone','bored',brow=.5,flip=-1); you(c,290,1740,1.6,t,'wide',(1,-.3),'wavy' if t<78.7 else 'smile'); u=max(.05,back(seg(t,77.0,77.3))); p=1+.04*sin(t*9); c.save(); c.translate(540,370); c.scale(u*p,u*p); c.rectangle(-440,-180,880,360); fs(c,hx('ff3355'),14,(1,1,1)); put(c,'SEND THIS TO',0,-80,120); put(c,'YOUR BROTHER',0,75,150,(255,224,90),maxw=800); c.restore(); vignette(c,.35)
    c.restore()
    for a,b,who,g in CAP:
        ws=[k[2] for k in g]
        if a<=t<b and not any(k in('THE','VAMPIRE','YOUR','LITTLE','BROTHER','mistake.','Big') for k in ws) and not (41.68<t<42.95) and not (56.2<t<57.45) and not (76.1<t<76.98):
            tw=[T(w[2].upper(),104,(255,255,255),12)[1] for w in g]; tot=sum(tw)+22*(len(g)-1); sc=min(1,980/tot); x=540-tot*sc/2
            for w,q in zip(g,tw):
                on=w[0]<=t<w[1]+.03; col=((255,214,70) if who=='N' else ((255,130,140) if who=='V' else (130,220,255))) if on else (255,255,255)
                put(c,w[2].upper(),x+q*sc/2,1590 if t>=7.1 else 1790,104,col,12,sc=sc*(1.08 if on else 1)); x+=(q+22)*sc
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
    for t0,t1,st in((0,2.05,-1.4),(3.4,5.7,3.0)):
        last=None
        for i in range(int(out(t0)*200),int(out(t1)*200)):
            a=int(wang(src(i/200),st,t1,3,8)/(pi/8))
            if last is not None and a!=last: add(i/200,tick,.28)
            last=a
    for x in(2.05,5.7): add(out(x),boom,.6); [add(out(x)+i*.05,bell(523*2**(k/12),.7),.10) for i,k in enumerate((0,3,7) if x<3 else (0,4,7))]
    bt=60/108; k=0; root=[49,49,46.25,51.9]
    while k*bt<NF/FPS:
        s=src(k*bt); quiet=(28.4<s<29.4) or (38.95<s<42.95) or (49.2<s<50.5)
        if not quiet:
            add(k*bt,bass(root[(k//8)%4],bt*.9),.13)
            if k%2==0: add(k*bt,kick,.22)
            if s<61.5: add(k*bt+bt/2,bell(root[(k//8)%4]*8*(1 if k%4 else 1.189),.3),.022)
            else: add(k*bt+bt/2,bell(root[(k//8)%4]*8*(1.26 if k%4 else 1.5),.35),.03)
        k+=1
    def noise(d,k): z=q(d); return np.random.default_rng(2).normal(0,.35,len(z))*np.exp(-z*k)
    def creak(d,f): z=q(d); ph=np.cumsum(f+f*.35*np.sin(z*5)+8*np.sin(z*60))/sr; return (np.sign(np.sin(6.2832*ph))*.3+np.sin(6.2832*ph*3)*.2)*np.minimum(1,z*8)*np.minimum(1,(d-z)*8)*(.5+.5*np.sin(6.2832*19*z))
    for i in range(14): add(out(11.0)+i*.09,drop(520+40*(i%4),180,.07,40),.16)
    add(out(15.25),creak(.55,120),.22); add(out(15.9),boom,.5); add(out(18.9),boom,.6)
    for i in range(13): add(out(23.15)+i*.165,drop(240,90,.07,35),.3)
    [add(out(27.25)+i*.07,bell(784*2**(k/12),.5),.09) for i,k in enumerate((0,4,7))]; add(out(29.4),boom,.75); [add(out(29.45),bell(f,1.2),.06) for f in(233,247,349)]
    z=q(1.4); add(out(32.2),np.sin(6.2832*(140*z+90*z*z))*np.minimum(1,z*3)*np.minimum(1,(1.4-z)*6),.12)
    add(out(34.7),drop(300,70,.35,9),.6); add(out(36.4),boom,.5)
    add(out(39.5),creak(1.5,95),.30); add(out(41.3),boom,.35); add(out(41.8),boom,.7)
    for x in(43.95,46.6): add(out(x),drop(260,80,.15,20),.6)
    z=q(1.5); add(out(47.7),(np.sin(6.2832*(220*z+14*np.sin(z*30)))+.5*np.sin(6.2832*331*z))*np.minimum(1,z*6)*np.minimum(1,(1.5-z)*6),.10)
    for i in range(11): add(out(57.5)+i*.25,bell(392*2**(i/12),.25),.07)
    add(out(62.0),noise(.4,9),.3); add(out(62.05),drop(200,700,.3,6),.25)
    for i in range(6): add(out(62.25)+i*.17,noise(.07,45),.28)
    add(out(63.5),drop(700,120,2.0,1.4),.16); add(out(66.0),noise(.7,5),.35); add(out(66.05),boom,.6)
    [add(out(71.3)+i*.07,bell(523*2**(k/12),.7),.10) for i,k in enumerate((0,4,7,12))]
    for i in range(12): add(out(68.1)+i*.085,bell(1046 if i%2 else 1318,.12),.08)
    add(out(76.15),boom,.6); [add(out(77.05)+i*.07,bell(659*2**(k/12),.6),.09) for i,k in enumerate((0,5,9))]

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
        assert all([p.wait()==0 for p in ps]); audio('/tmp/w.wav'); open('/tmp/wl.txt','w').write("file '/tmp/wp0.mp4'\nfile '/tmp/wp1.mp4'\n"); o=HERE+'/../videos/wheel_vampire_brother.mp4'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','/tmp/wl.txt','-i','/tmp/w.wav','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5','-ar','44100','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o],check=True); print(o)
