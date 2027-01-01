"""Original cartoon kit for the wheel stories: characters, temple, text. Everything is drawn with cairo."""
import math, os, random
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920; pi=math.pi
ANTON=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fonts','Anton-Regular.ttf')
INK=(.05,.04,.08)
sin,cos=math.sin,math.cos
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def back(x): x=cl(x); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def seg(t,a,b): return cl((t-a)/(b-a))
def mix(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def hx(s): return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
_c={}
def T(s,size,col=(255,255,255),stroke=0):
    k=(s,size,col,stroke)
    if k not in _c:
        f=ImageFont.truetype(ANTON,size); b=f.getbbox(s,stroke_width=stroke)
        im=Image.new('RGBA',(b[2]-b[0]+4,b[3]-b[1]+4)); ImageDraw.Draw(im).text((2-b[0],2-b[1]),s,font=f,fill=tuple(col)+(255,),stroke_width=stroke,stroke_fill=(10,8,16,255))
        a=np.asarray(im).astype(np.uint16); p=a[...,:3]*a[...,3:]//255
        o=np.dstack([p[...,2],p[...,1],p[...,0],a[...,3]]).astype(np.uint8)
        _c[k]=(cairo.ImageSurface.create_for_data(bytearray(o.tobytes()),cairo.FORMAT_ARGB32,im.width,im.height,im.width*4),im.width,im.height)
    return _c[k]
def put(c,s,x,y,size,col=(255,255,255),stroke=0,a=1,sc=1,maxw=960,rot=0):
    im,w,h=T(s,size,tuple(col),stroke); sc*=min(1,maxw/w)
    if a<=0 or sc<=.02: return
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(sc,sc); c.set_source_surface(im,-w/2,-h/2); c.paint_with_alpha(cl(a)); c.restore()
def fs(c,fill,lw=9,ink=INK):
    c.set_source_rgb(*fill); c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def ell(c,x,y,rx,ry,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(rx,ry); c.new_path(); c.arc(0,0,1,0,2*pi); c.restore()
def curve(c,P,close=True):
    n=len(P); c.new_path(); c.move_to(*P[0]); R=range(n if close else n-1)
    for i in R:
        g=(lambda j:P[j%n]) if close else (lambda j:P[max(0,min(n-1,j))])
        a,b,d,e=g(i-1),g(i),g(i+1),g(i+2)
        c.curve_to(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,*d)
    if close: c.close_path()
def limb(c,P,w,col,ink=INK,lw=9):
    curve(c,P,False); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*ink); c.set_line_width(w+2*lw*.9); c.stroke_preserve(); c.set_source_rgb(*col); c.set_line_width(w); c.stroke()
def glow(c,x,y,r,col,a=.6):
    g=cairo.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,*col,a); g.add_color_stop_rgba(1,*col,0); c.set_source(g); c.arc(x,y,r,0,2*pi); c.fill()
STONE=(.60,.61,.64)
def pal(cols,stone):
    out={}
    for k,v in cols.items():
        L=.3*v[0]+.59*v[1]+.11*v[2]; out[k]=mix(v,mix(STONE,(L,L,L*1.03),.45),stone)
    return out
# ---------------------------------------------------------------- YOU
YOU=dict(skin=hx('f6c79b'),coat=hx('ffb52e'),coat2=hx('e08f12'),pants=hx('3a4a7a'),shoe=hx('f4f4f4'),hat=hx('23b5a6'),hat2=hx('17877c'),eye=(1,1,1),pup=INK)
def you(c,x,y,s,t,eyes='open',look=(0,0),mouth='o',arms='down',run=None,stone=0,lean=0,phone=False):
    """origin = floor between the feet, about 430*s tall"""
    p=pal(YOU,stone); c.save(); c.translate(x,y); c.scale(s,s); c.rotate(lean)
    if stone>=1: t=0
    bob=0; 
    if run is not None: bob=-abs(sin(run))*22
    a=sin(run)*.9 if run is not None else 0
    for sd in (-1,1):
        fx=sd*34+(sin(run+(0 if sd>0 else pi))*70 if run is not None else 0); fy=-10-(max(0,cos(run+(0 if sd>0 else pi)))*45 if run is not None else 0)
        limb(c,[(sd*28,-150+bob),((sd*30+fx)/2+ (14 if run is not None else 0),(-150+bob+fy)/2),(fx,fy-12)],34,p['pants'])
        ell(c,fx+10,fy-6,34,18); fs(c,p['shoe'],8)
    c.translate(0,bob+(sin(t*3)*3 if run is None else 0))
    curve(c,[(-72,-150),(-66,-262),(0,-290),(66,-262),(72,-150),(0,-138)]); fs(c,p['coat'])
    c.move_to(0,-280); c.line_to(0,-144); c.set_source_rgb(*p['coat2']); c.set_line_width(7); c.stroke()
    hand=None
    A={'down':[(-1,(-92,-196),(-86,-140)),(1,(92,-196),(86,-140))],'cover':[(-1,(-118,-250),(-34,-352)),(1,(118,-250),(34,-352))],
       'fwd':[(-1,(-10,-240),(90,-262)),(1,(110,-236),(150,-268))],'up':[(-1,(-128,-280),(-120,-380)),(1,(128,-280),(120,-380))],'phone':[(-1,(-92,-196),(-86,-140)),(1,(122,-230),(96,-316))],'wave':[(-1,(-92,-196),(-86,-140)),(1,(130,-280),(128+sin(t*14)*22,-372))]}[arms]
    def drawarms():
        for sd,m,e in A:
            limb(c,[(sd*56,-250),m,e],30,p['coat']); ell(c,e[0],e[1],21,21); fs(c,p['skin'],8)
    if arms not in('cover',): drawarms()
    # head
    ell(c,0,-352,88,82); fs(c,p['skin'])
    curve(c,[(-92,-372),(-84,-438),(0,-468),(84,-438),(92,-372),(0,-392)]); fs(c,p['hat'])
    curve(c,[(-97,-372),(0,-396),(97,-372),(95,-350),(0,-372),(-95,-350)]); fs(c,p['hat2'],8)
    bl=(t%3.1)<.12 and stone==0
    for sd in(-1,1):
        ex=sd*36+look[0]*6
        if eyes=='closed' or (bl and eyes!='x'):
            c.new_path(); c.arc(ex,-344,17,.15*pi,.85*pi) if eyes!='closed' else (c.move_to(ex-18,-350),c.line_to(ex,-340),c.line_to(ex+18,-350)); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
        elif eyes=='x':
            for q in(-1,1): c.move_to(ex-14,-344-14*q); c.line_to(ex+14,-344+14*q)
            c.set_source_rgb(*INK); c.set_line_width(9); c.stroke()
        else:
            r=25 if eyes=='wide' else 21
            ell(c,ex,-346,r,r*1.12); fs(c,p['eye'],7); ell(c,ex+look[0]*9,-346+look[1]*9,8 if eyes=='wide' else 10,9 if eyes=='wide' else 11); c.set_source_rgb(*INK); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(8)
    if mouth=='o': ell(c,0,-300,10,12); c.fill()
    elif mouth=='wavy':
        c.move_to(-26,-300)
        for i in range(1,14): c.line_to(-26+i*4,-300+sin(i*1.4+t*9)*5)
        c.stroke()
    elif mouth=='smile': c.new_path(); c.arc(0,-312,24,.15*pi,.85*pi); c.stroke()
    elif mouth=='scream': ell(c,0,-298,20,24); fs(c,(.45,.08,.1),7)
    else: c.move_to(-16,-300); c.line_to(16,-300); c.stroke()
    if arms=='cover': drawarms()
    if phone:
        c.save(); c.translate(96,-338); c.rotate(-.15); c.rectangle(-24,-42,48,84); fs(c,mix((.1,.1,.14),STONE,.3),7); c.rectangle(-17,-33,34,62); c.set_source_rgb(.55,.9,1); c.fill(); c.restore(); glow(c,96,-338,120,(.5,.85,1),.45)
    if stone>=1:
        random.seed(int(x)); c.set_source_rgba(*INK,.35); c.set_line_width(4)
        for _ in range(4):
            a,b=random.uniform(-50,50),random.uniform(-260,-160); c.move_to(a,b); c.line_to(a+random.uniform(-18,18),b+24); c.line_to(a+random.uniform(-22,22),b+44); c.stroke()
    c.restore()
