"""An evil robot hunts you, your sister saves you. python3 ep_robot_sister.py [still t..|part a b out]  (t = seconds in the voice track). Robot lines in vo.mp3 already have the metal effect."""
import sys,os,re,json,subprocess,wave
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from toon import *
from ep_vampire_grandma import wheel,wang,odds,shake,cam,puff
WK=HERE+'/work/robot_sister'; FPS=30
LN="""0.02 One 0.28 wheel 0.66 picks 1.04 what 1.28 hunts 1.62-1.95 you 2.06 AN 2.62 EVIL 3.06-3.56 ROBOT
4.28 The 4.50 other 4.74 picks 5.16 what 5.40 saves 5.78-6.15 you 6.34 YOUR 6.78-7.24 SISTER
8.02 One 8.30 knows 8.62 everything 9.16 about 9.60-9.86 you 9.92 The 10.60 other 10.90 borrowed 11.48 your 11.72 charger 12.16 in 12.42-12.82 March 13.22 You 13.38 never 13.64 saw 14.00 it 14.14-14.42 again
15.14 Do 15.32 you 15.54 survive 16.10 the 16.36-16.58 night?
17.30 You 17.46 wake 17.70 up 17.88 at 18.04-18.34 home 18.96 Every 19.26 door 19.60 locks 20.04-20.40 itself 21.10 Even 21.30 the 21.50 toaster 21.96 is 22.24-22.62 staring
R 23.06 Good 23.26 evening, 23.82-24.06 human.
24.56 Survival 25.08-25.7 odds: 25.96-26.56 30%
27.34 So 27.60 you 27.88 hide 28.24 in 28.42 the 28.50-29.20 closet 29.62 You 29.70 ask 29.90 your 30.10 phone 30.42 for 30.66-31.16 help 31.54 Bad 31.84-32.36 news: 32.74 It 32.88 IS 33.18 the 33.38-33.90 phone
R 34.10 You 34.32 searched: 34.84 how 35.42 to 35.66 hide 36.02 from 36.28 a 36.40-36.74 robot
37.24 It 37.38 rips 37.68 off 37.92 the 38.10-38.55 door 38.94 A 39.04 laser 39.38 locks 39.78 onto 40.02 your 40.22-40.70 face 41.24 Three 41.48-41.86 percent
R 42.40 Nobody 42.74 is 43.08 coming 43.32 for 43.64-43.96 you.
44.30 Then 44.56 the 44.80 bathroom 45.24 door 45.62-46.26 opens 46.68 She 46.84 has 47.02 been 47.16 in 47.34 there 47.48 for 47.68 three 48.06-48.54 hours
S 49.06 Why 49.36 is 49.54 it 49.64 so 49.88-50.34 loud?
R 50.76 I 51.04 know 51.28 everything 51.86 about 52.34-52.74 you.
S 53.02-53.36 Cool. 53.94 So 54.20 where's 54.64 your 54.76-55.42 charger?
55.58 The 55.78 robot 56.12 checks 56.52 its 56.74-57.25 battery 57.60 Two 57.90-58.50 percent 59.06 It 59.18 looks 59.40 at 59.56 the 59.66-60.15 wall 60.56 No 60.76-61.35 charger 61.84 Your 62.02 sister 62.44 borrows 62.98-63.62 everything
S 64.06 It's 64.32 mine 64.64-65.02 now.
R 65.38 Oh, 65.60-65.98 no.
66.56 It 66.72 goes 67.04 into 67.32 low 67.60 power 67.96-68.34 mode 68.90 Then 69.16 VERY 69.72 low 70.04 power 70.38-70.74 mode 71.32 Then 71.58 it 71.92 is 72.04 a 72.16 coat 72.40-72.78 rack 73.16 She 73.34 hangs 73.56 her 73.76 wet 73.96 towel 74.28 on 74.56-74.74 it
75.28 Survival 75.76-76.3 odds: 76.50-77.3 99%
77.90 You 78.26 say 78.56 thank 78.86-79.32 you 79.64 Then 79.90 you 80.08 look 80.30 at 80.46 her 80.58-80.84 hoodie 81.46 It 81.64 is 81.82 YOUR 82.18-82.52 hoodie
S 82.92 No 83.12 it's 83.38-83.66 not.
84.14 Send 84.30 this 84.50 to 84.66 your 84.82-85.35 sister 85.62 She 85.80 owes 86.04 you 86.22 a 86.40-86.95 hoodie"""
LINES=[]
for l in LN.split('\n'):
    who='N'
    if l[1]==' ' and l[0] in 'RS': who,l=l[0],l[2:]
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
    g=a2-b; lim=.24
    if any(abs(b-x)<.1 for x in(48.54,53.36,65.98,82.52)): lim=.36
    if g>lim: KEEP.append((cur,b+lim*.6)); cur=a2-lim*.4
