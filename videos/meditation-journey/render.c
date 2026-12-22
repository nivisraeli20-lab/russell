// Kaleidoscope meditation renderer. Deterministic: every frame is a pure function of time.
// usage: render W H FPS START DUR [audio.env] > raw rgb24   (audio.env: float32 pairs low,high per 1/30s, 0..1, already smoothed)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#define PI 3.14159265f
#define TOTAL 1200.f
typedef struct{float r,g,b;}V;
static float cl(float x){return x<0?0:x>1?1:x;}
static float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static float mx(float a,float b,float t){return a+(b-a)*t;}
// 4s inhale, 6s exhale -> 0..1
static float breath(double t){float p=fmod(t,10.);return p<4?.5f-.5f*cosf(PI*p/4):.5f+.5f*cosf(PI*(p-4)/6);}

// journey keyframes: time, deep/mid/accent/light colours (linear), nebula, web, petals, stars, exposure
typedef struct{float t;V a,b,c,d;float neb,web,pet,star,exp;}K;
static const K ks[]={
 {0,   {.003,.008,.030},{.012,.045,.16},{.42,.19,.05},{1.0,.57,.20}, .50,.05,.25,1.0,.62},
 {110, {.003,.008,.034},{.014,.060,.25},{.52,.23,.07},{1.0,.61,.25}, .80,.25,.50,1.0,.85},
 {240, {.006,.006,.045},{.045,.040,.36},{.34,.12,.70},{1.0,.70,.26}, 1.0,.50,.65,1.0,.95},
 {400, {.012,.004,.055},{.130,.022,.42},{.66,.16,.62},{1.0,.72,.30}, 1.1,.80,.70,1.0,1.0},
 {520, {.018,.004,.050},{.240,.024,.36},{.95,.34,.10},{1.0,.78,.38}, 1.1,.90,.75,1.0,1.0},
 {690, {.003,.010,.050},{.018,.110,.44},{.55,.12,.75},{.86,.84,1.0}, 1.0,1.0,.85,1.1,1.0},
 {790, {.012,.006,.055},{.120,.050,.48},{1.0,.50,.10},{1.0,.88,.62}, 1.05,1.0,1.1,1.2,1.08},
 {920, {.012,.006,.055},{.130,.055,.46},{1.0,.52,.12},{1.0,.90,.68}, 1.0,.80,1.1,1.2,1.05},
 {1030,{.004,.007,.040},{.030,.045,.28},{.44,.20,.46},{1.0,.76,.38}, .85,.38,.65,1.1,.88},
 {1200,{.003,.008,.030},{.012,.045,.15},{.40,.18,.05},{1.0,.57,.20}, .50,.05,.28,1.0,.60}};
#define NK (int)(sizeof ks/sizeof*ks)
static K key(float t){int i=0;while(i<NK-2&&t>ks[i+1].t)i++;float u=ss(ks[i].t,ks[i+1].t,t);K o;const float*A=(void*)&ks[i],*B=(void*)&ks[i+1];float*O=(void*)&o;for(size_t j=0;j<sizeof(K)/4;j++)O[j]=mx(A[j],B[j],u);return o;}
// symmetry order, dissolving from one to the next over 40s
static const struct{float t;int n;}sy[]={{0,6},{225,8},{465,6},{590,10},{705,12},{945,8}};
#define NS 6