# ---------------------------------------------------------------- MEDUSA
MED=dict(skin=hx('7fc98a'),skin2=hx('4f9a62'),dress=hx('6a2f8f'),dress2=hx('4d1f6d'),gold=hx('ffc93c'),snake=hx('2fae66'),snake2=hx('1d7a48'),eye=hx('ffe94a'),lip=hx('b8245a'))
def snake(c,x,y,ang,L,t,ph,p,w=26):
    P=[]; 
    for i in range(7):
        k=i/6; b=sin(t*3.2+ph+k*5)*26*k; P.append((x+cos(ang)*L*k-sin(ang)*b,y+sin(ang)*L*k+cos(ang)*b))
    limb(c,P,w,p['snake'],lw=7)
    hx_,hy=P[-1]; d=math.atan2(P[-1][1]-P[-2][1],P[-1][0]-P[-2][0])
    if sin(t*5+ph*3)>.55:
        c.move_to(hx_,hy); c.line_to(hx_+cos(d)*46,hy+sin(d)*46); c.set_source_rgb(.95,.25,.35); c.set_line_width(5); c.stroke()
    ell(c,hx_+cos(d)*8,hy+sin(d)*8,24,18,d); fs(c,p['snake'],7)
    for q in(-1,1):
        ell(c,hx_+cos(d)*12-sin(d)*8*q,hy+sin(d)*12+cos(d)*8*q,4.5,4.5); c.set_source_rgb(*p['eye']); c.fill()
def medusa(c,x,y,s,t,mouth=0,eyes=.4,face='smug',arms='hip',stone=0,look=0):
    """origin = floor centre, about 760*s tall. eyes = glow strength"""
    p=pal(MED,stone); c.save(); c.translate(x,y); c.scale(s,s)
    if stone>=1: t=1.3
    sw=sin(t*1.7)*8
    curve(c,[(-170,-4),(-120,-190),(-74,-330),(-62,-440),(0,-470),(62,-440),(74,-330),(120,-190),(170,-4),(0,10)]); fs(c,p['dress'],11)
    for q in(-1,0,1):
        c.move_to(q*34,-300); c.curve_to(q*50,-200,q*80,-90,q*95,-14); c.set_source_rgb(*p['dress2']); c.set_line_width(9); c.stroke()
    curve(c,[(-78,-318),(0,-296),(78,-318),(76,-350),(0,-330),(-76,-350)]); fs(c,p['gold'],8)
    AR={'hip':[(-1,(-150,-370),(-84,-318)),(1,(150,-370),(84,-318))],'reach':[(-1,(-150,-400),(-210,-470)),(1,(150,-400),(215,-480))],'up':[(-1,(-170,-440),(-150,-590)),(1,(170,-440),(150,-590))],'face':[(-1,(-150,-420),(-92,-560)),(1,(150,-420),(92,-560))]}[arms]
    for sd,m,e in AR:
        limb(c,[(sd*56,-430),m,(e[0],e[1]+sin(t*2+sd)*6)],28,p['skin'],lw=8); ell(c,e[0],e[1]+sin(t*2+sd)*6,20,20); fs(c,p['skin'],8)
        c.new_path(); c.arc((m[0]+sd*56)/2,(m[1]-430)/2,20,0,2*pi); c.set_source_rgb(*p['gold']); c.set_line_width(8); c.stroke()
    limb(c,[(0,-450),(sw*.3,-500)],40,p['skin'],lw=8)
    hx0,hy0=sw,-585
    for i in range(11):
        a=pi*(1.0+(i+.5)/11)+(-.12 if i<5 else .12)*0
        a=pi+pi*(i/10); snake(c,hx0+cos(a)*62,hy0+sin(a)*70-6,a+(-.25+.05*i),118+22*(i%3),t,i*1.7,p)
    for sd in(-1,1): snake(c,hx0+sd*76,hy0+16,pi/2-sd*.55,120,t,sd*2+9,p,22)
    curve(c,[(hx0-84,hy0-30),(hx0-66,hy0-92),(hx0,hy0-108),(hx0+66,hy0-92),(hx0+84,hy0-30),(hx0+58,hy0+58),(hx0,hy0+94),(hx0-58,hy0+58)]); fs(c,p['skin'],10)
    curve(c,[(hx0-70,hy0-78),(hx0,hy0-60),(hx0+70,hy0-78),(hx0+64,hy0-98),(hx0,hy0-84),(hx0-64,hy0-98)]); fs(c,p['gold'],7); ell(c,hx0,hy0-76,12,14); fs(c,p['lip'],6)
    for sd in(-1,1):
        ex,ey=hx0+sd*35,hy0-14
        if stone<1 and eyes>0: glow(c,ex,ey,60+70*eyes,(1,.92,.2),.35+.5*eyes)
        big=1.35 if face=='shock' else 1
        ell(c,ex,ey,25*big,(16 if face=='smug' else 21)*big,sd*-.15 if face!='shock' else 0); fs(c,p['eye'],7)
        ell(c,ex+look*8,ey,4.5 if face!='shock' else 5,13); c.set_source_rgb(*INK); c.fill()
        c.set_source_rgb(*INK); c.set_line_width(9); up={'smug':(-30,-20),'angry':(-22,-34),'shock':(-50,-50),'confused':((-44,-30) if sd<0 else (-24,-30))}[face]
        c.move_to(ex-sd*22,ey+up[0]+(6 if face!='shock' else 0)); c.line_to(ex+sd*24,ey+up[1]-8); c.stroke()
    c.move_to(hx0-6,hy0+18); c.line_to(hx0+6,hy0+22); c.set_line_width(6); c.stroke()
    if face=='shock' : ell(c,hx0,hy0+54,15,20); fs(c,(.35,.05,.12),7)
    elif mouth>.08: ell(c,hx0,hy0+48,24,5+18*mouth); fs(c,(.45,.05,.16),8,p['lip'])
    else:
        c.new_path(); c.move_to(hx0-22,hy0+46)
        c.curve_to(hx0-6,hy0+(58 if face=='smug' else 40),hx0+10,hy0+(58 if face=='smug' else 40),hx0+26,hy0+(40 if face=='smug' else 50)); c.set_source_rgb(*p['lip']); c.set_line_width(11); c.stroke()
    c.restore()
