"""Medusa hunts you, the Grim Reaper saves you. python3 ep_medusa_reaper.py [still t..|part a b out]  (t = seconds in the original voice track)"""
import sys,os,re,json,subprocess,wave
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from toon import *
WK=HERE+'/work/medusa_reaper'; FPS=30
LN="""0.00 One 0.30 wheel 0.64 picks 1.04 what 1.30 hunts 1.64-2.0 you 2.56-3.00 MEDUSA
3.70 The 3.88 other 4.10 picks 4.54 what 4.78 saves 5.18-5.5 you 6.10 THE 6.22 GRIM 6.58-6.96 REAPER
7.74 One 7.96 look 8.18 from 8.40 her 8.70 turns 9.18 you 9.38 to 9.52-9.98 stone 10.18 and 10.74 he 10.90 has 11.10 never 11.52 missed 11.84 an 12.04-12.42 appointment
13.28 Do 13.46 you 13.66 survive 14.18 the 14.42-14.62 night?
15.62 You 15.78 wake 16.02 up 16.20 in 16.32 a 16.42 temple 16.80 full 17.30 of 17.50 statues 17.92 very 19.08 realistic 19.66-20.26 statues
21.14 One 21.32 of 21.46 them 21.66 is 21.88 holding 22.12 a 22.34-22.66 phone
M 23.30 Look 23.56 at 23.76-24.00 me
24.76 You 24.88 do 25.04 not 25.44 look 25.76 at 25.92-26.08 her
26.66 Survival 27.12 odds: 27.86-28.7 40%
29.12 So 29.28 you 29.40 run 29.64 with 29.82 your 29.94 eyes 30.20-30.84 closed 30.94 This 31.10 goes 31.30-31.64 badly
31.94 You 32.10 hit 32.24 a 32.34-32.66 wall 32.92 Then 33.12 you 33.26 hit 33.42 another 33.68-34.02 wall
34.36 Your 34.56 feet 34.84 start 35.14 turning 35.42 to 35.62-35.96 stone
36.46 Three 36.68-37.02 percent
M 37.54 Everybody 38.00 looks 38.52-39.06 eventually
39.86 Then 40.12 every 40.68 candle 41.10 goes 41.46-41.82 out
R 42.30-42.72 Evening.
43.18 The 43.36 Grim 43.70-44.30 Reaper
44.80 Medusa 45.22 stares 45.74 right 46.16 at 46.40-46.76 him 46.96 Full 47.20-47.58 power
48.20 And 48.44 nothing 48.78-49.3 happens
M 49.82 Why 50.06 aren't 50.30 you 50.48-50.82 stone?
R 51.42 No 51.66-52.0 eyes.
52.66 She 52.78 tries 53.12-53.72 again 54.04 He 54.24 checks 54.48 his 54.68-55.42 watch
55.56 Then 55.84 he 56.02 lifts 56.32 his 56.58-57.04 scythe 57.50 It 57.58 is 57.74 very, 58.58 very 58.76-59.50 shiny
M 59.70 Oh 59.90-60.28 no.
61.02 She 61.18 sees 61.52 her 61.68 own 62.00-62.82 reflection 63.10 Now 63.30 she's 63.80 the 63.96-64.32 statue
64.98 Survival 65.46 odds: 66.12-66.94 99%
67.66 You 67.84 ask 68.12 why 68.38 he 68.56 saved 68.90-69.16 you
69.58 He 69.74 pulls 70.00 out 70.18 a 70.34 very 70.66 long 70.96 list 71.36 and 71.84 finds 72.20 your 72.44-72.88 name
R 73.30 You're 73.52 on 73.70 here. 74.06 Just 74.50 not 74.70-75.04 tonight.
75.58 Follow 75.88 before 76.40 he 76.64 checks 76.88-77.4 again"""
LINES=[]
for l in LN.split('\n'):
    who='N'
    if l[1]==' ' and l[0] in 'MR': who,l=l[0],l[2:]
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
    if any(abs(b-x)<.1 for x in(49.3,)): lim=.42
    if g>lim: KEEP.append((cur,b+lim*.6)); cur=a2-lim*.4
