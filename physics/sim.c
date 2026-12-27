#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MAXB 1400
#define FPS 30
#define SUB 8
#define CX 540.0f
#define CY 1010.0f
#define R 440.0f
#define HW 105.0f       /* plate half width */
#define REST (R+30.0f)  /* plate face distance from CY at rest */
#define SWEEP 0.16f
#define HOLD 0.12f
#define RETR 0.45f
#define WIND 0.35f
typedef struct{int n;float x[MAXB],y[MAXB],vx[MAXB],vy[MAXB],r[MAXB];int c[MAXB];int nid;} S;
S st,bk;
float frand(){return rand()/(float)RAND_MAX;}
float slams[64];int ns=0;
int MODE=0; /* 0 classic, 1 hunter (swivels to aim), 2 spin (rotates, speeding up), 3 cross (two crushers, 4 sides) */
float slamA[64]; int sidx[64];
float spinA(float t){return 0.55f*t+0.045f*t*t;}
/* plate face offset from CY (top face at CY-off) at time t */
float plate_w(float t,int which){float off=REST;
  for(int k=0;k<ns;k++){if(which>=0&&sidx[k]!=which)continue;float tc=slams[k];
    if(t>=tc-SWEEP-WIND&&t<tc-SWEEP){float u=(t-(tc-SWEEP-WIND))/WIND;off=REST+40*sinf(u*1.5708f);} 
    else if(t>=tc-SWEEP&&t<tc){float u=(t-(tc-SWEEP))/SWEEP;off=(REST+40)-(REST+40)*u*u;}
    else if(t>=tc&&t<tc+HOLD){off=0;}
    else if(t>=tc+HOLD&&t<tc+HOLD+RETR){float u=(t-tc-HOLD)/RETR;off=REST*(1-(1-u)*(1-u));}}
  return off;}
float plate(float t){return plate_w(t,MODE==3?0:-1);}
float plate2(float t){return MODE==3?plate_w(t,1):REST;}
/* angle of the main crusher's axis normal at time t */
float angA(float t){
 if(MODE==2) return spinA(t);
 if(MODE!=1) return 0;
 float pa=0,pt=0.3f-HOLD-0.1f;
 for(int k=0;k<ns;k++){float t0=pt+HOLD+0.1f,t1=slams[k]-SWEEP-0.03f; if(t1<t0+0.08f)t0=t1-0.08f;
   if(t<t0)return pa; if(t<t1){float u=(t-t0)/(t1-t0);u=u*u*(3-2*u);return pa+(slamA[k]-pa)*u;}
   pa=slamA[k];pt=slams[k];}
 return pa;}
float fireA(int k){if(MODE==1)return slamA[k]; if(MODE==2)return spinA(slams[k]); if(MODE==3)return sidx[k]?1.5707963f:0; return 0;}
void pcol(float*X,float*Y,float*VX,float*VY,float rr,float th,float off){
 if(off>=R)return; float c=cosf(th),sn=sinf(th),dx=*X-CX,dy=*Y-CY;
 float u=dx*c+dy*sn,w=-dx*sn+dy*c; if(fabsf(u)>=HW+rr)return;
 float vu=*VX*c+*VY*sn,vw=-*VX*sn+*VY*c,top=-off,bot=off;
 if(off<3){float sg=u>0?1:-1;u=sg*(HW+rr);if(vu*sg<0)vu=-vu;}
 else if(fabsf(u)<HW){ if(w-rr<top){w=top+rr;if(vw<300)vw=300;} if(w+rr>bot){w=bot-rr;if(vw>-300)vw=-300;} }
 else if(w<top||w>bot){float sg=u>0?1:-1;u=sg*(HW+rr);if(vu*sg<0)vu=-vu;}
 *X=CX+u*c-w*sn;*Y=CY+u*sn+w*c;*VX=vu*c-vw*sn;*VY=vu*sn+vw*c;}