# ---------------------------------------------------------------- GRIM REAPER
def scythe(c,x,y,rot,s=1,shine=-1):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    limb(c,[(0,330),(6,60),(-4,-250),(0,-470)],22,hx('7a5230'),lw=8)
    c.new_path(); c.move_to(14,-478); c.curve_to(-130,-560,-300,-500,-390,-330); c.curve_to(-280,-430,-150,-440,8,-414); c.close_path()
    g=cairo.LinearGradient(-390,-330,14,-478); g.add_color_stop_rgb(0,.80,.87,.96); g.add_color_stop_rgb(.5,.97,.99,1); g.add_color_stop_rgb(1,.60,.68,.80)
    c.set_source(g); c.fill_preserve(); 
    if 0<=shine<=1:
        c.save(); c.clip_preserve(); X=-420+480*shine; c.new_path(); c.move_to(X,-300); c.line_to(X+60,-300); c.line_to(X+150,-600); c.line_to(X+90,-600); c.close_path(); c.set_source_rgba(1,1,1,.95); c.fill(); c.restore()
        c.new_path(); c.move_to(14,-478); c.curve_to(-130,-560,-300,-500,-390,-330); c.curve_to(-280,-430,-150,-440,8,-414); c.close_path()
    c.set_source_rgb(*INK); c.set_line_width(9); c.stroke(); c.restore()
def star(c,x,y,r,a=1):
    c.new_path()
    for i in range(8):
        q=r if i%2==0 else r*.16; b=i*pi/4; c.line_to(x+cos(b)*q,y+sin(b)*q)
    c.close_path(); c.set_source_rgba(1,1,1,a); c.fill()
def reaper(c,x,y,s,t,mouth=0,arms='scythe',shine=-1,tilt=0,rim=(.35,.65,1)):
    """origin = floor centre, about 820*s tall"""
    CL=hx('23242f'); CL2=hx('15161e'); BONE=hx('f1ead6')
    c.save(); c.translate(x,y+sin(t*2)*6); c.scale(s,s)
    glow(c,0,-380,520,rim,.28)
    if arms in('scythe','raise'): 
        k=0 if arms=='scythe' else 1
        scythe(c,205,-330-110*k,.08+.10*k,1,shine)
    w=[sin(t*3+i)*8 for i in range(6)]
    P=[(-215,-6+w[0]),(-170,-250),(-120,-470),(-60,-560),(60,-560),(120,-470),(170,-250),(215,-6+w[1]),(150,-34),(100,6+w[2]),(40,-30),(-20,8+w[3]),(-80,-30),(-140,6+w[4])]
    curve(c,P); fs(c,CL,12,rim if rim else INK)
    for q in(-1,1): c.move_to(q*40,-440); c.curve_to(q*60,-300,q*70,-150,q*88,-50); c.set_source_rgb(*CL2); c.set_line_width(11); c.stroke()
    def hand(hx_,hy):
        ell(c,hx_,hy,24,20); fs(c,BONE,7)
        for i in range(3): c.move_to(hx_-12+i*12,hy-8); c.line_to(hx_-12+i*12,hy+10); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    L,R=(-96,-300),(198,-360)
    if arms=='raise': R=(196,-470)
    if arms=='watch': L=(20,-400); 
    if arms=='point': R=(330,-430)
    if arms=='scroll': L,R=(-150,-400),(150,-400)
    limb(c,[(-104,-470),(-170,-380) if arms!='watch' else (-150,-350),L],54,CL,rim,8); hand(*L)
    if arms!='watch' or True:
        limb(c,[(104,-470),(178,-420),R],54,CL,rim,8); hand(*R)
    if arms=='watch':
        c.save(); c.translate(-28,-388); c.rotate(-.25); c.rectangle(-16,-34,32,68); fs(c,hx('7a4a20'),6); ell(c,0,0,30,30); fs(c,hx('ffc93c'),7); ell(c,0,0,20,20); c.set_source_rgb(1,1,1); c.fill(); c.move_to(0,0); c.line_to(0,-13); c.move_to(0,0); c.line_to(9*cos(t*8),9*sin(t*8)); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke(); c.restore()
    # hood + skull
    c.save(); c.translate(0,-600); c.rotate(tilt)
    curve(c,[(-128,70),(-136,-60),(-70,-168),(10,-196),(80,-160),(136,-60),(128,70),(0,110)]); fs(c,CL,12,rim if rim else INK)
    curve(c,[(-88,40),(-90,-50),(0,-118),(90,-50),(88,40),(0,84)]); c.set_source_rgb(.02,.02,.04); c.fill()
    j=mouth*22
    curve(c,[(-44,34+j),(44,34+j),(36,70+j),(-36,70+j)]); fs(c,BONE,7)
    curve(c,[(-66,-20),(-52,-78),(0,-94),(52,-78),(66,-20),(48,28),(0,40),(-48,28)]); fs(c,BONE,8)
    for sd in(-1,1): ell(c,sd*27,-24,20,23); c.set_source_rgb(.02,.02,.04); c.fill()
    c.move_to(0,-4); c.line_to(-8,12); c.line_to(8,12); c.close_path(); c.set_source_rgb(.02,.02,.04); c.fill()
    for i in range(-3,4): c.move_to(i*11,24); c.line_to(i*11,38); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.restore(); c.restore()
