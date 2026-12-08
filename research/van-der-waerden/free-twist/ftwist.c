/* Free-twist blocks: q = 3m, gcd(m,3)=1.  colour(u) = (g[u mod m] + s*(u mod 3)) mod 3, g: Z_m -> Z_3 arbitrary.
   The block is k-polychromatic iff every window (y0, delta != 0 mod m, rho in Z_3):
     { g[y0 + j*delta] + s*j*rho : j < k }  meets all 3 colours   (delta = 0 windows are automatic for k >= 3).
   Search: min-conflict tabu over g. Usage: ftwist k m s seconds seed [outdir]   -> FOUND (verified) or best cost. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static int k,m,s; static unsigned char *g; static unsigned long long rs;
static inline unsigned rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11); }
static double now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+t.tv_nsec*1e-9; }
static inline int bad(int y0,int d,int rho){ int seen=0,y=y0,t=0; for(int j=0;j<k;j++){ seen|=1<<((g[y]+t)%3); if(seen==7) return 0; y+=d; if(y>=m) y-=m; t+=s*rho; } return 1; }
static long total(void){ long b=0; for(int d=1;d<m;d++) for(int rho=0;rho<3;rho++) for(int y=0;y<m;y++) b+=bad(y,d,rho); return b; }
/* badness of all windows containing position y */
static long local(int y){ long b=0; for(int d=1;d<m;d++) for(int rho=0;rho<3;rho++){ int y0=y; for(int j=0;j<k;j++){ b+=bad(y0,d,rho); y0-=d; if(y0<0) y0+=m; } } return b; }
int main(int argc,char**argv){
  k=atoi(argv[1]); m=atoi(argv[2]); s=atoi(argv[3]); double secs=atof(argv[4]); rs=strtoull(argv[5],0,10)*2654435761ULL+17;
  const char*out=argc>6?argv[6]:".";
  g=malloc(m); for(int i=0;i<m;i++) g[i]=rnd()%3;
  long cost=total(), best=cost; long *tabu=calloc(m,sizeof(long)); long it=0; double t0=now();
  while(cost>0 && now()-t0<secs){
    it++;
    /* find a bad window by sampling */
    int y0,d,rho; do{ y0=rnd()%m; d=1+rnd()%(m-1); rho=rnd()%3; }while(!bad(y0,d,rho));
    int bestpos=-1,bestv=-1; long bestdelta=1L<<40; int nt=0;
    for(int j=0;j<k;j++){ int y=(int)((y0+(long)j*d)%m); if(tabu[y]>it && rnd()%20) continue;
      long before=local(y); unsigned char old=g[y];
      for(int v=0;v<3;v++){ if(v==old) continue; g[y]=v; long dl=local(y)-before;
        if(dl<bestdelta){bestdelta=dl;bestpos=y;bestv=v;nt=1;} else if(dl==bestdelta && rnd()%(++nt)==0){bestpos=y;bestv=v;} }
      g[y]=old; }
    if(bestpos<0) continue;
    if(rnd()%100<3){ bestpos=(int)((y0+(long)(rnd()%k)*d)%m); long before=local(bestpos); unsigned char o=g[bestpos]; bestv=(o+1+rnd()%2)%3; g[bestpos]=bestv; bestdelta=local(bestpos)-before; g[bestpos]=o; }
    g[bestpos]=bestv; cost+=bestdelta; tabu[bestpos]=it+3+rnd()%(m/20+3);
    if(cost<best){ best=cost; }
  }
  if(cost==0 && total()==0){
    char fn[256]; sprintf(fn,"%s/free_twist_k%d_m%d_s%d.txt",out,k,m,s); FILE*f=fopen(fn,"w");
    for(int u=0;u<3*m;u++) fputc('0'+(g[u%m]+s*(u%3))%3,f); fputc('\n',f); fclose(f);
    printf("FOUND k=%d q=%d (m=%d, s=%d) t=%.0fs -> %s\n",k,3*m,m,s,now()-t0,fn); return 0; }
  printf("none k=%d q=%d (m=%d,s=%d) best_bad_windows=%ld its=%ld\n",k,3*m,m,s,best,it); return 1;
}
