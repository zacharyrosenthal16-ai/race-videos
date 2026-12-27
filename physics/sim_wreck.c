/* Wrecking-ball mode: a heavy ball on a chain hangs from the top of the ring and swings across it.
   Same output format as sim.c (frames.bin: n, off, ang, off2, then x y r c per ball; events.txt; final.bin).
   ang = chain angle (0 = straight down), off = 0 on the frame the swing passes the bottom, else REST. */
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
#define REST (R+30.0f)
#define PX CX
#define PY (CY-R)
#define LEN 600.0f
#define AMP 0.6f
#define RB 80.0f
#define TSW 0.5f
#define PI 3.14159265f
typedef struct{int n;float x[MAXB],y[MAXB],vx[MAXB],vy[MAXB],r[MAXB];int c[MAXB],tag[MAXB];int nid;} S;
S st,bk;
float frand(){return rand()/(float)RAND_MAX;}
float slams[64];int hitk[64],perk[64],ns=0,nosplit=0,made_frame=0;
float phi_of(float t,float*dphi,int*sw,float*su){float ph=-AMP;*dphi=0;*sw=-1;*su=0;
 for(int k=0;k<ns;k++){float s=(k%2==0)?1:-1,t0=slams[k]-TSW/2;
  if(t<t0)break;
  if(t<t0+TSW){float u=(t-t0)/TSW;*dphi=s*AMP*PI/TSW*sinf(PI*u);*sw=k;*su=sinf(PI*u);return -s*AMP*cosf(PI*u);}
  ph=s*AMP;}
 return ph;}
float cand_phi(float t,float tc,int k,float*su){float s=(k%2==0)?1:-1,u=(t-(tc-TSW/2))/TSW;*su=0;
 if(u<=0)return -s*AMP; if(u>=1)return s*AMP; *su=sinf(PI*u); return -s*AMP*cosf(PI*u);}