# ---------------------------------------------------------------- places
def temple(c,t,cam=0,light=1.,tint=(1,.62,.25),candles=1.,floor=1420):
    a=mix((.03,.03,.07),(.24,.15,.30),light); b=mix((.02,.02,.05),(.50,.27,.28),light)
    g=cairo.LinearGradient(0,0,0,floor); g.add_color_stop_rgb(0,*a); g.add_color_stop_rgb(1,*b); c.set_source(g); c.paint()
    for lay,(sc,sh) in enumerate(((.55,.35),(1,1))):
        w=170*sc; col=mix((.05,.05,.09),mix((.38,.28,.44),(.66,.52,.58),lay),light)
        for i in range(-3,9):
            x=i*420*sc-((cam*sh)%(420*sc)); x0=x
            g=cairo.LinearGradient(x0,0,x0+w,0); g.add_color_stop_rgb(0,*mix(col,INK,.45)); g.add_color_stop_rgb(.4,*col); g.add_color_stop_rgb(1,*mix(col,INK,.6))
            c.rectangle(x0,-20,w,floor+20); c.set_source(g); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5+4*lay); c.stroke()
            for q in(.25,.5,.75): c.move_to(x0+w*q,130); c.line_to(x0+w*q,floor-70); c.set_source_rgba(*INK,.35); c.set_line_width(6*sc); c.stroke()
            for yy,hh in((60,60),(floor-70*sc-10,80*sc)): c.rectangle(x0-26*sc,yy,w+52*sc,hh); c.set_source_rgb(*mix(col,(1,.9,.8),.12*light)); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5+4*lay); c.stroke()
    g=cairo.LinearGradient(0,floor,0,H); g.add_color_stop_rgb(0,*mix((.05,.05,.09),(.54,.38,.45),light)); g.add_color_stop_rgb(1,*mix((.02,.02,.04),(.12,.08,.14),light)); c.rectangle(0,floor,W,H-floor); c.set_source(g); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(9); c.move_to(0,floor); c.line_to(W,floor); c.stroke()
    c.set_source_rgba(*INK,.4); c.set_line_width(5)
    for i in range(-6,14): c.move_to(W/2+(i*150-(cam%150)-W/2)*1,floor); c.line_to(W/2+(i*150-(cam%150)-W/2)*2.6,H); c.stroke()
    for i in range(-2,8):
        x=i*420+300-(cam%420); y=floor-430; on=candles>((i*37)%10)/10
        c.rectangle(x-34,y+58,68,14); fs(c,hx('6b5a3a'),6); c.rectangle(x-13,y,26,60); fs(c,hx('f3e6c4') if light>.3 else hx('5a5560'),6)
        if on:
            f=1+.12*sin(t*17+i*3)+.08*sin(t*29+i); glow(c,x,y-26,230*f,tint,.42)
            curve(c,[(x,y-62*f),(x+15,y-22),(x,y-4),(x-15,y-22)]); c.set_source_rgb(1,.78,.25); c.fill(); curve(c,[(x,y-38*f),(x+7,y-18),(x,y-8),(x-7,y-18)]); c.set_source_rgb(1,.97,.8); c.fill()
def vignette(c,a=.6,col=(0,0,0)):
    g=cairo.RadialGradient(W/2,900,480,W/2,900,1250); g.add_color_stop_rgba(0,*col,0); g.add_color_stop_rgba(1,*col,a); c.set_source(g); c.paint()
def beam(c,x0,y0,x1,y1,t,a=1,w=46):
    n=math.hypot(x1-x0,y1-y0); 
    for ww,al,col in((w*2.6,.18,(1,.9,.2)),(w*1.3,.45,(1,.93,.3)),(w*.5,.95,(1,1,.85))):
        c.move_to(x0,y0); c.line_to(x1,y1); c.set_source_rgba(*col,al*a); c.set_line_width(ww*(1+.15*sin(t*40))); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
# ---------------------------------------------------------------- VAMPIRE (our own: teal-black hair, plum suit, big collar)
VAM=dict(skin=hx('d9d3ee'),skin2=hx('a79fc9'),cape=hx('1d1830'),lining=hx('b3122e'),suit=hx('3b2a5c'),shirt=hx('f4f1fa'),hair=hx('10131f'),eye=hx('ff3b4e'),sock=hx('ffb52e'))
def shoe(c,x,y,sd=1,s=1,mud=True):
    c.save(); c.translate(x,y); c.scale(sd*s,s)
    curve(c,[(-34,0),(-36,-34),(-8,-44),(14,-26),(58,-20),(66,0)]); fs(c,hx('15151d'),7)
    c.move_to(-36,0); c.line_to(68,0); c.set_source_rgb(*hx('6b4a2a') if mud else INK); c.set_line_width(13); c.stroke()
    if mud:
        for q,r in((-20,10),(20,13),(48,9)): ell(c,q,-6,r,r*.8); c.set_source_rgb(*hx('7a5632')); c.fill()
    c.restore()
