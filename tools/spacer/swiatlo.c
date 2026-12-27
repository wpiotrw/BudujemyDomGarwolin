// Swiatlo we wnetrzu: niebo przez okna (kanal 1) i lampy (kanal 2), z odbiciami. gcc -O3 -march=native -ffast-math -fopenmp
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
typedef struct{float x,y,z;}V; typedef struct{V a,e1,e2,n;float al;}T; typedef struct{float lo[3],hi[3];int l,r,s,c;}B;
static V sub(V a,V b){return(V){a.x-b.x,a.y-b.y,a.z-b.z};} static V add(V a,V b){return(V){a.x+b.x,a.y+b.y,a.z+b.z};} static V mul(V a,float s){return(V){a.x*s,a.y*s,a.z*s};}
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static V cr(V a,V b){return(V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static V nor(V a){float l=sqrtf(dot(a,a));return l>0?mul(a,1/l):a;}
static T*t;static B*b;static int nb=0,nt;static int*ix;static float*ce;
static int kax;static int cmp(const void*p,const void*q){float a=ce[*(int*)p*3+kax],c=ce[*(int*)q*3+kax];return a<c?-1:a>c;}
static int bud(int s,int c){int k=nb++;B*n=&b[k];for(int a=0;a<3;a++){n->lo[a]=1e9;n->hi[a]=-1e9;}float cl[3]={1e9,1e9,1e9},ch[3]={-1e9,-1e9,-1e9};
 for(int i=s;i<s+c;i++){T*q=&t[ix[i]];V v[3]={q->a,add(q->a,q->e1),add(q->a,q->e2)};for(int j=0;j<3;j++){float*f=(float*)&v[j];for(int a=0;a<3;a++){if(f[a]<n->lo[a])n->lo[a]=f[a];if(f[a]>n->hi[a])n->hi[a]=f[a];}}for(int a=0;a<3;a++){float e=ce[ix[i]*3+a];if(e<cl[a])cl[a]=e;if(e>ch[a])ch[a]=e;}}
 n->s=s;n->c=c;n->l=-1;if(c<=4)return k;int a=0;for(int j=1;j<3;j++)if(ch[j]-cl[j]>ch[a]-cl[a])a=j;if(ch[a]-cl[a]<1e-6)return k;kax=a;
 // SAH po posortowaniu, co kilka pozycji
 qsort(ix+s,c,sizeof(int),cmp);int best=c/2;if(c>12){float bc=1e30;int N=16;for(int m=1;m<N;m++){int h=c*m/N;if(!h)continue;float A[2];for(int side=0;side<2;side++){float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9};int st=(c>4000)?c/2000:1;for(int i=side?h:0;i<(side?c:h);i+=st){float*f=&ce[ix[s+i]*3];for(int q=0;q<3;q++){if(f[q]<lo[q])lo[q]=f[q];if(f[q]>hi[q])hi[q]=f[q];}}float d[3]={hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2]};A[side]=d[0]*d[1]+d[1]*d[2]+d[2]*d[0];}float co=A[0]*h+A[1]*(c-h);if(co<bc){bc=co;best=h;}}}
 int l=bud(s,best),r=bud(s+best,c-best);b[k].l=l;b[k].r=r;b[k].c=0;return k;}
static int traf(V o,V d,float mx,float*th,int any){float inv[3]={1/(fabsf(d.x)>1e-9?d.x:1e-9f),1/(fabsf(d.y)>1e-9?d.y:1e-9f),1/(fabsf(d.z)>1e-9?d.z:1e-9f)},O[3]={o.x,o.y,o.z};int st[64],sp=0,h=-1;st[sp++]=0;
 while(sp){B*n=&b[st[--sp]];float t0=0,t1=mx;for(int a=0;a<3;a++){float p=(n->lo[a]-O[a])*inv[a],q=(n->hi[a]-O[a])*inv[a];if(p>q){float w=p;p=q;q=w;}if(p>t0)t0=p;if(q<t1)t1=q;}if(t0>t1)continue;
  if(n->l<0){for(int i=n->s;i<n->s+n->c;i++){T*q=&t[ix[i]];V p=cr(d,q->e2);float de=dot(q->e1,p);if(fabsf(de)<1e-12f)continue;de=1/de;V s=sub(o,q->a);float u=dot(s,p)*de;if(u<0||u>1)continue;V w=cr(s,q->e1);float v=dot(d,w)*de;if(v<0||u+v>1)continue;float r=dot(q->e2,w)*de;if(r>1e-4f&&r<mx){mx=r;h=ix[i];if(any)return h;}}}else{st[sp++]=n->l;st[sp++]=n->r;}}
 *th=mx;return h;}
