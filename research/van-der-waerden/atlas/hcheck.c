/* General twisted block: q = M*p, p prime, e | p-1. colour(u) = h[(dlog y) mod e][u mod M] if y=u mod p != 0, g[u mod M] if y == 0.
   Usage: hcheck k p M e h(e*M values, row-major by index then r) g(M values) [maxout]
   Violations: "W S r0 rho b"  (delta != 0, S = dlog(delta) mod e)   or  "C t r0 rho" (delta = 0; t<e: index of y0, t=e: y0=0). */
#include <stdio.h>
#include <stdlib.h>
static long pw(long a,long e,long m){long r=1;a%=m;while(e){if(e&1)r=r*a%m;a=a*a%m;e>>=1;}return r;}
static long primroot(long p){long f[64];int nf=0;long n=p-1;for(long i=2;i*i<=n;i++)if(n%i==0){f[nf++]=i;while(n%i==0)n/=i;}if(n>1)f[nf++]=n;
 for(long g=2;;g++){int ok=1;for(int i=0;i<nf;i++)if(pw(g,(p-1)/f[i],p)==1){ok=0;break;}if(ok)return g;}}
int main(int argc,char**argv){
  int k=atoi(argv[1]); long p=atol(argv[2]); int M=atoi(argv[3]); int e=atoi(argv[4]); int h[64][64],g[64]; int a=5;
  for(int i=0;i<e;i++) for(int r=0;r<M;r++) h[i][r]=atoi(argv[a++]);
  for(int r=0;r<M;r++) g[r]=atoi(argv[a++]);
  int maxout = argc>a ? atoi(argv[a]) : 40;
  unsigned char *I=malloc(p); long gg=primroot(p),x=1; for(long j=0;j<p-1;j++){I[x]=j%e;x=x*gg%p;} I[0]=0;
  long bad=0;
  for(int S=0;S<e;S++) for(int r0=0;r0<M;r0++) for(int rho=0;rho<M;rho++) for(long b=0;b<p;b++){
    int seen=0; long y=b; int r=r0;
    for(int j=0;j<k;j++){ int col = (y==0)? g[r] : h[(I[y]+S)%e][r]; seen|=1<<col; if(seen==7)break; y++; if(y==p)y=0; r+=rho; if(r>=M)r-=M; }
    if(seen!=7){ if(bad<maxout) printf("W %d %d %d %ld\n",S,r0,rho,b); bad++; } }
  for(int t=0;t<=e;t++) for(int r0=0;r0<M;r0++) for(int rho=1;rho<M;rho++){
    int seen=0,r=r0; for(int j=0;j<k;j++){ int col= t<e ? h[t][r] : g[r]; seen|=1<<col; r+=rho; if(r>=M)r-=M; }
    if(seen!=7){ if(bad<maxout) printf("C %d %d %d\n",t,r0,rho); bad++; } }
  printf(bad? "BAD %ld\n":"OK\n",bad);
  return 0;
}