def vampire(c,x,y,s,t,mouth=0,eyes=.3,face='smug',arms='down',shoes=True,look=0,sick=0,tilt=0):
    """origin = floor centre, about 800*s tall"""
    p=dict(VAM); p['skin']=mix(p['skin'],hx('8fbf57'),sick)
    c.save(); c.translate(x,y); c.scale(s,s); w=sin(t*2)*8
    up=arms=='cape'
    curve(c,[(-60,-560),(-190 if not up else -330,-470 if not up else -610),(-215 if not up else -370,-200 if not up else -330),(-235+w,-20),(-120,-44),(0,-20+w*.5),(120,-44),(235-w,-20),(215 if not up else 370,-200 if not up else -330),(190 if not up else 330,-470 if not up else -610),(60,-560)]); fs(c,p['lining'] if up else p['cape'],11)
    if up:
        for q in(-1,1):
            for e in((-330,-560),(-345,-330),(-210,-60)): c.move_to(q*60,-520); c.line_to(q*-e[0],e[1]); c.set_source_rgb(*hx('7c0c20')); c.set_line_width(7); c.stroke()
    for sd in(-1,1):
        limb(c,[(sd*34,-280),(sd*40,-150),(sd*44,-40)],46,p['suit'],lw=8)
        if shoes: shoe(c,sd*46,-4,sd)
        else:
            limb(c,[(sd*44,-70),(sd*44,-22),(sd*78,-16)],36,p['sock'],lw=7)
            for yy in(-64,-44): c.move_to(sd*44-18,yy); c.line_to(sd*44+18,yy); c.set_source_rgb(*hx('e0483b')); c.set_line_width(9); c.stroke()
    curve(c,[(-88,-250),(-96,-430),(-70,-520),(0,-536),(70,-520),(96,-430),(88,-250),(0,-236)]); fs(c,p['suit'],10)
    c.new_path(); c.move_to(-42,-524); c.line_to(42,-524); c.line_to(0,-330); c.close_path(); fs(c,p['shirt'],7)
    for q in(-1,1): c.new_path(); c.move_to(0,-500); c.line_to(q*46,-528); c.line_to(q*46,-476); c.close_path(); fs(c,p['lining'],6)
    ell(c,0,-500,13,13); fs(c,hx('ffc93c'),6)
    AR={'down':[(-1,(-140,-400),(-130,-290)),(1,(140,-400),(130,-290))],'reach':[(-1,(-150,-470),(-232,-540)),(1,(150,-470),(232,-540))],'cape':[(-1,(-190,-500),(-318,-590)),(1,(190,-500),(318,-590))],
        'fwd':[(-1,(60,-440),(210,-500)),(1,(190,-440),(300,-470))],'face':[(-1,(-170,-440),(-98,-570)),(1,(170,-440),(98,-570))],'hip':[(-1,(-170,-390),(-92,-310)),(1,(170,-390),(92,-310))]}[arms]
    def hands():
        for sd,m,e in AR:
            e=(e[0],e[1]+sin(t*2.3+sd)*6); limb(c,[(sd*72,-494),m,e],44,p['suit'],lw=8)
            for k in(-.5,0,.5):
                a=math.atan2(e[1]-m[1],e[0]-m[0])+k; c.move_to(*e); c.line_to(e[0]+cos(a)*44,e[1]+sin(a)*44); c.set_source_rgb(*INK); c.set_line_width(21); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.move_to(*e); c.line_to(e[0]+cos(a)*42,e[1]+sin(a)*42); c.set_source_rgb(*p['skin']); c.set_line_width(10); c.stroke()
            ell(c,e[0],e[1],22,20); fs(c,p['skin'],7)
    if arms!='face': hands()
    c.translate(0,-540); c.rotate(tilt); c.translate(0,540)
    for q in(-1,1): c.new_path(); c.move_to(q*30,-524); c.curve_to(q*120,-540,q*170,-620,q*182,-740); c.curve_to(q*120,-690,q*80,-640,q*40,-600); c.close_path(); fs(c,p['lining'],9); 
    hy=-630
    for q in(-1,1): c.new_path(); c.move_to(q*70,hy-20); c.line_to(q*132,hy-66); c.line_to(q*80,hy+28); c.close_path(); fs(c,p['skin'],8)
    curve(c,[(-82,hy-40),(-62,hy-104),(0,hy-118),(62,hy-104),(82,hy-40),(64,hy+44),(0,hy+96),(-64,hy+44)]); fs(c,p['skin'],10)
    c.new_path(); c.move_to(-88,hy-14); c.curve_to(-108,hy-120,-50,hy-158,0,hy-156); c.curve_to(50,hy-158,108,hy-120,88,hy-14); c.curve_to(74,hy-60,52,hy-82,30,hy-84); c.line_to(0,hy-44); c.line_to(-30,hy-84); c.curve_to(-52,hy-82,-74,hy-60,-88,hy-14); c.close_path(); fs(c,p['hair'],8)
    c.new_path(); c.move_to(-50,hy-134); c.curve_to(-20,hy-148,10,hy-146,34,hy-136); c.set_source_rgba(.5,.6,.85,.8); c.set_line_width(7); c.stroke()
    for sd in(-1,1):
        if eyes>0: glow(c,sd*33,hy-6,50+90*eyes,(1,.15,.25),.25+.45*eyes)
    for sd in(-1,1):
        ex,ey=sd*33,hy-6
        big=1.4 if face=='shock' else 1
        ell(c,ex,ey,21*big,(14 if face=='smug' else 18)*big); fs(c,(1,.95,.9) if eyes<.7 else (1,.75,.6),7)
        if eyes>=.9:
            for r in(13,7): ell(c,ex+look*6,ey,r,r); c.set_source_rgb(*p['eye']); c.set_line_width(4); c.stroke()
        else: ell(c,ex+look*8,ey+(5 if face=='down' else 0),8 if face!='shock' else 5,9 if face!='shock' else 6); c.set_source_rgb(*p['eye']); c.fill()
        if face=='down': c.rectangle(ex-26,ey-24,52,20); c.set_source_rgb(*p['skin']); c.fill(); c.move_to(ex-22,ey-4); c.line_to(ex+22,ey-4); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        a,b={'smug':(-26,-36),'angry':(-18,-42),'shock':(-50,-44),'confused':((-44,-32) if sd<0 else (-24,-34)),'down':(-38,-28)}[face]
        c.move_to(ex-sd*22,ey+a); c.line_to(ex+sd*25,ey+b); c.set_source_rgb(*p['hair']); c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.move_to(-4,hy+12); c.line_to(6,hy+24); c.line_to(-6,hy+26); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    m=max(mouth,.9 if face=='shock' else 0); oy=hy+48
    if m>.08:
        ell(c,0,oy,30,6+19*m); fs(c,(.36,.03,.1),7)
        for q in(-1,1): c.new_path(); c.move_to(q*8,oy-5-12*m); c.line_to(q*22,oy-4-10*m); c.line_to(q*15,oy+10+4*m); c.close_path(); c.set_source_rgb(1,1,1); c.fill()
    else:
        k=8 if face in('smug','angry') else -6
        c.new_path(); c.move_to(-28,oy-k*.3); c.curve_to(-12,oy+k,12,oy+k,28,oy-k*.3); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        for q in(-1,1): c.new_path(); c.move_to(q*10,oy+k*.4); c.line_to(q*22,oy+k*.2); c.line_to(q*16,oy+20); c.close_path(); fs(c,(1,1,1),4)
    if sick>.5:
        for i in range(3): ell(c,-60+i*58,hy-60+((t*70+i*40)%90),8,13); fs(c,(.6,.85,1),4)
    if arms=='face': hands()
    c.restore()