#define GS 40
#define GN 30
int head[GN*GN],nxt[MAXB];
void step(S*s,float t,int useplate){float dt=1.0f/FPS/SUB;
 for(int sb=0;sb<SUB;sb++){float tt=t+sb*dt;float off=useplate?plate(tt):REST,off2=useplate?plate2(tt):REST,th=angA(tt);
  for(int i=0;i<s->n;i++){s->x[i]+=s->vx[i]*dt;s->y[i]+=s->vy[i]*dt;}
  for(int k=0;k<GN*GN;k++)head[k]=-1;
  for(int i=0;i<s->n;i++){int gx=(int)((s->x[i]-80)/GS),gy=(int)((s->y[i]-550)/GS);if(gx<0)gx=0;if(gy<0)gy=0;if(gx>=GN)gx=GN-1;if(gy>=GN)gy=GN-1;nxt[i]=head[gy*GN+gx];head[gy*GN+gx]=i;}
  for(int i=0;i<s->n;i++){int gx=(int)((s->x[i]-80)/GS),gy=(int)((s->y[i]-550)/GS);
   for(int oy=-1;oy<=1;oy++)for(int ox=-1;ox<=1;ox++){int ax=gx+ox,ay=gy+oy;if(ax<0||ay<0||ax>=GN||ay>=GN)continue;
    for(int j=head[ay*GN+ax];j>=0;j=nxt[j]){if(j<=i)continue;float dx=s->x[j]-s->x[i],dy=s->y[j]-s->y[i],d2=dx*dx+dy*dy,rr=s->r[i]+s->r[j];
     if(d2<rr*rr&&d2>1e-6f){float d=sqrtf(d2),nx=dx/d,ny=dy/d,ov=rr-d;float mi=s->r[i]*s->r[i],mj=s->r[j]*s->r[j],wi=mj/(mi+mj),wj=mi/(mi+mj);
      s->x[i]-=nx*ov*wi;s->y[i]-=ny*ov*wi;s->x[j]+=nx*ov*wj;s->y[j]+=ny*ov*wj;
      float rv=(s->vx[j]-s->vx[i])*nx+(s->vy[j]-s->vy[i])*ny;if(rv<0){float J=2*rv/(mi+mj);s->vx[i]+=J*mj*nx;s->vy[i]+=J*mj*ny;s->vx[j]-=J*mi*nx;s->vy[j]-=J*mi*ny;}}}}}
  for(int i=0;i<s->n;i++){float dx=s->x[i]-CX,dy=s->y[i]-CY,d=sqrtf(dx*dx+dy*dy),rr=s->r[i];
   if(d>R-rr){float nx=dx/d,ny=dy/d;s->x[i]=CX+nx*(R-rr);s->y[i]=CY+ny*(R-rr);float vn=s->vx[i]*nx+s->vy[i]*ny;if(vn>0){s->vx[i]-=2*vn*nx;s->vy[i]-=2*vn*ny;float a=(frand()-.5f)*0.25f,ca=cosf(a),sa=sinf(a),ox=s->vx[i];s->vx[i]=ox*ca-s->vy[i]*sa;s->vy[i]=ox*sa+s->vy[i]*ca;}}
   if(useplate){pcol(&s->x[i],&s->y[i],&s->vx[i],&s->vy[i],rr,th,off); if(MODE==3)pcol(&s->x[i],&s->y[i],&s->vx[i],&s->vy[i],rr,1.5707963f,off2);}}
 }
 for(int i=0;i<s->n;i++){float sp=sqrtf(s->vx[i]*s->vx[i]+s->vy[i]*s->vy[i]);float tg=s->n<4?820:720;if(sp>1){float k=1+(tg/sp-1)*0.06f;s->vx[i]*=k;s->vy[i]*=k;} if(s->n<4&&fabsf(s->vx[i])<0.55f*sp){s->vx[i]*=1.04f;s->vy[i]*=0.985f;}}
}
float lu(S*s,int i,float th){return (s->x[i]-CX)*cosf(th)+(s->y[i]-CY)*sinf(th);}
float lw(S*s,int i,float th){return -(s->x[i]-CX)*sinf(th)+(s->y[i]-CY)*cosf(th);}
int inband(S*s,int i,float th){return fabsf(lu(s,i,th))<HW-s->r[i]*0.3f;}
int crush(S*s,int pieces_target,float th){ /* split in-band balls */ float c=cosf(th),sn=sinf(th);int idx[MAXB],m=0;for(int i=0;i<s->n;i++)if(inband(s,i,th))idx[m++]=i;
 if(!m)return 0; int need=pieces_target; int per=2; while(m*(per-1)<need&&per<12)per++;
 int made=0;
 for(int q=0;q<m;q++){int i=idx[q];float r0=s->r[i];float r1=r0/sqrtf((float)per);if(r1<7.5f)r1=7.5f;float y0=lw(s,i,th);
  for(int p=0;p<per;p++){int k=(p==0)?i:s->n; if(p>0){if(s->n>=MAXB)break;s->n++;s->c[k]=s->nid++;made++;}
   float sgn=(p%2)?1:-1; float spread=fminf(40+per*6.0f,260); float ww=y0+(frand()-.5f)*2*spread*0.8f; float uu=sgn*(HW+r1+2+frand()*spread);
   {float dd=sqrtf(uu*uu+ww*ww);if(dd>R-r1-2){uu=uu/dd*(R-r1-2);ww=ww/dd*(R-r1-2);} if(fabsf(uu)<HW+r1+1)uu=sgn*(HW+r1+1);}
   s->x[k]=CX+uu*c-ww*sn;s->y[k]=CY+uu*sn+ww*c;s->r[k]=r1;float a=(frand()-.5f)*1.2f;float vu=sgn*800*cosf(a),vw=800*sinf(a);s->vx[k]=vu*c-vw*sn;s->vy[k]=vu*sn+vw*c;}}
 return made;}
