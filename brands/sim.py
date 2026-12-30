"""String battle: each ball owns strings tied to the ring. Bouncing adds strings, rivals cut them. 0 strings = out."""
import math, random, numpy as np
R=455.0; BR=54.0; HZ=120
def run(seed, n=3, start=60, add0=30, maxs=220, speed=950, T=80, rec=False, cr=.5, dens=.014, sd=0, add2=5, shrink=.68, ramp=.45):
    rng=random.Random(seed)
    a0=rng.uniform(0,6.283)
    pos=np.array([[math.cos(a0+i*2*math.pi/n)*230,math.sin(a0+i*2*math.pi/n)*230] for i in range(n)])
    vel=np.array([[math.cos(q),math.sin(q)] for q in [rng.uniform(0,6.283) for _ in range(n)]])*speed
    st=[np.linspace(-.8,.8,start)+a0+i*2*math.pi/n for i in range(n)]
    alive=[True]*n; ev=[]; hist=[]; frames=[]; outs=[]; t=0; k=0; end=None; R0=R; Rt=R; f0=None
    while t<T:
        t+=1/HZ; k+=1
        if sd and f0: Rt=R0*(1-(1-shrink)*min(1,(t-f0)/7))
        dead=bool(sd and f0 and t>f0+sd)
        sp=speed*(1+min(t,60)/60*.45) if not sd else speed*(1+t*ramp/10+(.25 if dead else 0))
        for i in range(n):
            if not alive[i]: continue
            pos[i]+=vel[i]/HZ
            d=math.hypot(*pos[i])
            if d>Rt-BR:
                nr=pos[i]/d; pos[i]=nr*(Rt-BR); vn=vel[i]@nr
                if vn>0:
                    vel[i]-=2*vn*nr
                    ang=math.atan2(vel[i][1],vel[i][0])+rng.uniform(-.38,.38)
                    v=np.array([math.cos(ang),math.sin(ang)])
                    if v@nr>-.25: v=v-(v@nr+.25)*nr; v/=math.hypot(*v)
                    vel[i]=v*sp
                    h=math.atan2(nr[1],nr[0]); m=max(3,int(rng.uniform(.6,1.5)*(add2 if sd and f0 else add0)*(1-min(t,60)/60*.45)))
                    if end is None and not dead:
                        st[i]=np.concatenate([st[i],h+np.linspace(-dens*m,dens*m,m)])[-maxs:]
                        ev.append((t,'hit',i,m,h))
        al=[i for i in range(n) if alive[i]]
        for x in range(len(al)):
            for y in range(x+1,len(al)):
                i,j=al[x],al[y]; d=pos[j]-pos[i]; q=math.hypot(*d)
                if q<2*BR:
                    u=d/(q+1e-9); o=(2*BR-q)/2; pos[i]-=u*o; pos[j]+=u*o
                    rv=(vel[j]-vel[i])@u
                    if rv<0:
                        vel[i]+=rv*u; vel[j]-=rv*u; ev.append((t,'clash',i,j,0))
        for i in al:
            vel[i]*=sp/(math.hypot(*vel[i])+1e-9)
        for i in al:
            if len(st[i])==0: continue
            E=np.stack([np.cos(st[i]),np.sin(st[i])],1)*Rt; D=E-pos[i]; L=(D**2).sum(1)+1e-9
            cut=np.zeros(len(E),bool)
            for j in al:
                if j==i: continue
                w=pos[j]-pos[i]; u=np.clip((D@w)/L,0,1)
                c=((D*u[:,None]-w)**2).sum(1)<(BR*cr)**2
                if c.any(): ev.append((t,'cut',i,j,[float(z) for z in st[i][c]]))
                cut|=c
            st[i]=st[i][~cut]
            if len(st[i])==0 and sum(alive)>1:
                alive[i]=False; outs.append((t,i)); f0=f0 or t; ev.append((t,'out',i,0,(float(pos[i][0]),float(pos[i][1]))))
                if sum(alive)==1: end=t
        if rec: frames.append((pos.copy(),[s.copy() for s in st],list(alive),Rt))
        if k%12==0: hist.append([len(s) for s in st])
        if t>45 and not end: break
        if end and (not rec or t>end+3): break
    return dict(outs=outs,end=end,win=alive.index(True) if end else None,ev=ev,hist=np.array(hist),frames=frames,sd=(f0+sd) if sd and f0 else None)