KEEP.append((cur,77.55)); SP=1.05; TAIL=.5
DUR=sum(b-a for a,b in KEEP)/SP+TAIL; NF=int(DUR*FPS)
def src(o):
    o*=SP
    for a,b in KEEP:
        if o<b-a: return a+o
        o-=b-a
    return 77.5+o
def out(s):
    o=0
    for a,b in KEEP:
        if s<a: return o/SP
        if s<=b: return (o+s-a)/SP
        o+=b-a
    return o/SP
# ------------------------------------------------------------------ wheel
RED=['WEREWOLF','MUMMY','KRAKEN','MEDUSA','BANSHEE','MINOTAUR','VAMPIRE','YETI']; BLUE=['ZEUS','A GOOSE','ANUBIS','GRIM REAPER','YOUR GRANDMA','BIGFOOT','THOR\'S GOAT','A WIZARD']
BLUE[6]='A UNICORN'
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
    k=ease(seg(t,3.35,3.7)); one=t<3.5
    # camera slides from the red wheel to the blue one
    c.save(); c.translate(0,-H*k)
    w=t>=2.5; wheel(c,540,900,430,RED,wang(t,-1.2,2.5,3,8),[hx('c32232'),hx('7e1226')],3,w)
    c.new_path(); c.move_to(540,500); c.line_to(495,415); c.line_to(585,415); c.close_path(); fs(c,(1,1,1),9)
    put(c,'WHAT HUNTS YOU',540,300,110,(255,90,90),10)
    if w:
        u=max(.05,back(seg(t,2.5,2.8))); glow(c,540,1000,700,(1,.2,.25),.5*u); medusa(c,540,1560,1.35*u,t,talk(t,'M'),.9*u); put(c,'MEDUSA',540,1640,190,(255,233,74),14,sc=u)
    c.translate(0,H)
    w=t>=5.95; wheel(c,540,900,430,BLUE,wang(t,3.2,5.95,3,8),[hx('2360c9'),hx('153a86')],3,w)
    c.new_path(); c.move_to(540,500); c.line_to(495,415); c.line_to(585,415); c.close_path(); fs(c,(1,1,1),9)
    put(c,'WHAT SAVES YOU',540,300,110,(110,180,255),10)
    if w:
        u=max(.05,back(seg(t,5.95,6.25))); glow(c,540,1000,700,(.3,.6,1),.5*u); reaper(c,540,1560,1.3*u,t); put(c,'GRIM REAPER',540,1640,170,(170,215,255),14,sc=u)
    c.restore()
def scene_vs(c,t):
    foc=0 if t<10.1 else (1 if t<13.1 else .5); sp=lambda x:x
    d={0:180,1:-180,.5:0}[foc]; p0={0:0,1:180,.5:-180}[foc]; u=ease(seg(t,{0:7.4,1:10.1,.5:13.1}[foc],{0:7.7,1:10.4,.5:13.4}[foc])); dx=p0+(d-p0)*u
    for side,(ca,cb) in enumerate(((hx('5a0f22'),hx('a01f38')),(hx('0d2250'),hx('2458b0')))):
        c.save(); c.new_path()
        P=[(0,0),(700+dx,0),(380+dx,H),(0,H)] if side==0 else [(700+dx,0),(W,0),(W,H),(380+dx,H)]
        for q in P: c.line_to(*q)
        c.close_path(); c.clip(); c.set_source_rgb(*ca); c.paint(); cx0,cy0=(270,860) if side==0 else (810,860)
        for i in range(12): a=i*pi/6+t*.25; c.move_to(cx0,cy0); c.line_to(cx0+cos(a)*2200,cy0+sin(a)*2200); c.line_to(cx0+cos(a+pi/12)*2200,cy0+sin(a+pi/12)*2200); c.close_path(); c.set_source_rgb(*cb); c.fill()
        if side==0:
            medusa(c,285+dx*.6,1440,1.25+.12*(foc==0)*u,t,0,.9 if t<10 else .3)
        else: reaper(c,810+dx*.6,1440,1.05+.12*(foc==1)*u,t,arms='watch' if t>10.6 and t<13 else 'scythe',shine=((t*.5)%1.6))
        c.restore()
    c.move_to(700+dx,0); c.line_to(380+dx,H); c.set_source_rgb(1,1,1); c.set_line_width(14); c.stroke()
    if foc==.5:
        put(c,'DO YOU',540,860,190,(255,255,255),16,sc=back(seg(t,13.2,13.5))); put(c,'SURVIVE?',540,1060,230,(255,214,70),18,sc=back(seg(t,13.6,13.9)))
    else:
        put(c,'1 LOOK = STONE' if foc==0 else 'NEVER LATE',540,330,140,(255,233,74) if foc==0 else (170,215,255),13,sc=back(u))