FILE*ff,*fe; int frame=0;
void out(S*s,float t,int flag){float off=plate(t),ang=angA(t),off2=plate2(t);fwrite(&s->n,4,1,ff);fwrite(&off,4,1,ff);fwrite(&ang,4,1,ff);fwrite(&off2,4,1,ff);for(int i=0;i<s->n;i++){float c=(float)s->c[i];fwrite(&s->x[i],4,1,ff);fwrite(&s->y[i],4,1,ff);fwrite(&s->r[i],4,1,ff);fwrite(&c,4,1,ff);}fprintf(fe,"%d %d %.1f %d\n",frame,s->n,fminf(off,off2),flag);}
void run_to(float tend,int crushAt,int target){ int bf=(int)lroundf(tend*FPS);
 while(frame<bf){float t=frame/(float)FPS;step(&st,t,1);int flag=0;
  if(crushAt&&frame+1==bf){int made=crush(&st,target,fireA(ns-1));flag=made>0?1+made:-1;}
  out(&st,(frame+1)/(float)FPS,flag);frame++;}}
int main(int argc,char**argv){srand(argc>1?atoi(argv[1]):5);MODE=argc>2?atoi(argv[2]):0;ff=fopen("frames.bin","wb");fe=fopen("events.txt","w");
 st.n=1;st.x[0]=CX-150;st.y[0]=CY+60;st.vx[0]=620;st.vy[0]=-560;st.r[0]=44;st.c[0]=0;st.nid=1;
 float last=0.2f; int k=0; float THIT=4.5f,TEND=17.0f;
 while(1){ float tmin=last+(k<4?0.95f:0.0f)+ (k>=4? (k<7?0.95f:0.62f):0) ; float tmax=tmin+(k<4?1.6f:0.7f);
  if(k>=4){ /* gap shrinks */ }
  float t0=frame/(float)FPS; memcpy(&bk,&st,sizeof(S)); int f0=frame;
  float best=-1e9,bt=tmin,ba=0; int bi=0; float pa=ns?slamA[ns-1]:0;
  float tt=t0; S*s=&st;
  while(tt<tmax-1e-4f){step(s,tt,0);tt+=1.0f/FPS;
   if(tt>=tmin-1e-4f){
    int NA=(MODE==1)?72:(MODE==3?2:1);
    for(int ai=0;ai<NA;ai++){float th= MODE==1? ai*3.14159265f/72 : MODE==2? spinA(tt) : MODE==3? ai*1.5707963f : 0;
     if(MODE==1){while(th-pa>1.5707963f)th-=3.14159265f;while(th-pa<-1.5707963f)th+=3.14159265f;}
     float sc;
     if(k<3){ float u=fabsf(lu(s,0,th)),d=u-HW-s->r[0],w=fabsf(lw(s,0,th)); sc=(d>3&&d<48&&w<230)? 100-d-w*0.1f:-1e6;}
     else if(k==3){ float u=fabsf(lu(s,0,th)); sc=(u<HW-s->r[0]*0.5f)?200-u:-1e6;}
     else { int m=0;for(int i=0;i<s->n;i++)if(inband(s,i,th))m++; float desired=powf(1000.f,(tt-THIT)/(TEND-THIT)); if(desired<2)desired=2;
      int want=(int)desired-s->n; if(want<1)want=1; sc= m>0? -fabsf(m-want*0.6f)+m*0.01f : -1e6; }
     if(MODE==1&&sc>-1e5) sc-=fabsf(th-pa)*0.5f; /* hunter: prefer to swivel less, but it still swings to follow */
     if(MODE==3&&sc>-1e5&&ns&&ai==sidx[ns-1]&&k<6) sc-=30; /* cross: alternate early so both crushers are seen */
     if(sc>best){best=sc;bt=tt;ba=th;bi=ai;}}}}
  memcpy(&st,&bk,sizeof(S)); frame=f0;
  if(best<-1e5){ fprintf(stderr,"fail k=%d tmin=%.2f x=%.0f y=%.0f vx=%.0f vy=%.0f\n",k,tmin,st.x[0],st.y[0],st.vx[0],st.vy[0]); last+=0.35f; continue; }
  slamA[ns]=ba; sidx[ns]=(MODE==3)?bi:0; slams[ns++]=bt;
  int target=0; if(k>=4){float desired=powf(1000.f,(bt-THIT)/(TEND-THIT)); target=(int)desired-st.n; if(target<1)target=1; if(bt>=TEND-0.3f) target=1000-st.n+5; }
  if(k==3) target=1;
  if(k<3){ run_to(bt,0,0);} else run_to(bt,1,target);
  fprintf(stderr,"slam %d t=%.2f n=%d\n",k,bt,st.n);
  last=bt; k++;
  if(st.n>=1000)break; if(k>60)break; }
 /* hold a moment after final crush */
 run_to(last+0.5f,0,0);
 fclose(ff);fclose(fe);
 FILE*v=fopen("final.bin","wb");fwrite(&st.n,4,1,v);for(int i=0;i<st.n;i++){float c=st.c[i];fwrite(&st.x[i],4,1,v);fwrite(&st.y[i],4,1,v);fwrite(&st.vx[i],4,1,v);fwrite(&st.vy[i],4,1,v);fwrite(&st.r[i],4,1,v);fwrite(&c,4,1,v);}fclose(v);
 printf("frames %d\n",frame);return 0;}