def bat(c,x,y,s,t,sick=0,flap=14):
    c.save(); c.translate(x,y); c.scale(s,s); col=mix(hx('3b2a5c'),hx('7fa34a'),sick); f=sin(t*flap)
    for sd in(-1,1):
        c.save(); c.scale(sd,1); c.new_path(); c.move_to(40,-10); c.curve_to(110,-90-60*f,190,-110-90*f,260,-60-110*f); c.curve_to(236,-20-60*f,226,10-50*f,222,40-50*f); c.curve_to(196,8-30*f,170,10-20*f,152,44-20*f); c.curve_to(126,14,96,18,76,50); c.curve_to(60,30,50,26,40,30); c.close_path(); fs(c,mix(col,INK,.25),9)
        c.new_path(); c.move_to(18,-52); c.line_to(50,-116); c.line_to(66,-34); c.close_path(); fs(c,col,8); c.restore()
    ell(c,0,0,76,72); fs(c,col,10)
    for sd in(-1,1):
        if sick>.5:
            c.new_path(); c.set_source_rgb(1,1,1)
            for i in range(30): a=i*.5+t*6; c.line_to(sd*28+cos(a)*i*.75,-12+sin(a)*i*.75)
            c.set_line_width(5); c.stroke()
        else: ell(c,sd*28,-12,18,18); fs(c,(1,.95,.9),6); ell(c,sd*28,-12,7,8); c.set_source_rgb(*hx('ff3b4e')); c.fill()
    c.new_path(); c.arc(0,34 if sick<.5 else 50,20,.15*pi if sick<.5 else 1.15*pi,.85*pi if sick<.5 else 1.85*pi); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    for q in(-1,1): c.new_path(); c.move_to(q*6,46 if sick<.5 else 32); c.line_to(q*17,44 if sick<.5 else 34); c.line_to(q*12,62 if sick<.5 else 52); c.close_path(); c.set_source_rgb(1,1,1); c.fill()
    c.restore()
# ---------------------------------------------------------------- GRANDMA
GR=dict(skin=hx('f3c4a0'),hair=hx('e9e7f2'),hair2=hx('bdb9d2'),card=hx('ff7fa6'),card2=hx('d8527e'),dress=hx('2aa39a'),dress2=hx('1c7770'),stock=hx('cfa98a'),slip=hx('7a5ad6'),bag=hx('8a4b2a'))
def garlic(c,x,y,s,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    c.new_path(); c.move_to(-8,-58); c.curve_to(-12,-30,-54,-26,-54,12); c.curve_to(-54,46,-20,50,0,48); c.curve_to(20,50,54,46,54,12); c.curve_to(54,-26,12,-30,8,-58); c.close_path(); fs(c,hx('f7f1e6'),8)
    for q in(-1,1): c.move_to(q*3,-36); c.curve_to(q*26,-16,q*28,22,q*10,46); c.set_source_rgb(*hx('b9a7c6')); c.set_line_width(6); c.stroke()
    c.restore()
def broom(c,x,y,rot,s=1):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); limb(c,[(0,-430),(0,-200),(0,-40)],18,hx('9a6a3c'),lw=7)
    c.new_path(); c.move_to(-26,-52); c.line_to(26,-52); c.line_to(66,46); c.line_to(-66,46); c.close_path(); fs(c,hx('f0c35a'),9)
    for q in(-36,-12,12,36): c.move_to(q*.45,-40); c.line_to(q,42); c.set_source_rgb(*hx('b5852c')); c.set_line_width(5); c.stroke()
    c.restore()
def grandma(c,x,y,s,t,mouth=0,arms='bag',eyes='open',look=0,glasses='head',brow=0,tilt=0,sweep=0,flip=1):
    """origin = floor centre, about 600*s tall"""
    p=GR; c.save(); c.translate(x,y); c.scale(s*flip,s); b=sin(t*2.2)*4
    for sd in(-1,1): limb(c,[(sd*36,-130),(sd*38,-70),(sd*38,-30)],34,p['stock'],lw=8); ell(c,sd*46,-14,42,20); fs(c,p['slip'],8); ell(c,sd*60,-26,11,9); fs(c,(1,1,1),4)
    curve(c,[(-122,-96),(-104,-250),(-66,-336),(0,-352),(66,-336),(104,-250),(122,-96),(0,-78)]); fs(c,p['dress'],10)
    for i,(a,d) in enumerate(((-70,-130),(-20,-112),(34,-128),(80,-124),(-46,-176),(8,-164),(58,-180))):
        for k in range(5): ell(c,a+cos(k*1.257)*9,d+sin(k*1.257)*9,6,6); c.set_source_rgb(1,.9,.55); c.fill()
        ell(c,a,d,5,5); c.set_source_rgb(*p['card2']); c.fill()
    for sd in(-1,1): curve(c,[(sd*10,-344),(sd*72,-334),(sd*112,-240),(sd*118,-176),(sd*60,-168),(sd*26,-240)]); fs(c,p['card'],9)
    for i in range(7): ell(c,-42+i*14,-340+16*sin(pi*i/6)+6,8,8); fs(c,(1,1,1),4)
    R={'bag':((126,-250),(112,-196)),'hip':((150,-262),(96,-206)),'phone':((140,-270),(150,-372)),'point':((140,-290),(226,-322)),'broom':((130,-250),(60+sweep*30,-250)),'call':((150,-290),(96,-410)),'up':((150,-310),(160,-420))}[arms]
    L=((-126,-250),(-112,-196)) if arms!='broom' else ((-100,-230),(40+sweep*30,-200))
    if arms in('bag','point','hip'):
        c.save(); c.translate(-112,-120); c.rotate(.05*sin(t*2)); c.new_path(); c.arc(0,-30,36,pi,2*pi); c.set_source_rgb(*INK); c.set_line_width(22); c.stroke_preserve(); c.set_source_rgb(*p['bag']); c.set_line_width(9); c.stroke(); curve(c,[(-58,-26),(58,-26),(66,46),(-66,46)]); fs(c,p['bag'],9); ell(c,0,-10,11,11); fs(c,hx('ffc93c'),5); c.restore()
    def arm(sd,A): limb(c,[(sd*70,-316),A[0],A[1]],42,p['card'],lw=8); ell(c,A[1][0],A[1][1],21,20); fs(c,p['skin'],8)
    if arms=='broom': broom(c,80+sweep*90,-10,-.1+sweep*.28,1.0)
    arm(-1,L)
    if arms=='phone':
        c.save(); c.translate(152,-420); c.rotate(.1); c.rectangle(-32,-56,64,112); fs(c,hx('20202a'),8); c.rectangle(-24,-46,48,86); c.set_source_rgb(.55,.92,1); c.fill(); c.restore(); glow(c,152,-420,150,(.5,.9,1),.45)
    if arms!='call': arm(1,R)
    # head
    c.translate(0,-350); c.rotate(tilt+.02*sin(t*2)); hy=-76+b
    ell(c,0,hy-112,50,44); fs(c,p['hair'],9)
    curve(c,[(-106,hy+18),(-112,hy-48),(-64,hy-104),(0,hy-112),(64,hy-104),(112,hy-48),(106,hy+18),(0,hy+60)]); fs(c,p['hair'],9)
    ell(c,0,hy+6,88,84); fs(c,p['skin'],9)
    curve(c,[(-90,hy-12),(-86,hy-66),(-30,hy-100),(0,hy-106),(30,hy-100),(86,hy-66),(90,hy-12),(56,hy-46),(0,hy-44),(-56,hy-46)]); fs(c,p['hair'],8)
    for q in(-1,1): c.new_path(); c.arc(0,hy-112,26,q*.4+1,q*.4+3.2); c.set_source_rgb(*p['hair2']); c.set_line_width(6); c.stroke()
    def specs(yy):
        for sd in(-1,1): ell(c,sd*36,yy,30,26); c.set_source_rgba(.75,.95,1,.55); c.fill_preserve(); c.set_source_rgb(*hx('c22f4f')); c.set_line_width(9); c.stroke()
        c.move_to(-8,yy-4); c.line_to(8,yy-4); c.stroke()
    for sd in(-1,1):
        ex,ey=sd*34,hy+6
        if eyes=='squint': c.move_to(ex-18,ey-2); c.line_to(ex+18,ey+2*sd); c.set_source_rgb(*INK); c.set_line_width(9); c.stroke(); c.move_to(ex-14,ey+14); c.line_to(ex+14,ey+14); c.set_line_width(4); c.stroke()
        elif eyes=='happy': c.new_path(); c.arc(ex,ey+8,16,1.1*pi,1.9*pi); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
        else:
            ell(c,ex,ey,15,17); fs(c,(1,1,1),6); ell(c,ex+look*6,ey+1,8,9); c.set_source_rgb(*INK); c.fill()
            c.rectangle(ex-20,ey-22,40,12); c.set_source_rgb(*p['skin']); c.fill(); c.move_to(ex-17,ey-9); c.line_to(ex+17,ey-9); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.move_to(ex-sd*18,ey-28+10*brow); c.line_to(ex+sd*18,ey-32-4*brow); c.set_source_rgb(*p['hair2']); c.set_line_width(9); c.stroke()
        ell(c,sd*58,hy+36,17,11); c.set_source_rgba(1,.45,.5,.5); c.fill()
    c.move_to(-4,hy+20); c.curve_to(10,hy+30,2,hy+36,-8,hy+34); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    if mouth>.08: ell(c,0,hy+58,17,4+12*mouth); fs(c,(.45,.08,.12),6)
    elif eyes=='happy': c.new_path(); c.arc(0,hy+44,20,.15*pi,.85*pi); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    else: c.move_to(-16,hy+58); c.line_to(16,hy+56); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    specs(hy-74 if glasses=='head' else hy+6)
    if arms=='call':
        c.translate(0,350-0); arm(1,R); c.save(); c.translate(100,-424); c.rotate(-.12); c.rectangle(-20,-46,40,92); fs(c,hx('20202a'),7); c.restore()
    c.restore()