static inline float rnd(uint32_t*s){uint32_t x=*s;x^=x<<13;x^=x>>17;x^=x<<5;*s=x;return(x>>8)*(1.f/16777216);}
static float niebo(V d){return d.y>.55f?1.f:d.y>.12f?.88f:d.y>0?.45f:.30f;}
int main(int ac,char**av){FILE*f=fopen(av[1],"rb");int N,no,nl;if(!f)return 1;int hd[4];if(fread(hd,4,4,f)!=4)return 1;nt=hd[0];N=hd[1];no=hd[2];nl=hd[3];int PR=atoi(av[3]);
 float*r=malloc(nt*40);t=malloc(nt*sizeof(T));ce=malloc(nt*12);ix=malloc(nt*4);b=malloc(nt*2*sizeof(B));if(fread(r,40,nt,f)!=(size_t)nt)return 1;for(int i=0;i<nt;i++){float*q=r+i*10;t[i].a=(V){q[0],q[1],q[2]};t[i].e1=sub((V){q[3],q[4],q[5]},t[i].a);t[i].e2=sub((V){q[6],q[7],q[8]},t[i].a);t[i].n=nor(cr(t[i].e1,t[i].e2));t[i].al=q[9];for(int a=0;a<3;a++)ce[i*3+a]=(q[a]+q[a+3]+q[a+6])/3;ix[i]=i;}
 float*v=malloc(N*28),*o=malloc(no*4*10),*l=malloc(nl*16);if(fread(v,28,N,f)!=(size_t)N||fread(o,40,no,f)!=(size_t)no||fread(l,16,nl,f)!=(size_t)nl)return 1;fclose(f);bud(0,nt);
 float*out=malloc(N*8);
 #pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<N;i++){float*q=v+i*7;out[i*2]=out[i*2+1]=0;if(q[6]<.5f){out[i*2]=.75f;continue;}uint32_t s=(i+1)*2654435761u|1;V P0={q[0],q[1],q[2]},N0=nor((V){q[3],q[4],q[5]});double S=0,L=0;
  for(int p=0;p<PR;p++){V P=P0,n=N0;float th=1;for(int k=0;k<4;k++){V O=add(P,mul(n,.003f));float w[96],su=0;
    for(int j=0;j<no;j++){float*e=o+j*10;V c=sub((V){e[0],e[1],e[2]},O);float d2=dot(c,c);w[j]=(c.x*e[7]+c.z*e[9]>-.02f)?e[6]/(d2+.4f):0;su+=w[j];}
    if(su>0){float x=rnd(&s)*su;int j=0;while(j<no-1&&(x-=w[j])>0)j++;if(w[j]>0){float*e=o+j*10;float a=rnd(&s)-.5f,c=rnd(&s)-.5f;V W={e[0]+a*e[3]*(e[7]!=0?0:1),e[1]+c*e[4],e[2]+a*e[3]*(e[7]!=0?1:0)};V d=sub(W,O);float d2=dot(d,d),di=sqrtf(d2);d=mul(d,1/di);float c1=dot(d,n),c2=d.x*e[7]+d.z*e[9];if(c1>0&&c2>0){float h;if(traf(O,d,di,&h,1)<0){float g=niebo(d)*c1*c2/(d2+.02f)*e[6]*su/w[j]/3.14159f;if(g>12)g=12;S+=th*g;}}}}
    float wl[96];su=0;for(int j=0;j<nl;j++){V c=sub((V){l[j*4],l[j*4+1],l[j*4+2]},O);wl[j]=dot(c,n)>0?l[j*4+3]/(dot(c,c)+.15f):0;su+=wl[j];}
    if(su>0){float x=rnd(&s)*su;int j=0;while(j<nl-1&&(x-=wl[j])>0)j++;if(wl[j]>0){V c={l[j*4]+(rnd(&s)-.5f)*.16f,l[j*4+1]+(rnd(&s)-.5f)*.03f,l[j*4+2]+(rnd(&s)-.5f)*.16f};V d=sub(c,O);float d2=dot(d,d),di=sqrtf(d2);d=mul(d,1/di);float c1=dot(d,n);if(c1>0){float h;if(traf(O,d,di-.05f,&h,1)<0){float g=c1*l[j*4+3]/(d2+.15f)*su/wl[j]/3.14159f;L+=th*g;}}}}
    if(k==3)break;float u1=rnd(&s),u2=rnd(&s)*6.2831853f,ra=sqrtf(u1);V up=fabsf(n.y)<.9f?(V){0,1,0}:(V){1,0,0},tx=nor(cr(up,n)),ty=cr(n,tx);V d=add(add(mul(tx,ra*cosf(u2)),mul(ty,ra*sinf(u2))),mul(n,sqrtf(1-u1)));float h;int hi=traf(O,d,60,&h,0);if(hi<0)break;th*=t[hi].al;P=add(O,mul(d,h));n=t[hi].n;if(dot(n,d)>0)n=mul(n,-1);if(th<.02f)break;}}
  out[i*2]=S/PR;out[i*2+1]=L/PR;}
 f=fopen(av[2],"wb");fwrite(out,8,N,f);fclose(f);return 0;}
