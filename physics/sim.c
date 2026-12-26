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
/* plate face offset from CY (top face at CY-off) at time t */
float plate(float t){float off=REST;
  for(int k=0;k<ns;k++){float tc=slams[k];
    if(t>=tc-SWEEP-WIND&&t<tc-SWEEP){float u=(t-(tc-SWEEP-WIND))/WIND;off=REST+40*sinf(u*1.5708f);} 
    else if(t>=tc-SWEEP&&t<tc){float u=(t-(tc-SWEEP))/SWEEP;off=(REST+40)-(REST+40)*u*u;}
    else if(t>=tc&&t<tc+HOLD){off=0;}
    else if(t>=tc+HOLD&&t<tc+HOLD+RETR){float u=(t-tc-HOLD)/RETR;off=REST*(1-(1-u)*(1-u));}}
  return off;}
#define GS 40
#define GN 30
int head[GN*GN],nxt[MAXB];
void step(S*s,float t,int useplate){float dt=1.0f/FPS/SUB;
 for(int sb=0;sb<SUB;sb++){float tt=t+sb*dt;float off=useplate?plate(tt):REST;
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
   if(useplate&&off<R&&fabsf(s->x[i]-CX)<HW+rr){ /* plate zone */
     float top=CY-off,bot=CY+off;
     if(off<3){ /* closed: push out sideways */ float sgn=(s->x[i]>CX)?1:-1;s->x[i]=CX+sgn*(HW+rr);if(s->vx[i]*sgn<0)s->vx[i]=-s->vx[i];}
     else{ if(fabsf(s->x[i]-CX)<HW){ if(s->y[i]-rr<top){s->y[i]=top+rr;if(s->vy[i]<300)s->vy[i]=300;} if(s->y[i]+rr>bot){s->y[i]=bot-rr;if(s->vy[i]>-300)s->vy[i]=-300;} }
       else { /* corner side: if within plate vertical span push sideways */ if(s->y[i]<top||s->y[i]>bot){float sgn=(s->x[i]>CX)?1:-1;s->x[i]=CX+sgn*(HW+rr);if(s->vx[i]*sgn<0)s->vx[i]=-s->vx[i];}}}}}
 }
 for(int i=0;i<s->n;i++){float sp=sqrtf(s->vx[i]*s->vx[i]+s->vy[i]*s->vy[i]);float tg=s->n<4?820:720;if(sp>1){float k=1+(tg/sp-1)*0.06f;s->vx[i]*=k;s->vy[i]*=k;} if(s->n<4&&fabsf(s->vx[i])<0.55f*sp){s->vx[i]*=1.04f;s->vy[i]*=0.985f;}}
}
int inband(S*s,int i){return fabsf(s->x[i]-CX)<HW-s->r[i]*0.3f;}
int crush(S*s,int pieces_target){ /* split in-band balls */ int idx[MAXB],m=0;for(int i=0;i<s->n;i++)if(inband(s,i))idx[m++]=i;
 if(!m)return 0; int need=pieces_target; int per=2; while(m*(per-1)<need&&per<12)per++;
 int made=0;
 for(int q=0;q<m;q++){int i=idx[q];float r0=s->r[i];float r1=r0/sqrtf((float)per);if(r1<7.5f)r1=7.5f;float y0=s->y[i];
  for(int p=0;p<per;p++){int k=(p==0)?i:s->n; if(p>0){if(s->n>=MAXB)break;s->n++;s->c[k]=s->nid++;made++;}
   float sgn=(p%2)?1:-1; float spread=fminf(40+per*6.0f,260); float yy=y0+(frand()-.5f)*2*spread*0.8f; float xx=CX+sgn*(HW+r1+2+frand()*spread);
   {float dx=xx-CX,dy=yy-CY,dd=sqrtf(dx*dx+dy*dy);if(dd>R-r1-2){xx=CX+dx/dd*(R-r1-2);yy=CY+dy/dd*(R-r1-2);} if(fabsf(xx-CX)<HW+r1+1)xx=CX+sgn*(HW+r1+1);}
   s->x[k]=xx;s->y[k]=yy;s->r[k]=r1;float a=(frand()-.5f)*1.2f;s->vx[k]=sgn*800*cosf(a);s->vy[k]=800*sinf(a);}}
 return made;}
FILE*ff,*fe; int frame=0;
void out(S*s,float off,int flag){fwrite(&s->n,4,1,ff);fwrite(&off,4,1,ff);for(int i=0;i<s->n;i++){float c=(float)s->c[i];fwrite(&s->x[i],4,1,ff);fwrite(&s->y[i],4,1,ff);fwrite(&s->r[i],4,1,ff);fwrite(&c,4,1,ff);}fprintf(fe,"%d %d %.1f %d\n",frame,s->n,off,flag);}
void run_to(float tend,int crushAt,int target){ int bf=(int)lroundf(tend*FPS);
 while(frame<bf){float t=frame/(float)FPS;step(&st,t,1);int flag=0;
  if(crushAt&&frame+1==bf){int made=crush(&st,target);flag=made>0?1+made:-1;}
  out(&st,plate((frame+1)/(float)FPS),flag);frame++;}}
int main(int argc,char**argv){srand(argc>1?atoi(argv[1]):5);ff=fopen("frames.bin","wb");fe=fopen("events.txt","w");
 st.n=1;st.x[0]=CX-150;st.y[0]=CY+60;st.vx[0]=620;st.vy[0]=-560;st.r[0]=44;st.c[0]=0;st.nid=1;
 float last=0.2f; int k=0; float THIT=4.5f,TEND=17.0f;
 while(1){ float tmin=last+(k<4?0.95f:0.0f)+ (k>=4? (k<7?0.95f:0.62f):0) ; float tmax=tmin+(k<4?1.6f:0.7f);
  if(k>=4){ /* gap shrinks */ }
  float t0=frame/(float)FPS; memcpy(&bk,&st,sizeof(S)); int f0=frame;
  float best=-1e9,bt=tmin; int bestn=0;
  float tt=t0; S*s=&st;
  while(tt<tmax-1e-4f){step(s,tt,0);tt+=1.0f/FPS;
   if(tt>=tmin-1e-4f){float sc;
    if(k<3){ float d=fabsf(s->x[0]-CX)-HW-s->r[0]; /* need fully out of band through sweep: approximate */ sc=(d>3&&d<48&&fabsf(s->y[0]-CY)<230)? 100-d-fabsf(s->y[0]-CY)*0.1f:-1e6;}
    else if(k==3){ float d=fabsf(s->x[0]-CX); sc=(d<HW-s->r[0]*0.5f)?200-d:-1e6;}
    else { int m=0;for(int i=0;i<s->n;i++)if(inband(s,i))m++; float desired=powf(1000.f,(tt-THIT)/(TEND-THIT)); if(desired<2)desired=2; 
      int want=(int)desired-s->n; if(want<1)want=1; sc= m>0? -fabsf(m-want*0.6f)+m*0.01f : -1e6; }
    if(sc>best){best=sc;bt=tt;}}}
  memcpy(&st,&bk,sizeof(S)); frame=f0;
  if(best<-1e5){ fprintf(stderr,"fail k=%d tmin=%.2f x=%.0f y=%.0f vx=%.0f vy=%.0f\n",k,tmin,st.x[0],st.y[0],st.vx[0],st.vy[0]); last+=0.35f; continue; }
  slams[ns++]=bt;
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