KEEP.append((cur,87.1)); SP=1.12; TAIL=.5
DUR=sum(b-a for a,b in KEEP)/SP+TAIL; NF=int(DUR*FPS)
def src(o):
    o*=SP
    for a,b in KEEP:
        if o<b-a: return a+o
        o-=b-a
    return 87.05+o
def out(s):
    o=0
    for a,b in KEEP:
        if s<a: return o/SP
        if s<=b: return (o+s-a)/SP
        o+=b-a
    return o/SP
RED=['WEREWOLF','A CLOWN','KRAKEN','EVIL ROBOT','ZOMBIE','A SHARK','MUMMY','AN ALIEN']; BLUE=['ZEUS','A GOOSE','BIGFOOT','YOUR SISTER','A KNIGHT','YOUR DENTIST','ONE DUCK','A WIZARD']
LED=ROB['led']
def ptr(c): c.new_path(); c.move_to(540,500); c.line_to(495,415); c.line_to(585,415); c.close_path(); fs(c,(1,1,1),9)
def scene_wheel(c,t):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.20,.03,.07); g.add_color_stop_rgb(.5,.04,.02,.07); g.add_color_stop_rgb(1,.03,.07,.24); c.set_source(g); c.paint()
    k=ease(seg(t,3.85,4.2)); c.save(); c.translate(0,-H*k)
    w=t>=2.25; wheel(c,540,900,430,RED,wang(t,-1.4,2.25,3,8),[hx('c32232'),hx('7e1226')],3,w); ptr(c); put(c,'WHAT HUNTS YOU',540,300,110,(255,90,90),10)
    if w: u=max(.05,back(seg(t,2.25,2.55))); glow(c,540,1000,700,LED,.4*u); robot(c,540,1555,1.22*u,t,0,'evil','reach'); put(c,'EVIL ROBOT',540,1650,200,(130,255,175),14,sc=u)
    c.translate(0,H)
    w=t>=6.3; wheel(c,540,900,430,BLUE,wang(t,3.6,6.3,3,8),[hx('2360c9'),hx('153a86')],3,w); ptr(c); put(c,'WHAT SAVES YOU',540,300,110,(110,180,255),10)
    if w: u=max(.05,back(seg(t,6.3,6.6))); glow(c,540,1000,700,(.3,.6,1),.5*u); sister(c,540,1540,1.75*u,t); put(c,'YOUR SISTER',540,1650,190,(255,200,235),14,sc=u)
    c.restore()
def scene_vs(c,t):
    foc=0 if t<9.95 else (1 if t<14.85 else .5)
    d={0:180,1:-180,.5:0}[foc]; p0={0:0,1:180,.5:-180}[foc]; t0={0:7.6,1:9.95,.5:14.85}[foc]; u=ease(seg(t,t0,t0+.3)); dx=p0+(d-p0)*u
    for side,(ca,cb) in enumerate(((hx('5a0f22'),hx('a01f38')),(hx('0d2250'),hx('2458b0')))):
        c.save(); c.new_path()
        P=[(0,0),(700+dx,0),(380+dx,H),(0,H)] if side==0 else [(700+dx,0),(W,0),(W,H),(380+dx,H)]
        for q in P: c.line_to(*q)
        c.close_path(); c.clip(); c.set_source_rgb(*ca); c.paint(); cx0,cy0=(270,860) if side==0 else (810,860)
        for i in range(12): a=i*pi/6+t*.25; c.move_to(cx0,cy0); c.line_to(cx0+cos(a)*2200,cy0+sin(a)*2200); c.line_to(cx0+cos(a+pi/12)*2200,cy0+sin(a+pi/12)*2200); c.close_path(); c.set_source_rgb(*cb); c.fill()
        if side==0:
            robot(c,290+dx*.6,1440,1.12+.1*(foc==0)*u,t,0,'scan' if foc==0 else 'evil','hip')
            if foc==0:
                for i,w in enumerate(('YOUR PASSWORDS','YOUR SEARCHES','YOUR 2AM TEXTS')):
                    k=back(seg(t,8.55+i*.38,8.8+i*.38)); 
                    if k>.02: put(c,w,380-i*14,1120+i*125,96,(130,255,175),12,sc=k,maxw=540)
        else:
            if foc==1:
                for i in range(18):
                    z=(t-11.5)*1000-i*95
                    if z>0: charger(c,330+(i*263)%760,-250+z,.85+.2*(i%3),t*3+i)
            sister(c,800+dx*.55,1420,1.45+.2*(foc==1)*u,t,0,'charger' if foc==1 and t>11.6 else 'hip',smirk=foc==1,eyes='open' if foc==1 and t>11.6 else 'bored')
        c.restore()
    c.move_to(700+dx,0); c.line_to(380+dx,H); c.set_source_rgb(1,1,1); c.set_line_width(14); c.stroke()
    if foc==.5: put(c,'DO YOU',540,860,190,(255,255,255),16,sc=back(seg(t,15.0,15.25))); put(c,'SURVIVE?',540,1060,230,(255,214,70),18,sc=back(seg(t,15.45,15.75)))
    else: put(c,'KNOWS EVERYTHING' if foc==0 else ('BORROWS EVERYTHING' if t<11.45 else 'HAS YOUR CHARGER'),540,300,140,(130,255,175) if foc==0 else (255,200,235),13,sc=back(u))
