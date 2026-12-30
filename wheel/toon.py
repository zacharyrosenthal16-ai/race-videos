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