# ---------------------------------------------------------------- castle
def moonwin(c,x,y,w,h,t,light=1,moon=False):
    def arch(): c.new_path(); c.move_to(x-w/2,y+h/2); c.line_to(x-w/2,y-h*.15); c.curve_to(x-w/2,y-h*.4,x-w*.15,y-h*.5,x,y-h*.58); c.curve_to(x+w*.15,y-h*.5,x+w/2,y-h*.4,x+w/2,y-h*.15); c.line_to(x+w/2,y+h/2); c.close_path()
    arch(); g=cairo.LinearGradient(0,y-h/2,0,y+h/2); g.add_color_stop_rgb(0,*mix((.02,.03,.08),(.10,.16,.42),light)); g.add_color_stop_rgb(1,*mix((.04,.05,.1),(.35,.40,.72),light)); c.set_source(g); c.fill_preserve(); c.save(); c.clip()
    if moon: glow(c,x+w*.1,y-h*.14,w*.9,(1,.95,.7),.6*light); ell(c,x+w*.1,y-h*.14,w*.27,w*.27); c.set_source_rgb(*mix((.2,.2,.25),(1,.96,.8),light)); c.fill()
    for i in range(3): ell(c,x-w/2+((i*w*.5+t*14)%(w*1.5))-20,y+h*.28+i*12,w*.3,h*.05); c.set_source_rgba(.75,.8,1,.25*light); c.fill()
    c.restore(); c.move_to(x,y-h*.55); c.line_to(x,y+h/2); c.move_to(x-w/2,y+h*.02); c.line_to(x+w/2,y+h*.02); c.set_source_rgb(*INK); c.set_line_width(10); c.stroke(); arch(); c.set_source_rgb(*mix(INK,(.36,.34,.50),light)); c.set_line_width(30); c.stroke_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