def sky(c,t):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.35,.55,.95); g.add_color_stop_rgb(1,.95,.86,.7); c.set_source(g); c.paint(); c.save(); c.translate(540,800)
    for i in range(14): a=i*pi/7+t*.2; c.move_to(0,0); c.line_to(cos(a)*1800,sin(a)*1800); c.line_to(cos(a+pi/14)*1800,sin(a+pi/14)*1800); c.close_path(); c.set_source_rgba(1,1,1,.13); c.fill()
    c.restore()
def poster(c,t):
    house(c,t,500,.7); u=max(.05,back(seg(t,13.05,13.35))); c.save(); c.translate(540,880); c.rotate(-.04+.01*sin(t*3)); c.scale(u,u); c.rectangle(-350,-480,700,960); fs(c,hx('f6ecd2'),13); ell(c,0,-440,20,20); fs(c,hx('ff4d57'),7)
    put(c,'MISSING',0,-335,190,(215,40,50),0); rrect(c,-230,-220,460,440,16); fs(c,hx('bfe3ee'),9); c.save(); c.rectangle(-226,-216,452,432); c.clip(); charger(c,0,-60,1.35,.06*sin(t*3)); c.restore(); put(c,'LAST SEEN: MARCH',0,300,92,(40,30,45),0,maxw=620); put(c,'SUSPECT: YOUR SISTER',0,405,66,(215,40,50),0,maxw=620); c.restore(); vignette(c,.5)
def face_screen(c,t,face,mouth=0,rage=0):
    c.set_source_rgb(*ROB['scr']); c.rectangle(-300,-520,600,1040); c.fill(); led=mix(LED,(1,.25,.25),rage); glow(c,0,0,520,led,.35)
    for i in range(-26,27): c.rectangle(-300,i*20,600,4); c.set_source_rgba(0,0,0,.25); c.fill()
    c.save(); c.translate(0,20); robface(c,540,400,t,face,mouth,led); c.restore()
def borrowed(c,t):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.05,.14,.34); g.add_color_stop_rgb(1,.10,.32,.62); c.set_source(g); c.paint()
    for i in range(0,20): c.move_to(0,i*100+(t*40)%100); c.line_to(W,i*100+(t*40)%100); c.move_to(i*100,0); c.line_to(i*100,H)
    c.set_source_rgba(1,1,1,.07); c.set_line_width(4); c.stroke()
    put(c,'STUFF SHE',540,190,130,(255,255,255),13); put(c,'"BORROWED"',540,340,160,(255,200,235),14); sister(c,255,1440,1.35,t,0,'hip',smirk=True)
    for i,w in enumerate(('YOUR CHARGER','YOUR HEADPHONES','YOUR FRIES','YOUR HOODIE')):
        k=back(seg(t,61.75+i*.36,61.95+i*.36))
        if k>.03:
            c.save(); c.translate(745,560+i*205); c.scale(k,k); rrect(c,-290,-78,580,156,26); fs(c,(1,1,1),10); put(c,w,42,0,76,(35,35,60),0,maxw=430); ell(c,-225,0,42,42); fs(c,hx('39c46a'),8); c.move_to(-243,0); c.line_to(-229,17); c.line_to(-205,-16); c.set_source_rgb(1,1,1); c.set_line_width(13); c.stroke(); c.restore()
def bed(c,t):
    rrect(c,150,760,780,760,70); fs(c,hx('8a5a3a'),13); rrect(c,250,900,580,330,60); fs(c,(.97,.97,1),11)
    you(c,540,1810,1.75,t,'closed' if t<17.65 else 'wide',(sin(t*5),0),'wavy')
    curve(c,[(140,1400),(330,1350),(540,1372),(760,1350),(940,1400),(985,1700),(970,1960),(110,1960),(95,1700)]); fs(c,hx('4c7bd9'),13)
    for i in range(6): ell(c,220+i*130,1560+60*(i%2),26,26); c.set_source_rgb(*hx('7ea4ee')); c.fill()