#define GS 40
#define GN 30
int head[GN*GN],nxt[MAXB];
int splitlist[MAXB];float spnx[MAXB],spny[MAXB];
void step(S*s,float t){float dt=1.0f/FPS/SUB;
 for(int sb=0;sb<SUB;sb++){float tt=t+sb*dt;float dph,su;int sw;float ph=phi_of(tt,&dph,&sw,&su);
  float wx=PX+LEN*sinf(ph),wy=PY+LEN*cosf(ph),wvx=LEN*dph*cosf(ph),wvy=-LEN*dph*sinf(ph);
  for(int i=0;i<s->n;i++){s->x[i]+=s->vx[i]*dt;s->y[i]+=s->vy[i]*dt;}
  for(int k=0;k<GN*GN;k++)head[k]=-1;
  for(int i=0;i<s->n;i++){int gx=(int)((s->x[i]-80)/GS),gy=(int)((s->y[i]-550)/GS);if(gx<0)gx=0;if(gy<0)gy=0;if(gx>=GN)gx=GN-1;if(gy>=GN)gy=GN-1;nxt[i]=head[gy*GN+gx];head[gy*GN+gx]=i;}
  for(int i=0;i<s->n;i++){int gx=(int)((s->x[i]-80)/GS),gy=(int)((s->y[i]-550)/GS);
   for(int oy=-1;oy<=1;oy++)for(int ox=-1;ox<=1;ox++){int ax=gx+ox,ay=gy+oy;if(ax<0||ay<0||ax>=GN||ay>=GN)continue;
    for(int j=head[ay*GN+ax];j>=0;j=nxt[j]){if(j<=i)continue;float dx=s->x[j]-s->x[i],dy=s->y[j]-s->y[i],d2=dx*dx+dy*dy,rr=s->r[i]+s->r[j];
     if(d2<rr*rr&&d2>1e-6f){float d=sqrtf(d2),nx=dx/d,ny=dy/d,ov=rr-d;float mi=s->r[i]*s->r[i],mj=s->r[j]*s->r[j],wi=mj/(mi+mj),wj=mi/(mi+mj);
      s->x[i]-=nx*ov*wi;s->y[i]-=ny*ov*wi;s->x[j]+=nx*ov*wj;s->y[j]+=ny*ov*wj;
      float rv=(s->vx[j]-s->vx[i])*nx+(s->vy[j]-s->vy[i])*ny;if(rv<0){float J=2*rv/(mi+mj);s->vx[i]+=J*mj*nx;s->vy[i]+=J*mj*ny;s->vx[j]-=J*mi*nx;s->vy[j]-=J*mi*ny;}}}}}
  int nsp=0;
  for(int i=0;i<s->n;i++){float dx=s->x[i]-CX,dy=s->y[i]-CY,d=sqrtf(dx*dx+dy*dy),rr=s->r[i];
   if(d>R-rr){float nx=dx/d,ny=dy/d;s->x[i]=CX+nx*(R-rr);s->y[i]=CY+ny*(R-rr);float vn=s->vx[i]*nx+s->vy[i]*ny;if(vn>0){s->vx[i]-=2*vn*nx;s->vy[i]-=2*vn*ny;float a=(frand()-.5f)*0.25f,ca=cosf(a),sa=sinf(a),ox=s->vx[i];s->vx[i]=ox*ca-s->vy[i]*sa;s->vy[i]=ox*sa+s->vy[i]*ca;}}
   /* wrecking ball: infinite mass moving circle */
   dx=s->x[i]-wx;dy=s->y[i]-wy;d=sqrtf(dx*dx+dy*dy);
   if(d<RB+rr&&d>1e-4f){float nx=dx/d,ny=dy/d;s->x[i]=wx+nx*(RB+rr);s->y[i]=wy+ny*(RB+rr);
    float rel=(s->vx[i]-wvx)*nx+(s->vy[i]-wvy)*ny;if(rel<0){s->vx[i]-=2*rel*nx;s->vy[i]-=2*rel*ny;}
    if(!nosplit&&sw>=0&&hitk[sw]&&s->tag[i]!=sw&&su>0.3f){splitlist[nsp]=i;spnx[nsp]=nx;spny[nsp]=ny;nsp++;}}}
  for(int q=0;q<nsp;q++){int i=splitlist[q];int per=perk[sw];float r0=s->r[i],r1=r0/sqrtf((float)per);if(r1<7.5f)r1=7.5f;
   float base=atan2f(spny[q],spnx[q]);float spread=fminf(30+per*6.0f,150);
   for(int p=0;p<per;p++){int k=(p==0)?i:s->n;if(p>0){if(s->n>=MAXB)break;s->n++;s->c[k]=s->nid++;made_frame++;}
    float a=base+(frand()-.5f)*1.8f,ca=cosf(a),sa=sinf(a),dd=RB+r1+2+frand()*spread;
    float xx=wx+ca*dd,yy=wy+sa*dd,ex=xx-CX,ey=yy-CY,de=sqrtf(ex*ex+ey*ey);if(de>R-r1-2){xx=CX+ex/de*(R-r1-2);yy=CY+ey/de*(R-r1-2);}
    s->x[k]=xx;s->y[k]=yy;s->r[k]=r1;s->tag[k]=sw;s->vx[k]=800*ca+0.35f*wvx;s->vy[k]=800*sa+0.35f*wvy;}}
 }
 for(int i=0;i<s->n;i++){float sp=sqrtf(s->vx[i]*s->vx[i]+s->vy[i]*s->vy[i]);float tg=s->n<4?820:720;if(sp>1){float k=1+(tg/sp-1)*0.06f;s->vx[i]*=k;s->vy[i]*=k;}}
}
FILE*ff,*fe;int frame=0;
void out(S*s,float t,int flag){float dph,su;int sw;float ang=phi_of(t,&dph,&sw,&su),off=REST,off2=REST;
 for(int k=0;k<ns;k++)if(fabsf(t-slams[k])<0.5f/FPS){off=0;flag=hitk[k]?2:-1;}
 fwrite(&s->n,4,1,ff);fwrite(&off,4,1,ff);fwrite(&ang,4,1,ff);fwrite(&off2,4,1,ff);
 for(int i=0;i<s->n;i++){float c=(float)s->c[i];fwrite(&s->x[i],4,1,ff);fwrite(&s->y[i],4,1,ff);fwrite(&s->r[i],4,1,ff);fwrite(&c,4,1,ff);}
 fprintf(fe,"%d %d %.1f %d\n",frame,s->n,off,flag);}
void run_to(float tend){int bf=(int)lroundf(tend*FPS);
 while(frame<bf){float t=frame/(float)FPS;made_frame=0;step(&st,t);out(&st,(frame+1)/(float)FPS,made_frame>0?1+made_frame:0);frame++;}}
