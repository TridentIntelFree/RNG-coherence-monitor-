// Twisted h-colour blocks: q = m*p, m prime >= h, p prime = 1 mod h. u <-> (r = u mod m, y = u mod p).
// colour(u) = (I(y) + f(r)) mod h  if y != 0  (I = dlog_g(y) mod h),   colour(u) = g(r) if y == 0.
// Every AP of Z_q with p | d has y fixed and r cycling through Z_m (k >= m), so f and g must be onto Z_h.
// Otherwise y_j = delta*(b+j): I shifts by S = I(delta). So the block is k-polychromatic iff for all
// S in Z_h, r0 in Z_m, rho in Z_m, b in Z_p the k terms show all h colours.
// For each p, tries every f (up to adding a constant) and then every g. Prints the largest working q.
// usage: famh h m k pmin pmax
#include <stdio.h>
#include <stdlib.h>
static int isprime(long n){if(n<2)return 0;for(long i=2;i*i<=n;i++)if(n%i==0)return 0;return 1;}
static long pw(long a,long e,long m){long r=1;a%=m;while(e){if(e&1)r=r*a%m;a=a*a%m;e>>=1;}return r;}
static int h,m,k; static long p; static int *I; static int f[16],g[16];
static int win_ok(int withzero){ // check windows; withzero=0: windows avoiding y=0, 1: windows containing y=0
  int full=(1<<h)-1;
  for(int S=0;S<h;S++) for(int r0=0;r0<m;r0++) for(int rho=0;rho<m;rho++){
    long bs, be; if(withzero){ bs=p-k+1; be=p; } else { bs=1; be=p-k+1; }
    for(long bb=bs; bb<=be; bb++){ long b= bb%p; if(!withzero && b==0) continue;
      int seen=0; long y=b; int r=r0;
      for(int j=0;j<k;j++){ seen|= 1<<( y? (I[y]+S+f[r])%h : g[r] ); if(seen==full) break; y++; if(y==p) y=0; r+=rho; if(r>=m) r-=m; }
      if(seen!=full) return 0; } }
  return 1; }
int main(int c,char**v){h=atoi(v[1]);m=atoi(v[2]);k=atoi(v[3]);long pmin=atol(v[4]),pmax=atol(v[5]);
 I=malloc(sizeof(int)*(pmax+1)); long best=0;
 long nf=1; for(int i=0;i<m-1;i++) nf*=h;            // f[0]=0 fixed, others free
 long ng=1; for(int i=0;i<m;i++) ng*=h;
 for(p=pmin;p<=pmax;p++){ if(!isprime(p)||(p-1)%h||p<=k) continue;
  long fs[64];int nfs=0;long n=p-1;for(long i=2;i*i<=n;i++)if(n%i==0){fs[nfs++]=i;while(n%i==0)n/=i;}if(n>1)fs[nfs++]=n;
  long gg=2; for(;;gg++){int ok=1;for(int i=0;i<nfs;i++)if(pw(gg,(p-1)/fs[i],p)==1){ok=0;break;}if(ok)break;}
  long x=1; for(long j=0;j<p-1;j++){I[x]=j%h;x=x*gg%p;}
  int found=0;
  for(long fi=0;fi<nf&&!found;fi++){ long t=fi; f[0]=0; int mask=1; for(int i=1;i<m;i++){f[i]=t%h;t/=h;mask|=1<<f[i];} if(mask!=(1<<h)-1) continue;
    for(int i=0;i<m;i++) g[i]=0;
    if(!win_ok(0)) continue;
    for(long gi=0;gi<ng&&!found;gi++){ long t2=gi; int gm=0; for(int i=0;i<m;i++){g[i]=t2%h;t2/=h;gm|=1<<g[i];} if(gm!=(1<<h)-1) continue;
      if(win_ok(1)){ found=1; best=m*p;
        printf("h=%d k=%d q=%ld = %d x %ld  f=",h,k,m*p,m,p); for(int i=0;i<m;i++) printf("%d",f[i]); printf(" g="); for(int i=0;i<m;i++) printf("%d",g[i]); printf("\n"); fflush(stdout);} } }
 }
 printf("h=%d m=%d k=%d: largest working q = %ld\n",h,m,k,best); }