def target(c,x,y,r,t):
    c.save(); c.translate(x,y); c.rotate(t*1.5); c.set_source_rgb(1,.15,.2)
    for i in range(4): c.new_path(); c.arc(0,0,r,i*pi/2+.2,i*pi/2+1.35); c.set_line_width(13); c.stroke(); a=i*pi/2; c.move_to(cos(a)*r*.75,sin(a)*r*.75); c.line_to(cos(a)*r*1.25,sin(a)*r*1.25); c.set_line_width(9); c.stroke()
    c.restore()
def steam(c,x,y,t,a=.5,r=1):
    for i in range(9): q=(t*.35+i/9)%1; ell(c,x+sin(i*2.4+t)*170*r,y-q*620*r,(70+90*q)*r,(60+80*q)*r); c.set_source_rgba(1,1,1,a*(1-q)*min(1,q*6)); c.fill()
def label(c,s,y,size,col,t,t0,rot=0): put(c,s,540,y,size,col,16,sc=back(seg(t,t0,t0+.22)),rot=rot)
def draw(c,t):
    c.save()
    if t<7.6: scene_wheel(c,t)
    elif 13.05<=t<14.85: poster(c,t)
    elif t<17.15: scene_vs(c,t)
    elif t<18.75: cam(c,1+.10*seg(t,17.1,18.7),540,1100); house(c,t,0,.45); bed(c,t); vignette(c,.6)
    elif t<20.85:                                     # doors lock
        shake(c,t,19.65,22); shake(c,t,20.1,22); cam(c,1+.12*seg(t,18.75,20.8),540,1000); house(c,t,300,.6,alarm=.5*(t>19.65)); roomdoor(c,540,1440,600,1080,0,(.8,.9,1),lock=seg(t,19.55,19.8)); vignette(c,.6)
    elif t<22.9:                                      # toaster
        house(c,t,900,.5,alarm=.3); cam(c,1+.30*ease(seg(t,20.9,22.6)),540,1150); c.rectangle(-40,1420,W+80,70); fs(c,hx('d8cfe2'),11); c.rectangle(-40,1490,W+80,500); fs(c,hx('6f5a8a'),11); toaster(c,540,1424,2.35,t,sin(t*3) if t<21.9 else 0); vignette(c,.7)
    elif t<24.45: house(c,t,1200,.25,alarm=.45); cam(c,1+.14*seg(t,22.9,24.4),540,760); robot(c,540,2200,2.15,t,talk(t,'R'),'evil','hip'); vignette(c,.75)
    elif t<27.25: house(c,t,1200,.6,alarm=.35); robot(c,760,1600,1.25,t,0,'evil','fwd',look=-1); you(c,270,1760,1.6,t,'wide',(1,-.3),'scream','up'); vignette(c,.5); odds(c,60-30*ease(seg(t,25.1,25.95)),24.5,t)
    elif t<28.35:                                     # run
        cm=1200+(t-27.25)*1000; house(c,t,cm,.7,alarm=.3)
        for i in range(7): yy=520+i*170; xx=(i*397-t*2600)%1500-200; c.move_to(xx,yy); c.line_to(xx+210,yy); c.set_source_rgba(1,1,1,.28); c.set_line_width(8); c.stroke()
        robot(c,220+25*sin(t*3),1560-16*abs(sin(t*8)),1.1,t,0,'angry','fwd',tilt=.06); you(c,740,1750,1.5,t,'wide',(-1,0),'scream','fwd',t*17,lean=.12); vignette(c,.45); odds(c,30,0,t)
    elif t<31.45:                                     # closet, asks the phone
        cam(c,1+.14*seg(t,28.35,31.4),540,1150); closet(c,t,.8); ph=t>29.5; you(c,540,1800,2.2,t,'wide',(.9 if ph else sin(t*6),.2 if ph else 0),'wavy' if not ph else 'o','phone' if ph else 'down',phone=ph); vignette(c,.7)
        if ph: put(c,'"HELP ME HIDE"',540,500,120,(255,255,255),13,sc=back(seg(t,30.0,30.25)))
    elif t<37.1:                                      # it IS the phone
        closet(c,t,.5); ev=t>32.75
        if ev: shake(c,t,32.75,26)
        z=1+.10*seg(t,31.5,32.7) if not ev else 1.06+.10*seg(t,34,37)
        def scr():
            if not ev:
                g=cairo.LinearGradient(0,-520,0,520); g.add_color_stop_rgb(0,.35,.62,1); g.add_color_stop_rgb(1,.72,.5,1); c.set_source(g); c.paint(); face='load'
                c.save(); c.translate(0,-40); robface(c,600,400,t,'load',0,(1,1,1)); c.restore(); put(c,'THINKING...',0,250,90,(255,255,255),8)
            else:
                face_screen(c,t,'evil',talk(t,'R'),0)
                if t>34.1:
                    rrect(c,-262,-420,524,110,55); fs(c,(1,1,1),8); ell(c,-212,-370,17,17); c.set_source_rgb(.4,.4,.5); c.set_line_width(8); c.stroke(); c.move_to(-200,-357); c.line_to(-186,-342); c.stroke(); s='HOW TO HIDE FROM A ROBOT'; put(c,s[:int(cl((t-34.1)/1.1)*len(s))] or ' ',28,-366,48,(40,40,60),0,maxw=410)
        c.save(); cam(c,z,540,880); glow(c,540,880,900,LED if ev else (.6,.7,1),.35); bigphone(c,540,880,1.12,t,scr,.03*sin(t*2)); c.restore()
        vignette(c,.55)
    elif t<38.8:                                      # rips off the door
        shake(c,t,37.4,34); house(c,t,2400,1.0,alarm=.25); glow(c,540,900,1000,(1,1,.85),.4); robot(c,540,1700,1.65,t,0,'angry','reach'); k=seg(t,37.35,37.95)
        c.save(); c.translate(540+1500*k*k,900-900*k); c.rotate(1.6*k); c.scale(1+.5*k,1+.5*k); c.rectangle(-330,-640,660,1280); fs(c,hx('8a5bb0'),14)
        for yy in(-570,40): rrect(c,-250,yy,500,520,16); fs(c,hx('9d6ec4'),9)
        ell(c,270,40,26,26); fs(c,hx('ffc93c'),8); c.restore(); vignette(c,.5)
    elif t<42.25:                                     # laser on your face
        c.save(); closet(c,t,.6); cam(c,1+.10*seg(t,38.8,42.2),540,900); you(c,540,2080,3.1,t,'wide',(0,-.2),'wavy' if t<41.2 else 'scream','cover' if t<39.5 else 'down')
        k=seg(t,39.1,39.45); tx,ty=540+190*sin(t*9)*(1-ease(seg(t,39.2,39.9))),985+120*cos(t*7)*(1-ease(seg(t,39.2,39.9)))
        if k>0: c.move_to(1080,250); c.line_to(tx,ty-60); c.set_source_rgba(1,.1,.15,.35); c.set_line_width(40); c.stroke(); c.move_to(1080,250); c.line_to(tx,ty-60); c.set_source_rgb(1,.35,.4); c.set_line_width(12); c.stroke(); target(c,tx,ty-60,210,t)
        vignette(c,.6,(.3,0,0)); c.restore(); odds(c,30-27*ease(seg(t,40.9,41.5)),38.9,t)
    elif t<44.2: house(c,t,2400,.2,alarm=.6); cam(c,1+.16*seg(t,42.2,44.2),540,760); robot(c,540,2260,2.3,t,talk(t,'R'),'evil','hip'); vignette(c,.8)
    elif t<46.6:                                      # the bathroom door
        k=ease(seg(t,45.2,46.2)); house(c,t,2900,.55); cam(c,1+.16*seg(t,44.2,46.5),540,950)
        def ins():
            c.push_group(); sister(c,590,1470,1.42,0,towel=True); p=c.pop_group(); c.set_source_rgb(.10,.07,.2); c.mask(p); steam(c,560,1500,t,.55)
        roomdoor(c,540,1440,620,1100,k,(.55,.85,1),ins,sign='OCCUPIED')
        if k>.1: steam(c,620,1560,t,.5*k,1.3)
        vignette(c,.55)
    elif t<48.9:                                      # three hours
        g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.35,.72,.85); g.add_color_stop_rgb(1,.75,.93,.97); c.set_source(g); c.paint()
        for i in range(12): c.move_to(i*120-60,0); c.line_to(i*120-60,H)
        for i in range(17): c.move_to(0,i*120); c.line_to(W,i*120)
        c.set_source_rgba(1,1,1,.5); c.set_line_width(7); c.stroke(); steam(c,250,1700,t,.6,1.4); steam(c,850,1700,t+.4,.6,1.4); sister(c,540,1600,1.95,t,towel=True); u=ease(seg(t,46.75,48.2)); m=int(180*u)
        put(c,'TIME IN BATHROOM',540,215,100,(255,255,255),12); put(c,f'{m//60}:{m%60:02d}:00',540,390,210,(255,214,70),16)
    elif t<50.55: sky(c,t); cam(c,1+.07*seg(t,48.9,49.15),540,800); sister(c,540,2080,2.75,t,talk(t,'S'),'hip',towel=True,brow=.8); put(c,'"WHY IS IT',540,1420,190,(255,255,255),18,sc=back(seg(t,49.05,49.25))); put(c,'SO LOUD?"',540,1625,230,(255,190,230),20,sc=back(seg(t,49.55,49.75)))
    elif t<52.9:                                      # I know everything
        house(c,t,2600,.55,alarm=.35); cam(c,1+.07*seg(t,50.6,52.9),540,1000); robot(c,310,1620,1.38,t,talk(t,'R'),'evil','fwd',look=1); sister(c,840,1740,1.42,t,0,'hip',look=-1,towel=True)
        u=(t*1.2)%1; c.rectangle(660,960+720*u,370,14); c.set_source_rgba(*LED,.8); c.fill(); vignette(c,.5)
    elif t<53.85: house(c,t,2900,.75); cam(c,1+.10*seg(t,52.9,53.8),540,900); sister(c,540,2060,2.75,t,talk(t,'S'),'hip',towel=True); vignette(c,.45)
    elif t<55.5: sky(c,t); cam(c,1+.07*seg(t,53.85,54.1),540,800); sister(c,540,2080,2.75,t,talk(t,'S'),'hip',towel=True,smirk=True,tilt=.05); put(c,"\"WHERE'S YOUR",540,1420,170,(255,255,255),18,sc=back(seg(t,54.15,54.35))); put(c,'CHARGER?"',540,1625,240,(255,214,70),20,sc=back(seg(t,54.75,54.95)))
    elif t<57.5: house(c,t,2600,.5); cam(c,1+.20*ease(seg(t,55.6,57.2)),540,1000); robot(c,540,1900,1.75,t,0,'smug' if t<56.5 else 'shock','chest',batt=2,tilt=.05*sin(t*4)); vignette(c,.6)
    elif t<59.0: c.set_source_rgb(.07,.02,.05); c.paint(); glow(c,540,820,900,(1,.1,.15),.55+.2*sin(t*9)); shake(c,t,57.6,26); battery(c,525,820,3.3*max(.05,back(seg(t,57.5,57.75))),9,0); put(c,'2%',540,1230,330,(255,80,80),22,sc=back(seg(t,57.6,57.85)))
    elif t<61.7:                                      # the empty wall
        house(c,t,3700,.75); cam(c,1+.14*seg(t,59,61.7),660,900); outlet(c,750,860,1.35); robot(c,300,1760,1.45,t,0,'load' if t<60.45 else 'shock','hip' if t<60.45 else 'face',look=1,batt=2); 
        if t>60.4:
            c.save(); c.translate(750,860); c.set_dash([26,20]); c.set_line_width(10); c.set_source_rgb(1,.3,.35); ell(c,0,0,210,250); c.stroke(); c.set_dash([]); c.restore(); put(c,'NO CHARGER',540,330,170,(255,110,110),15,sc=back(seg(t,60.5,60.75)),rot=-.05)
        vignette(c,.5)
    elif t<64.0: borrowed(c,t)
    elif t<65.2: sky(c,t); cam(c,1+.07*seg(t,64,64.25),540,800); sister(c,430,2040,2.45,t,talk(t,'S'),'charger',towel=True,smirk=True,eyes='open'); put(c,"\"IT'S MINE NOW.\"",540,1600,200,(255,200,235),18,sc=back(seg(t,64.05,64.3)),maxw=980)
    elif t<66.45: house(c,t,2600,.4,alarm=.5); cam(c,1+.15*seg(t,65.2,66.4),540,760); robot(c,540,2230,2.2,t,talk(t,'R'),'shock','face',batt=2,rage=.5); vignette(c,.65)
    elif t<68.8: pw=1-.45*ease(seg(t,67.3,68.3)); house(c,t,2600,.75); cam(c,1.06,540,1100); robot(c,540,1660,1.5,t,0,'shock' if t<67.2 else 'sleepy','down',power=pw,batt=1); vignette(c,.5); label(c,'LOW POWER',330,180,(255,200,60),t,67.3)
    elif t<71.2: pw=.55-.45*ease(seg(t,69.1,70.4)); house(c,t,2600,.75); cam(c,1.10+.06*seg(t,68.8,71),540,1000); robot(c,540,1700,1.55,t,0,'sleepy','down',power=pw,batt=1); vignette(c,.55); put(c,'VERY LOW POWER',540,350,160,(255,120,70),16,sc=back(seg(t,69.2,69.42)),maxw=800)
    elif t<75.1:                                      # coat rack
        house(c,t,2600,.9); cam(c,1+.05*seg(t,73,75),540,1100); rx=540 if t<73.0 else 390; tw=ease(seg(t,73.7,74.2)) if t>73.7 else 0; shake(c,t,74.2,10)
        robot(c,rx,1660,1.45,71.2,0,'sleepy','rack',power=0,batt=0,towel=tw)
        if t<73.0:
            for q,co,hh in((-1,'c9453f',360),(1,'2c8f86',300)):
                u=ease(seg(t,71.7+.2*(q>0),72.1+.2*(q>0))); X=rx+q*440; Y=950-900*(1-u); c.save(); c.translate(X,Y); curve(c,[(-16,-20),(-92,40),(-104,hh),(0,hh+22),(104,hh),(92,40),(16,-20)]); fs(c,hx(co),11); c.move_to(0,0); c.line_to(0,hh+14); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke(); c.restore()
            label(c,'COAT RACK',330,200,(255,255,255),t,72.1)
        else: sister(c,850,1750,1.5,t,0,'hand' if 73.4<t<74.3 else 'hip',look=-1,flip=-1 if 73.4<t<74.3 else 1,smirk=t>74.2,towel=t<73.75)
        vignette(c,.4)
    elif t<77.6: house(c,t,2600,1.); robot(c,800,1480,.95,71.2,0,'sleepy','rack',power=0,batt=0,towel=1); you(c,250,1760,1.5,t,'open',(1,-.2),'smile','up' if t>76.4 else 'down'); sister(c,600,1770,1.45,t); vignette(c,.4); odds(c,3+96*ease(seg(t,75.5,76.7)),75.15,t)
    elif t<79.5: house(c,t,3000,.95); you(c,290,1760,1.75,t,'open',(1,-.2),'smile','wave'); sister(c,790,1750,1.65,t); put(c,'THANK YOU!',330,820,130,(255,255,255),12,sc=back(seg(t,78.5,78.8)),rot=-.07); vignette(c,.4)
    elif t<82.8:                                      # the hoodie
        z=ease(seg(t,80.2,81.2)); house(c,t,3000,.85); cam(c,1+.55*z,560,1230); sister(c,560,1830,2.3,t,0,'down',look=.9 if t>81.8 else 0,eyes='bored' if t<81.8 else 'open')
        u=back(seg(t,81.5,81.75))
        if u>.03: c.save(); c.translate(560,1330); c.rotate(-.06); c.scale(u,u); c.rectangle(-205,-82,410,164); fs(c,(1,1,1),9); put(c,'BELONGS TO:',0,-36,54,(90,80,110),0); put(c,'YOU',0,32,92,(215,40,50),0); c.restore()
        vignette(c,.4)
    elif t<83.95: sky(c,t); cam(c,1+.07*seg(t,82.8,83),540,800); sister(c,540,2080,2.75,t,talk(t,'S'),'hip',brow=.5); put(c,"\"NO IT'S NOT.\"",540,1590,230,(255,200,235),20,sc=back(seg(t,82.9,83.15)),maxw=980)
    else:
        house(c,t,3300+ (0 if t<85.5 else (t-85.5)*60),.95); sister(c,690,1750,1.65,t,0,'charger',smirk=True); you(c,235,1760,1.6,t,'wide' if t<85.5 else 'open',(1,-.3),'wavy'); u=max(.05,back(seg(t,84.0,84.3))); p=1+.04*sin(t*9); c.save(); c.translate(540,370); c.scale(u*p,u*p); c.rectangle(-440,-180,880,360); fs(c,hx('ff3355'),14,(1,1,1)); put(c,'SEND THIS TO',0,-80,120); put(c,'YOUR SISTER',0,75,160,(255,224,90),maxw=800); c.restore(); vignette(c,.35)
    c.restore()
    for a,b,who,g in CAP:
        if a<=t<b and not any(x<=t<y for x,y in((2.0,3.9),(6.25,7.6),(48.9,50.55),(53.85,55.5),(57.5,59.0),(64,65.2),(82.8,83.95))):
            tw=[T(w[2].upper(),104,(255,255,255),12)[1] for w in g]; tot=sum(tw)+22*(len(g)-1); sc=min(1,980/tot); x=540-tot*sc/2
            for w,q in zip(g,tw):
                on=w[0]<=t<w[1]+.03; col=((255,214,70) if who=='N' else ((130,255,175) if who=='R' else (255,190,230))) if on else (255,255,255)
                put(c,w[2].upper(),x+q*sc/2,1590 if t>=7.6 else 1790,104,col,12,sc=sc*(1.08 if on else 1)); x+=(q+22)*sc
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
    for t0,t1,st in((0,2.25,-1.4),(4.0,6.3,3.6)):
        last=None
        for i in range(int(out(t0)*200),int(out(t1)*200)):
            a=int(wang(src(i/200),st,t1,3,8)/(pi/8))
            if last is not None and a!=last: add(i/200,tick,.28)
            last=a
    for x in(2.25,6.3): add(out(x),boom,.6); [add(out(x)+i*.05,bell(523*2**(k/12),.7),.10) for i,k in enumerate((0,3,7) if x<3 else (0,4,7))]
    bt=60/112; k=0; root=[49,49,46.25,51.9]
    while k*bt<NF/FPS:
        s=src(k*bt); quiet=(31.5<s<32.75) or (44.2<s<50.55) or (52.9<s<55.5)
        if not quiet:
            add(k*bt,bass(root[(k//8)%4],bt*.9),.13)
            if k%2==0: add(k*bt,kick,.22)
            if s<64: add(k*bt+bt/2,bell(root[(k//8)%4]*8*(1 if k%4 else 1.189),.3),.022)
            else: add(k*bt+bt/2,bell(root[(k//8)%4]*8*(1.26 if k%4 else 1.5),.35),.03)
        k+=1
    def noise(d,k): z=q(d); return np.random.default_rng(2).normal(0,.35,len(z))*np.exp(-z*k)
    def beep(f,d): z=q(d); return np.sign(np.sin(6.2832*f*z))*.3*np.minimum(1,(d-z)*80)*np.minimum(1,z*400)
    def creak(d,f): z=q(d); ph=np.cumsum(f+f*.35*np.sin(z*5)+8*np.sin(z*60))/sr; return (np.sign(np.sin(6.2832*ph))*.3+np.sin(6.2832*ph*3)*.2)*np.minimum(1,z*8)*np.minimum(1,(d-z)*8)*(.5+.5*np.sin(6.2832*19*z))
    for i in range(3): add(out(8.55+i*.38),beep(880+220*i,.06),.25)
    for i in range(14): add(out(11.5)+i*.085,drop(520+40*(i%4),180,.07,40),.14)
    add(out(13.1),drop(260,80,.15,20),.6); add(out(19.65),boom,.7); add(out(19.65),noise(.12,40),.4); add(out(20.1),drop(300,90,.15,22),.5)
    z=q(1.3); add(out(21.0),np.sin(6.2832*(160*z+90*z*z))*np.minimum(1,z*3)*np.minimum(1,(1.3-z)*6),.12); add(out(22.9),boom,.7)
    for i in range(6): add(out(27.3)+i*.16,drop(240,90,.07,35),.3)
    add(out(30.0),bell(880,.3),.12); add(out(32.75),boom,.8); add(out(32.75),beep(140,.35),.45)
    for i in range(20): add(out(34.1)+i*.05,noise(.02,120),.25)
    add(out(37.4),noise(.5,8),.6); add(out(37.4),boom,.9)
    z=q(.5); add(out(39.1),np.sin(6.2832*(1500*z-900*z*z))*np.exp(-z*5),.16)
    for i in range(5): add(out(39.9)+i*.28,beep(1200,.05),.22)
    add(out(41.3),boom,.5); add(out(45.2),creak(.9,110),.30); add(out(45.6),noise(1.2,1.5),.10); add(out(48.95),boom,.7)
    for i in range(9): add(out(46.8)+i*.13,drop(1800,1200,.03,90),.22)
    for i in range(4): add(out(56.5)+i*.18,beep(500-60*i,.09),.25)
    add(out(57.6),boom,.8); [add(out(57.6)+i*.3,beep(330,.14),.35) for i in range(4)]; add(out(60.5),drop(300,70,.35,9),.6)
    for i in range(4): add(out(61.75+i*.36),bell(659*2**(i*2/12),.3),.12)
    add(out(64.05),boom,.6); z=q(1.3); add(out(67.2),np.sin(6.2832*(330*z-95*z*z))*np.exp(-z*1.4),.20); z=q(1.6); add(out(69.1),np.sin(6.2832*(200*z-55*z*z))*np.exp(-z*1.2),.22)
    add(out(71.7),drop(260,90,.12,22),.4); add(out(71.95),drop(260,90,.12,22),.4); add(out(74.15),noise(.25,14),.5); add(out(74.15),drop(190,60,.2,16),.6)
    [add(out(76.5)+i*.07,bell(523*2**(k/12),.7),.10) for i,k in enumerate((0,4,7,12))]
    add(out(81.5),drop(400,160,.12,25),.5); add(out(82.85),boom,.6); [add(out(84.05)+i*.07,bell(659*2**(k/12),.6),.09) for i,k in enumerate((0,5,9))]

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
        assert all([p.wait()==0 for p in ps]); audio('/tmp/w.wav'); open('/tmp/wl.txt','w').write("file '/tmp/wp0.mp4'\nfile '/tmp/wp1.mp4'\n"); o=HERE+'/../videos/wheel_robot_sister.mp4'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','/tmp/wl.txt','-i','/tmp/w.wav','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5','-ar','44100','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o],check=True); print(o)