static void wedge(float*o,int NR,int NT,float rm,int n,double T,K k,float br,float lo,float hi){
 float t=T;(void)hi;
 #pragma omp parallel for schedule(dynamic,8)
 for(int i=0;i<NR;i++){
  float r0=(i+.5f)*rm/NR;
  // breathing: the whole field opens on the inhale, strongest near the centre
  float r=r0/(1+.17f*(br-.5f)*expf(-r0*.55f)+.05f*(br-.5f));
  float ph[3],sc[3],wt[3];
  for(int q=0;q<3;q++){float z=T/90.+q/3.;ph[q]=z-floorf(z);sc[q]=3.4f*exp2f(-2.2f*ph[q]);float s=sinf(PI*ph[q]);wt[q]=s*s*.667f;}
  float vig=expf(-r0*r0*.16f),core=expf(-r*r*(9-3.5f*br));
  #pragma omp simd
  for(int j=0;j<NT;j++){
   float th=(j)*(PI/n)/(NT-1),x=r*cosf(th),y=r*sinf(th);
   // silk nebula: iterated sine warp
   float px=x*1.7f+.3f*sinf(t*.021f),py=y*1.7f+.3f*cosf(t*.017f),f=1.1f,am=.62f;
   for(int q=0;q<5;q++){
    float nx=px+am*sinf(py*f+t*.043f+q*1.7f),ny=py+am*cosf(nx*f-t*.036f+q*2.3f);
    px=nx*.8f-ny*.6f;py=nx*.6f+ny*.8f;f*=1.42f;am*=.70f;}
   float s1=.5f+.5f*sinf(px*1.5f+r*1.2f-t*.05f),s2=.5f+.5f*sinf(py*1.9f+s1*2.f+t*.03f);
   float fold=1-fabsf(sinf(px*1.25f+py*.6f));fold=fold*fold;fold*=fold*fold*fold;
   float n1=s1*s1*s1*(.25f+.75f*s2),n2=s2*s2*s2;
   float R=k.a.r+k.neb*(k.b.r*n1*1.15f+k.c.r*n2*s1*.34f+k.d.r*fold*.10f*(.1f+s1));
   float G=k.a.g+k.neb*(k.b.g*n1*1.15f+k.c.g*n2*s1*.34f+k.d.g*fold*.10f*(.1f+s1));
   float B=k.a.b+k.neb*(k.b.b*n1*1.15f+k.c.b*n2*s1*.34f+k.d.b*fold*.10f*(.1f+s1));
   // web of light, endless slow zoom through three depths
   for(int q=0;q<3;q++){
    float ux=x*sc[q]+px*.10f,uy=y*sc[q]+py*.10f,g=0,g2=0;
    for(int m=0;m<3;m++){
     ux=fabsf(ux-2*floorf(ux*.5f+.5f));uy=fabsf(uy-2*floorf(uy*.5f+.5f)); // mirrored tiling, seamless
     float qx=ux-.5f,qy=uy-.5f,d=sqrtf(qx*qx+qy*qy+.002f);
     float w=fabsf(sinf(d*6.5f-t*.11f+m*1.3f+q))*.16f;
     float l=.0065f/(w+.0065f);l*=l;
     g+=l*(m==0?.9f:m==1?.55f:.3f);g2+=l*(m==1?.7f:.2f);
     float a=ux*1.62f+uy*.55f+.21f;uy=uy*1.62f-ux*.55f+.37f;ux=a;}
    float w=wt[q]*k.web*(.55f+.55f*lo+.25f*n2)*(.20f+s1*.9f);
    R+=w*(g*k.c.r+g2*k.d.r)*.8f;G+=w*(g*k.c.g+g2*k.d.g)*.8f;B+=w*(g*k.c.b+g2*k.d.b)*.8f;}
   // petals of a flower, blooming outward
   float cs=cosf(th*n),pg=0;
   for(int q=0;q<5;q++){
    float z=t/75.f+q*.2f;z-=floorf(z);
    float rad=.10f+2.1f*z*sqrtf(z),sg=(q&1)?1.f:-1.f;
    float d=fabsf(r-rad*(1+sg*.20f*cs+.05f*cosf(2*n*th)))+.0004f;
    float wd=.0035f+.004f*z;float s=sinf(PI*z);
    pg+=s*s*(wd/(d+wd)*wd/(d+wd)*.9f+.10f*expf(-d*d*160));}
   pg*=k.pet*(.55f+.35f*br+.3f*hi);
   float oc=1-.75f*cl(pg*1.3f);R*=oc;G*=oc;B*=oc;
   R+=pg*k.d.r*1.15f;G+=pg*k.d.g*1.15f;B+=pg*k.d.b*1.15f;
   // heart of light
   float c=core*(.20f+.22f*br+.12f*lo)*(.5f+.5f*k.pet);
   oc=1-cl(c*2.6f)*.85f;R*=oc;G*=oc;B*=oc;
   R+=c*mx(k.c.r,k.d.r,.6f);G+=c*mx(k.c.g,k.d.g,.6f);B+=c*mx(k.c.b,k.d.b,.6f);
   float*p=o+3*(i*NT+j);p[0]=R*vig;p[1]=G*vig;p[2]=B*vig;}
 }
}
static uint32_t h32(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;return x^x>>16;}
static float rnd(uint32_t x){return h32(x)*(1/4294967296.f);}
int main(int c,char**v){
 int W=atoi(v[1]),H=atoi(v[2]),fps=atoi(v[3]);double T0=atof(v[4]),D=atof(v[5]);
 float*env=0;long ne=0;if(c>6){FILE*f=fopen(v[6],"rb");if(!f)return 1;fseek(f,0,2);ne=ftell(f)/8;rewind(f);env=malloc(ne*8);if(fread(env,8,ne,f)!=(size_t)ne)return 1;}
 float rm=sqrtf((float)W*W+(float)H*H)/H*1.01f;int NR=(int)(rm*H/2*1.25f),MT=0;
 size_t N=(size_t)W*H;float*rr=malloc(N*4),*aa=malloc(N*4),*im=malloc(N*12);uint8_t*out=malloc(N*3);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=(x+.5f-W*.5f)*2/H,Y=(y+.5f-H*.5f)*2/H;rr[y*W+x]=sqrtf(X*X+Y*Y);aa[y*W+x]=atan2f(Y,X)+PI;}
 MT=(int)(rm*H/2*PI/6*1.1f)+2;float*w0=malloc((size_t)NR*MT*12);
 double*cum=0;if(env){cum=malloc(ne*8);double x=0;for(long i=0;i<ne;i++){cum[i]=x;x+=(.55+.9*env[2*i])/30;}}
 long F=lround(D*fps);
 for(long fr=0;fr<F;fr++){
  double T=T0+fr/(double)fps;K k=key(T);float br=breath(T),lo=.5f,hi=.4f;double trav=T;
  if(env){double e=T*30;long i=e;float u=e-i;if(i>=ne-1){i=ne-2;u=1;}lo=mx(env[2*i],env[2*i+2],u);hi=mx(env[2*i+1],env[2*i+3],u);trav=cum[i]+(cum[i+1]-cum[i])*u;}
  int s=0;while(s<NS-1&&T>=sy[s+1].t)s++;
  float mixv=s?ss(sy[s].t,sy[s].t+40,T):1;
  memset(im,0,N*12);
  for(int pass=0;pass<2;pass++){
   float w=pass?mixv:1-mixv;if(w<=.0005f)continue;int n=sy[pass?s:s-1].n;
   int NT=(int)(rm*H/2*PI/n*1.1f)+2;wedge(w0,NR,NT,rm,n,trav,k,br,lo,hi);
   float rot=.0055f*T,sect=PI/n;
   #pragma omp parallel for
   for(size_t i=0;i<N;i++){
    float a=(aa[i]+rot)/(2*sect);a=fabsf(a-floorf(a+.5f))*2; // 0..1 mirrored
    float fj=a*(NT-1),fi=rr[i]*NR/rm-.5f;if(fi<0)fi=0;int I=fi,J=fj;if(J>NT-2)J=NT-2;if(I>NR-2)I=NR-2;float u=fi-I,q=fj-J;
    float*p=w0+3*((size_t)I*NT+J),*p2=p+3*NT;
    for(int z=0;z<3;z++)im[3*i+z]+=w*((p[z]*(1-q)+p[z+3]*q)*(1-u)+(p2[z]*(1-q)+p2[z+3]*q)*u);}
  }
  // drifting stars: gentle flight forward, free of the symmetry
  for(int q=0;q<760;q++){
   double z=T/110.+rnd(q*7+1);long cy=floor(z);float d=z-cy;uint32_t id=q*7919+cy*104729;
   float an=rnd(id)*2*PI+.02f*(float)fmod(T,1e4)*(rnd(id+3)-.5f),ra=(.12f+rnd(id+1)*1.1f)/(1.15f-d);
   float X=W*.5f+cosf(an)*ra*H*.5f,Y=H*.5f+sinf(an)*ra*H*.5f;
   float sz=(.7f+1.5f*rnd(id+2)*d+.5f*d)*H/1080.f,tw=.75f+.25f*sinf(T*.5f+q);
   float b=sinf(PI*d);b*=b*tw*k.star*(.18f+1.5f*powf(rnd(id+4),4));float wm=rnd(id+5);
   int Q=(int)(sz*5)+2;for(int y=(int)Y-Q;y<=(int)Y+Q;y++)for(int x=(int)X-Q;x<=(int)X+Q;x++)if(x>=0&&y>=0&&x<W&&y<H){
    float dx=x+.5f-X,dy=y+.5f-Y,e=(dx*dx+dy*dy)/(sz*sz),g=b*(expf(-e*.9f)+.10f*expf(-e*.16f));float*p=im+3*((size_t)y*W+x);
    p[0]+=g*mx(.75f,1,wm);p[1]+=g*mx(.8f,.8f,wm);p[2]+=g*mx(1,.5f,wm);}}
  float ex=k.exp*(.94f+.10f*br)*(.94f+.12f*lo)*1.7f;
  ex*=mx(.25f,1,ss(0,12,T));ex*=mx(1,.45f,ss(TOTAL-60,TOTAL-5,T)); // never fully black
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;float*p=im+3*i;
   float lu=.25f*p[0]+.6f*p[1]+.15f*p[2];for(int z=0;z<3;z++)p[z]=fmaxf(0,lu+(p[z]-lu)*1.22f);
   float m=fmaxf(p[0],fmaxf(p[1],p[2]))*ex;float ct=1.12f*m/(m+.13f);for(int z=0;z<3;z++)p[z]*=ct; // deepen the darks, keep hue
   m*=ct;float over=m>.9f?(m-.9f)*.22f:0;
   uint32_t sd=h32(i*3+(uint32_t)fr*2654435761u);float dz=(rnd(sd)+rnd(sd+1)-1)*.9f; // dither hides banding in the dark
   for(int z=0;z<3;z++){float l=p[z]*ex+over;l=1-expf(-l*1.25f);l=l<.0031308f?12.92f*l:1.055f*powf(l,1/2.4f)-.055f;
    float o=l*255+.5f+dz;out[3*i+z]=o<0?0:o>255?255:(uint8_t)o;}}
  fwrite(out,3,N,stdout);
 }
 return 0;}