static float P[110][MAXB][2];
int main(int argc,char**argv){srand(argc>1?atoi(argv[1]):5);ff=fopen("frames.bin","wb");fe=fopen("events.txt","w");
 st.n=1;st.x[0]=CX-150;st.y[0]=CY-160;st.vx[0]=620;st.vy[0]=-560;st.r[0]=44;st.c[0]=0;st.tag[0]=-1;st.nid=1;
 float last=0.2f;int k=0;float THIT=4.5f,TEND=17.0f;
 while(1){float tmin=last+(k<4?0.95f:(k<7?0.95f:0.62f)),tmax=tmin+(k<4?1.6f:0.7f);
  float t0=frame/(float)FPS;memcpy(&bk,&st,sizeof(S));int f0=frame;
  int NFr=(int)((tmax+TSW/2-t0)*FPS)+2;if(NFr>108)NFr=108;
  nosplit=1;for(int f=0;f<NFr;f++){step(&st,t0+f/(float)FPS);for(int i=0;i<st.n;i++){P[f][i][0]=st.x[i];P[f][i][1]=st.y[i];}}
  nosplit=0;memcpy(&st,&bk,sizeof(S));frame=f0;
  float best=-1e9,bt=tmin;int bm=0;
  for(int fc=0;fc<NFr;fc++){float tc=t0+(fc+1)/(float)FPS;if(tc<tmin-1e-4f||tc>tmax+1e-4f)continue;if(tc-TSW/2<t0+1.0f/FPS)continue;
   int fa=fc-(int)(TSW/2*FPS)-1,fb=fc+(int)(TSW/2*FPS)+1;if(fa<0)fa=0;if(fb>=NFr)fb=NFr-1;
   int m=0;float md0=1e9,mdf0=1e9;
   for(int i=0;i<st.n;i++){float md=1e9,mdf=1e9;
    for(int f=fa;f<=fb;f++){float su,ph=cand_phi(t0+(f+1)/(float)FPS,tc,k,&su);float wx=PX+LEN*sinf(ph),wy=PY+LEN*cosf(ph);
     float dx=P[f][i][0]-wx,dy=P[f][i][1]-wy,d=sqrtf(dx*dx+dy*dy)-RB-st.r[i];if(d<md)md=d;if(su>0.35f&&d<mdf)mdf=d;}
    if(i==0){md0=md;mdf0=mdf;} if(mdf<-4)m++;}
   float sc;
   if(k<3) sc=(md0>4&&md0<45)?100-md0:-1e6;
   else if(k==3) sc=(mdf0<-10)?200-mdf0*0.2f:-1e6;
   else{float desired=powf(1000.f,(tc-THIT)/(TEND-THIT));if(desired<2)desired=2;int want=(int)desired-st.n;if(want<1)want=1;sc=m>0?-fabsf(m-want*0.6f)+m*0.01f:-1e6;}
   if(sc>best){best=sc;bt=tc;bm=m;}}
  if(best<-1e5){fprintf(stderr,"fail k=%d tmin=%.2f\n",k,tmin);last+=0.35f;if(last>30)break;continue;}
  int target=1,per=2;
  if(k>=4){float desired=powf(1000.f,(bt-THIT)/(TEND-THIT));target=(int)desired-st.n;if(target<1)target=1;if(bt>=TEND-0.3f)target=1000-st.n+5;
   int m=bm>0?bm:1;while(m*(per-1)<target&&per<12)per++;}
  slams[ns]=bt;hitk[ns]=(k>=3);perk[ns]=per;ns++;
  run_to(bt+TSW/2);
  fprintf(stderr,"slam %d t=%.2f n=%d\n",k,bt,st.n);
  last=bt;k++;
  if(st.n>=1000)break;if(k>60)break;}
 run_to(last+0.75f);
 fclose(ff);fclose(fe);
 FILE*v=fopen("final.bin","wb");fwrite(&st.n,4,1,v);for(int i=0;i<st.n;i++){float c=st.c[i];fwrite(&st.x[i],4,1,v);fwrite(&st.y[i],4,1,v);fwrite(&st.vx[i],4,1,v);fwrite(&st.vy[i],4,1,v);fwrite(&st.r[i],4,1,v);fwrite(&c,4,1,v);}fclose(v);
 printf("frames %d\n",frame);return 0;}