def castle(c,t,cam=0,light=1.,tint=(1,.55,.2),floor=1420,carpet=True):
    a=mix((.03,.03,.07),(.13,.13,.27),light); b=mix((.02,.02,.05),(.27,.25,.44),light)
    g=cairo.LinearGradient(0,0,0,floor); g.add_color_stop_rgb(0,*a); g.add_color_stop_rgb(1,*b); c.set_source(g); c.paint()
    random.seed(7); c.set_line_width(6)
    for r in range(0,15):
        for k in range(-1,8):
            x=k*190+(95 if r%2 else 0)-(cam%190); q=((k+int(cam//190))*7+r*13)%5
            if q<2: c.rectangle(x+6,r*96+6,178,84); c.set_source_rgba(.7,.68,1,(.05+.04*q)*light); c.fill()
            c.move_to(x,r*96); c.line_to(x,r*96+96)
        c.move_to(0,r*96); c.line_to(W,r*96)
    c.set_source_rgba(*INK,.38); c.stroke()
    for i in range(-1,4):
        j=i+int(cam//720); x=i*720+360-(cam%720)
        moonwin(c,x,700,250,620,t,light,moon=j%2==0)
        for q in(-1,1):
            X=x+q*360 if q>0 else None
            if X is None: continue
            f=1+.12*sin(t*17+j*3)+.08*sin(t*29+j); glow(c,X,820,300*f,tint,.45*light); c.move_to(X,960); c.line_to(X,870); c.set_source_rgb(*INK); c.set_line_width(34); c.stroke(); c.move_to(X,955); c.line_to(X,872); c.set_source_rgb(*hx('8a6a3c')); c.set_line_width(18); c.stroke()
            if light>.15:
                curve(c,[(X,870-100*f),(X+30,820),(X,862),(X-30,820)]); c.set_source_rgb(1,.6,.18); c.fill(); curve(c,[(X,870-60*f),(X+14,836),(X,858),(X-14,836)]); c.set_source_rgb(1,.93,.6); c.fill()
    g=cairo.LinearGradient(0,floor,0,H); g.add_color_stop_rgb(0,*mix((.05,.05,.09),(.34,.32,.48),light)); g.add_color_stop_rgb(1,*mix((.02,.02,.04),(.09,.08,.15),light)); c.rectangle(0,floor,W,H-floor); c.set_source(g); c.fill()
    if carpet:
        c.new_path(); c.move_to(0,floor+90); c.line_to(W,floor+90); c.line_to(W,floor+390); c.line_to(0,floor+390); c.close_path(); c.set_source_rgb(*mix((.06,.02,.04),(.55,.08,.16),light)); c.fill()
        for yy in(floor+104,floor+376): c.move_to(0,yy); c.line_to(W,yy); c.set_source_rgb(*mix((.1,.08,.04),(.95,.72,.25),light)); c.set_line_width(9); c.stroke()
    c.set_source_rgb(*INK); c.set_line_width(9); c.move_to(0,floor); c.line_to(W,floor); c.stroke()
# ---------------------------------------------------------------- LITTLE BROTHER (always on his phone)
BRO=dict(skin=hx('f6c79b'),hair=hx('a5502a'),hair2=hx('7c3719'),shirt=hx('7b5cff'),shirt2=hx('5a3fd0'),stripe=hx('c9f24b'),shorts=hx('2d3350'),sock=(1,1,1),shoe=hx('ff5a4d'),phone=hx('20202a'))
def bread(c,x,y,s,rot=0):
    """garlic bread slice"""
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    curve(c,[(-58,-20),(-40,-50),(0,-56),(40,-50),(58,-20),(48,38),(0,46),(-48,38)]); fs(c,hx('c98235'),8)
    curve(c,[(-42,-16),(-28,-36),(0,-40),(28,-36),(42,-16),(34,26),(0,32),(-34,26)]); c.set_source_rgb(*hx('ffe39a')); c.fill()
    for i in range(7): ell(c,-26+(i*19)%56,-22+(i*13)%44,5,3.5,i); c.set_source_rgb(*hx('4f9a3a')); c.fill()
    c.restore()
def brother(c,x,y,s,t,mouth=0,arms='phone',eyes='phone',look=0,brow=0,tilt=0,flip=1):
    """origin = floor centre, about 540*s tall"""
    p=BRO; c.save(); c.translate(x,y); c.scale(s*flip,s); b=sin(t*2.4)*3
    for sd in(-1,1):
        limb(c,[(sd*34,-140),(sd*36,-80),(sd*36,-24)],28,p['skin'],lw=8); c.rectangle(sd*36-16,-50,32,24); fs(c,p['sock'],6)
        curve(c,[(sd*10,0),(sd*10,-26),(sd*36,-34),(sd*70,-20),(sd*76,0)]); fs(c,p['shoe'],8)
    curve(c,[(-74,-104),(-70,-196),(0,-204),(70,-196),(74,-104),(40,-92),(0,-120),(-40,-92)]); fs(c,p['shorts'],9)
    def shirt(): curve(c,[(-82,-158),(-84,-270),(-44,-318),(0,-322),(44,-318),(84,-270),(82,-158),(0,-144)])
    shirt(); fs(c,p['shirt'],10); c.save(); shirt(); c.clip(); c.rectangle(-100,-246,200,30); c.set_source_rgb(*p['stripe']); c.fill(); c.restore(); shirt(); c.set_source_rgb(*INK); c.set_line_width(10); c.stroke()
    def arm(sd,m,e):
        limb(c,[(sd*62,-290),m,e],28,p['skin'],lw=8); limb(c,[(sd*62,-290),((sd*62+m[0])/2,(-290+m[1])/2)],42,p['shirt2'],lw=8); ell(c,e[0],e[1],20,19); fs(c,p['skin'],8)
    def phone(px,py,r=0,w=54,h=92):
        c.save(); c.translate(px,py); c.rotate(r); c.rectangle(-w/2,-h/2,w,h); fs(c,p['phone'],8); ell(c,-w*.2,-h*.3,6,6); c.set_source_rgb(.5,.6,.8); c.fill(); c.restore()
    c.save(); c.translate(0,-326); c.rotate(tilt+(.05 if eyes=='phone' else 0)); hy=-66+b
    for sd in(-1,1): ell(c,sd*88,hy+8,17,22); fs(c,p['skin'],8)
    ell(c,0,hy,90,84); fs(c,p['skin'],9)
    if eyes=='phone': glow(c,0,hy+70,150,(.5,.85,1),.40)
    curve(c,[(-98,hy-4),(-104,hy-62),(-72,hy-96),(-58,hy-132),(-22,hy-108),(8,hy-146),(34,hy-108),(76,hy-122),(82,hy-80),(108,hy-54),(98,hy-4),(72,hy-44),(44,hy-30),(18,hy-52),(-12,hy-30),(-44,hy-50),(-76,hy-32)]); fs(c,p['hair'],9)
    for sd in(-1,1):
        ex,ey=sd*35,hy+4
        ell(c,ex,ey,22,23); fs(c,(1,1,1),7)
        if eyes=='phone': ell(c,ex,ey+10,9,9); c.set_source_rgb(*INK); c.fill(); lid=-4
        else: ell(c,ex+look*9,ey+(0 if eyes=='open' else 2),10,11); c.set_source_rgb(*INK); c.fill(); lid=None if eyes=='open' else -8
        if lid is not None: 
            c.save(); ell(c,ex,ey,22,23); c.clip(); c.rectangle(ex-30,ey-40,60,40+lid); c.set_source_rgb(*mix(p['skin'],INK,.12)); c.fill(); c.restore(); c.move_to(ex-21,ey+lid); c.line_to(ex+21,ey+lid); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        c.move_to(ex-sd*18,ey-34+12*brow); c.line_to(ex+sd*18,ey-38-2*brow); c.set_source_rgb(*p['hair2']); c.set_line_width(9); c.stroke()
        for q in((54,30),(66,24),(62,38)): ell(c,sd*q[0],hy+q[1],3.5,3.5); c.set_source_rgb(*hx('c8824e')); c.fill()
    c.move_to(-5,hy+24); c.line_to(6,hy+25); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    if mouth>.08: ell(c,0,hy+50,18,4+13*mouth); fs(c,(.45,.08,.12),6)
    elif eyes=='open' and brow<=0: c.new_path(); c.arc(0,hy+40,20,.1*pi,.9*pi); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    else: c.move_to(-16,hy+50); c.line_to(16,hy+47); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    c.restore()
    if arms=='phone': arm(-1,(-112,-220),(-26,-226)); arm(1,(112,-220),(26,-226)); phone(0,-252)
    elif arms=='film': arm(-1,(-112,-226),(-92,-160)); arm(1,(136,-300),(150,-372)); phone(154,-412,.05)
    elif arms=='hand': arm(-1,(-112,-226),(-40,-236)); phone(-34,-262); arm(1,(128,-262),(196,-290)); 
    elif arms=='hip': arm(-1,(-130,-236),(-84,-180)); arm(1,(130,-236),(84,-180))
    c.restore()