STAT=[(140,1500,.95,'up','wide','scream'),(560,1470,.8,'fwd','wide','scream'),(960,1520,1.,'down','wide','o'),(1500,1500,1.05,'phone','open','smile')]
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
def draw(c,t):
    c.save()
    if t<7.35: scene_wheel(c,t)
    elif t<15.1: scene_vs(c,t)
    elif t<23.2:                                      # temple of statues
        cam=0+ease(seg(t,16.6,20.4))*980+ease(seg(t,20.7,21.4))*20; z=1+.75*ease(seg(t,21.0,21.9)); c.translate(540,1200); c.scale(z,z); c.translate(-540,-1200-40*(z-1))
        temple(c,t,cam)
        for x,y,s,ar,ey,mo in STAT: you(c,x-cam+(60 if ar=='phone' else 0),y+90,s*1.15,t,ey,(0,0),mo,ar,stone=1,phone=ar=='phone')
        if t<18.4: you(c,360-cam*.72,1720,1.15,t,'closed' if t<16.0 else 'wide',(sin(t*3),-.2),'wavy',run=None)
        else: you(c,250,1760,1.15,t,'wide',(1,-.3),'wavy')
        vignette(c,.55)
    elif t<24.55:                                     # her eyes in the dark
        temple(c,t,1300,.25,candles=.4); z=1+.25*seg(t,23.2,24.55); c.translate(540,800); c.scale(z,z); c.translate(-540,-800)
        medusa(c,540,1650,1.75,t,talk(t,'M'),1.,look=0); vignette(c,.8)
    elif t<29.0:
        temple(c,t,1300,.8); medusa(c,800,1400,.95,t,0,.8); z=1; you(c,400,1740,1.9,t,'closed','' or (0,0),'wavy','cover' if t<28.9 else 'down'); vignette(c,.5)
        odds(c,60-20*ease(seg(t,27.0,27.8)),26.4,t)
    elif t<34.2:                                      # running blind
        hit=32.36 if t<33.2 else 33.72; cam=1300+(min(t,32.36)-29)*760+(max(0,min(t,33.72)-32.9))*700; shake(c,t,hit,40)
        temple(c,t,cam,.9); s1=t<33.0; wx=[(32.36,0),(33.72,1)]
        for h_,i in wx:
            x=790+max(0,(h_-t))*760
            if t>h_-1.2 and (t<h_+.55): c.rectangle(x,300,500,1450); fs(c,hx('7b6272'),12); [ (c.move_to(x,300+j*120),c.line_to(x+500,300+j*120)) for j in range(1,12)]; c.set_source_rgba(*INK,.6); c.set_line_width(7); c.stroke()
        st=(32.36<=t<32.9) or t>=33.72
        you(c,600 if st else 480,1720,1.45,t,'x' if st else 'closed',(0,0),'scream' if st else 'wavy','fwd' if not st else 'up',None if st else t*17,lean=.10 if not st else -.18)
        if t<32: medusa(c,-60+60*sin(t),1400,1.0,t,0,1,face='smug',arms='reach')
        for h_,_ in wx: bang(c,760,900,t,h_)
        vignette(c,.45); odds(c,40-22*ease(seg(t,32.3,34)),0,t)
    elif t<37.4:                                      # turning to stone
        temple(c,t,2000,.8,tint=(1,.5,.2)); k=ease(seg(t,34.7,37.2))*.62; glow(c,540,1500,600,(1,.9,.2),.3)
        z=1+.12*seg(t,34.2,37.4); c.translate(540,1500); c.scale(z,z); c.translate(-540,-1500)
        X,Y,S=540,1720,2.35; A=dict(eyes='wide',look=(0,1),mouth='scream' if t>36 else 'wavy',arms='up' if t>36 else 'down')
        you(c,X,Y,S,t,**A); c.save(); yy=Y-430*S*k; c.rectangle(0,yy,W,H-yy); c.clip(); you(c,X,Y,S,t,**{**A,'stone':.999}); c.restore()
        c.move_to(X-240,yy); [c.line_to(X-240+i*30,yy+(8 if i%2 else -8)) for i in range(17)]; c.set_source_rgba(1,.95,.5,.9); c.set_line_width(9); c.stroke()
        vignette(c,.6,(.35,0,0) if t>36.3 else (0,0,0)); odds(c,18-15*ease(seg(t,34.6,36.4)),0,t)
    elif t<39.5:                                      # whisper close up
        temple(c,t,2100,.35,candles=.6); z=1+.3*seg(t,37.4,39.5); c.translate(540,820); c.scale(z,z); c.translate(-540,-820); medusa(c,540,2130,2.35,t,talk(t,'M'),1.,arms='face'); vignette(c,.75)
    elif t<43.0:                                      # candles out, evening
        k=1-seg(t,39.9,41.5); temple(c,t,2100,.12+.6*k,candles=k*1.01 if t<41.6 else -1)
        if t<41.7: medusa(c,760,1400,1.0,t,0,.5,face='confused',look=-1); you(c,300,1740,1.3,t,'wide',(1,-1),'wavy',stone=0)
        c.set_source_rgba(0,0,.02,.9*seg(t,41.2,41.7)); c.paint()
        if t>41.75:
            a=seg(t,41.75,42.1)
            for sd in(-1,1): ell(c,540+sd*62,760,30*a,34*a); c.set_source_rgb(.55,.8,1); c.fill(); glow(c,540+sd*62,760,170,(.35,.65,1),.7*a)
            put(c,'"EVENING."',540,1160,170,(170,215,255),12,sc=back(seg(t,42.25,42.5)))
    elif t<44.75:                                     # reveal
        temple(c,t,2100,.35,tint=(.35,.65,1)); u=back(seg(t,43.0,43.35)); glow(c,540,900,900,(.3,.6,1),.55); reaper(c,520,1640,1.55*(.8+.2*u),t,shine=seg(t,43.4,44.4)); put(c,'THE GRIM REAPER',540,250,150,(170,215,255),13,sc=back(seg(t,43.2,43.5))); vignette(c,.6)
    elif t<49.6:                                      # stare down
        on=45.7<t<47.9; pw=1 if t<46.9 else 1.8
        if on: c.translate(5*pw*sin(t*80),4*pw*cos(t*67))
        temple(c,t,2100,.55,tint=(.5,.7,1)); reaper(c,800,1500,1.1,t,arms='scythe',tilt=0 if t<48.2 else .16*sin(min(1,(t-48.2)*3)*pi/2)); medusa(c,250,1500,1.12,t,0,1 if on else .3,face='angry' if t<48 else 'confused',arms='reach' if on else 'hip',look=1)
        if on:
            for sd in(-1,1): beam(c,250+sd*39,830,770+sd*28,815,t,1,34*pw)
            star(c,770,810,120*pw*(1+.3*sin(t*50)),.9)
        you(c,540,1790,.9,t,'wide',(1 if t<48 else -1,-1),'o')
        if t>48.7: put(c,'. . .',800,560,200,(255,255,255),12,sc=back(seg(t,48.7,48.9)))
        vignette(c,.55)
    elif t<51.2: temple(c,t,2100,.5,tint=(.5,.7,1)); medusa(c,520,1900,1.95,t,talk(t,'M'),.3,face='confused',look=1); vignette(c,.6)
    elif t<52.4:
        temple(c,t,2100,.35,tint=(.35,.65,1)); z=1+.12*seg(t,51.2,51.6); c.translate(540,820); c.scale(z,z); c.translate(-540,-820); reaper(c,540,2200,2.3,t,talk(t,'R'))
        if t>51.66: put(c,'NO EYES.',540,1420,220,(170,215,255),16,sc=back(seg(t,51.62,51.85)))
        vignette(c,.6)
    elif t<54.0:
        c.translate(9*sin(t*80),7*cos(t*67)); temple(c,t,2100,.6,tint=(1,.9,.3)); reaper(c,800,1500,1.1,t); medusa(c,250,1500,1.12,t,.8,1,face='angry',arms='up',look=1)
        for sd in(-1,1): beam(c,250+sd*39,830,770+sd*28,815,t,1,80)
        star(c,770,810,260*(1+.3*sin(t*50)),.95); vignette(c,.5)
    elif t<55.5:                                      # checks watch while being blasted
        temple(c,t,2100,.6,tint=(1,.9,.3)); 
        for sd in(-1,1): beam(c,-60,900+sd*30,520+sd*50,880,t,.9,60)
        reaper(c,560,2050,1.95,t,arms='watch',tilt=-.12); put(c,'TICK',250,700+20*sin(t*8),100,(255,255,255),9,a=.9*(int(t*3)%2==0)); put(c,'TOCK',840,560,100,(255,255,255),9,a=.9*(int(t*3)%2==1)); vignette(c,.5)
    elif t<59.6:                                      # shiny scythe
        temple(c,t,2100,.45,tint=(.5,.7,1)); z=1+.35*ease(seg(t,57.2,58)); c.translate(500,700); c.scale(z,z); c.translate(-500,-700)
        k=ease(seg(t,55.8,56.8)); reaper(c,520,1720,1.5,t,arms='raise' if t>56.1 else 'scythe',shine=((t-57.4)/.7)%1.3 if t>57.4 else -1)
        if t>57.5:
            q=(t-57.5); star(c,520,520-20*0,150*abs(sin(q*4))+30,.95); star(c,330,610,80*abs(sin(q*5+1)),.9)
        vignette(c,.5)
        c.restore(); c.save()
        if t>58.5: put(c,'SO SHINY',540,1330,170,(255,255,255),14,sc=back(seg(t,58.7,58.95)))
    elif t<63.0:                                      # reflection
        if t<60.9:
            temple(c,t,2100,.5,tint=(.5,.7,1)); z=1+.25*seg(t,59.6,60.9); c.translate(540,800); c.scale(z,z); c.translate(-540,-800); medusa(c,540,2100,2.3,t,0,.4,face='shock',arms='face'); vignette(c,.6)
        else:                                         # her face in the blade
            c.set_source_rgb(.05,.07,.13); c.paint(); glow(c,540,900,1000,(.4,.6,1),.5)
            def blade(): c.new_path(); c.move_to(1100,420); c.curve_to(760,180,240,340,-60,1080); c.curve_to(300,1500,900,1330,1120,1240); c.close_path()
            blade(); g=cairo.LinearGradient(0,300,W,1300); g.add_color_stop_rgb(0,.72,.80,.92); g.add_color_stop_rgb(.5,.95,.98,1); g.add_color_stop_rgb(1,.6,.68,.8); c.set_source(g); c.fill_preserve(); c.save(); c.clip()
            k=ease(seg(t,61.7,62.9)); c.save(); c.translate(1080,0); c.scale(-1,1); medusa(c,520,1880,1.7,t if k<.9 else 1.3,0,1-k,face='shock',arms='face',stone=k*.999); c.restore(); c.set_source_rgba(.8,.9,1,.22); c.paint()
            for i in range(3): X=-300+i*180+1500*((t*.5)%1); c.move_to(X,1700); c.line_to(X+60,1700); c.line_to(X+560,100); c.line_to(X+500,100); c.close_path(); c.set_source_rgba(1,1,1,.35); c.fill()
            c.restore(); blade(); c.set_source_rgb(*INK); c.set_line_width(18); c.stroke(); vignette(c,.5)
    elif t<67.5:                                      # statue
        shake(c,t,63.96,30); temple(c,t,2100,.85); medusa(c,540,1560,1.3,1.3,0,0,face='shock',arms='face',stone=1)
        rs=np.random.default_rng(4)
        for i in range(26):
            d=t-63.0; x=540+rs.uniform(-300,300); y=700+rs.uniform(0,500)+d*d*500*rs.uniform(.5,1.2)
            if y<1600: ell(c,x,y,rs.uniform(5,16),rs.uniform(5,13)); c.set_source_rgba(.6,.6,.64,.9); c.fill()
        you(c,215,1740,1.15,t,'open',(1,-.6),'smile'); reaper(c,900,1560,.92,t)
        if t>65: odds(c,3+96*ease(seg(t,65.3,66.4)),64.9,t)
        vignette(c,.4)
    elif t<69.4: temple(c,t,2500,.8,tint=(.8,.8,1)); reaper(c,740,1540,1.3,t); you(c,290,1740,1.5,t,'open',(1,-.7),'o','wave'); put(c,'WHY ME?',290,870,120,(255,255,255),11,sc=back(seg(t,68.1,68.4)),rot=-.08); vignette(c,.45)
    elif t<73.15:                                     # the list
        temple(c,t,2500,.6,tint=(.6,.75,1)); reaper(c,540,1300,1.15,t,arms='scroll'); L=ease(seg(t,69.8,71.2)); zz=ease(seg(t,71.7,72.4)); 
        c.save(); c.translate(540,1250); c.scale(1+.5*zz,1+.5*zz); c.translate(-540,-1250-60*zz)
        y0,y1=850,850+1250*L; c.rectangle(300,y0,480,y1-y0); fs(c,hx('f3e4bd'),10); c.save(); c.rectangle(300,y0,480,max(0,y1-y0)); c.clip()
        nm=['A. HITCH','OLD MR. FINCH','DAVE','DAVE (AGAIN)','GARY','THE OTHER GARY','YOU','KEVIN','A HAMSTER','BIG TONY','AUNT CAROL','STEVE']
        sc=(1-ease(seg(t,70.2,72.0)))*900
        for i in range(-14,12):
            y=930+i*68+0+sc
            s=nm[i%12]; me=i==6
            if y0-30<y<y1+30: put(c,s,540,y,46 if not me else 58,(60,45,40) if not me else (210,30,40))
            if me and t>72.2: c.new_path(); q=seg(t,72.2,72.7); c.save(); c.translate(540,y); c.scale(1,.42); c.arc(0,0,130,-2,-2+2*pi*q); c.restore(); c.set_source_rgb(.85,.1,.15); c.set_line_width(9); c.stroke()
        c.restore()
        for y in(y0,y1): c.rectangle(280,y-22,520,44); fs(c,hx('b98a4a'),9)
        c.restore(); vignette(c,.45)
    elif t<75.3:
        temple(c,t,2500,.45,tint=(.35,.65,1)); z=1+.12*seg(t,73.15,75.3); c.translate(540,820); c.scale(z,z); c.translate(-540,-820); reaper(c,540,2150,2.2,t,talk(t,'R'),tilt=.06*sin(t*2))
        if t>74.06: put(c,'JUST',540,1290,130,(255,255,255),12,sc=back(seg(t,74.06,74.3)))
        if t>74.5: put(c,'NOT TONIGHT.',540,1470,190,(170,215,255),16,sc=back(seg(t,74.5,74.75)))
        vignette(c,.6)
    else:
        temple(c,t,2500,.75,tint=(.8,.8,1)); reaper(c,760,1500,1.2,t,arms='watch'); you(c,310,1740,1.6,t,'wide',(1,-.6),'wavy'); u=max(.05,back(seg(t,75.55,75.85))); c.save(); c.translate(540,360); p=1+.05*sin(t*9); c.scale(u*p,u*p); c.rectangle(-300,-95,600,190); fs(c,hx('ff3355'),14,(1,1,1)); c.restore(); put(c,'FOLLOW',540,360,150,sc=u*p); vignette(c,.4)
    c.restore()
    for a,b,who,g in CAP:
        if a<=t<b and not(who=='R' and any(k[2] in('Evening.','eyes.','tonight.','not') for k in g)) and g[0][2] not in('MEDUSA','THE','GRIM','REAPER'):
            tw=[T(w[2].upper(),104,(255,255,255),12)[1] for w in g]; tot=sum(tw)+22*(len(g)-1); sc=min(1,980/tot); x=540-tot*sc/2
            for w,q in zip(g,tw):
                on=w[0]<=t<w[1]+.03; col=((255,214,70) if who=='N' else ((150,240,150) if who=='M' else (150,205,255))) if on else (255,255,255)
                put(c,w[2].upper(),x+q*sc/2,1590 if t>=7.35 else 1790,104,col,12,sc=sc*(1.08 if on else 1)); x+=(q+22)*sc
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
    # wheel ticks from the real wheel angle
    for t0,t1 in((0,2.5),(3.6,5.95)):
        last=None
        for i in range(int(out(t0)*200),int(out(t1)*200)):
            a=int(wang(src(i/200),-1.2 if t0==0 else 3.2,t1,3,8)/(pi/8))
            if last is not None and a!=last: add(i/200,tick,.28)
            last=a
    for x in(2.5,5.95): add(out(x),boom,.6); [add(out(x)+i*.05,bell(523*2**(k/12),.7),.10) for i,k in enumerate((0,3,7) if x<3 else (0,4,7))]
    bt=60/104; k=0; root=[55,55,51.9,58.27]
    while k*bt<NF/FPS:
        s=src(k*bt); quiet=(41.4<s<43) or (48.1<s<51.9)
        if not quiet:
            add(k*bt,bass(root[(k//8)%4]*(1 if s<43 else 1.0),bt*.9),.13)
            if k%2==0: add(k*bt,kick,.22)
            if s<60: add(k*bt+bt/2,bell(root[(k//8)%4]*8*(1 if k%4 else 1.189),.3),.022)
            else: add(k*bt+bt/2,bell(root[(k//8)%4]*8*(1.26 if k%4 else 1.5),.35),.03)
        k+=1
    for x in(32.36,33.72): add(out(x),drop(300,70,.35,9),.8)
    for i in range(12): add(out(34.7+i*.2),drop(700-30*i,200,.07,40),.18)
    for x in(39.95,40.3,40.65,41.0,41.4): add(out(x),drop(900,250,.12,25),.25)
    add(out(41.7),boom,.7); add(out(43.05),boom,.8); [add(out(43.05),bell(f,2.),.07) for f in(110,164.8,220)]
    for a,b,g in((45.7,47.9,.10),(52.5,55.4,.10)):
        z=q(out(b)-out(a)); add(out(a),(np.sin(6.2832*(180*z+60*z*z))+.6*np.sin(6.2832*(271*z+80*z*z)))*(1+.5*np.sin(6.2832*17*z))*np.minimum(1,z*6),g)
    for i in range(5): add(out(54.0)+i*.27,tick,.4)
    for x in(57.5,58.2,58.8): [add(out(x)+i*.05,bell(f,.8),.09) for i,f in enumerate((1568,2093,2637,3136))]
    add(out(59.7),drop(500,120,.6,5),.35)
    for i in range(10): add(out(61.8+i*.11),drop(800-40*i,150,.07,40),.2)
    add(out(63.96),boom,.8); [add(out(66.2)+i*.07,bell(523*2**(k/12),.7),.10) for i,k in enumerate((0,4,7,12))]
    for i in range(14): add(out(69.8+i*.1),drop(1200,900,.03,70),.15)
    add(out(72.3),bell(880,.5),.12); add(out(74.5),boom,.7); [add(out(75.6)+i*.07,bell(659*2**(k/12),.6),.09) for i,k in enumerate((0,5,9))]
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
        assert all([p.wait()==0 for p in ps]); audio('/tmp/w.wav'); open('/tmp/wl.txt','w').write("file '/tmp/wp0.mp4'\nfile '/tmp/wp1.mp4'\n"); o=HERE+'/../videos/wheel_medusa_reaper.mp4'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','/tmp/wl.txt','-i','/tmp/w.wav','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5','-ar','44100','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o],check=True); print(o)
