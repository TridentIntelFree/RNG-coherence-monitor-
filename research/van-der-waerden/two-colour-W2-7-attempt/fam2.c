// Two-colour twisted residue blocks for W(2,k): q = m*p, p prime, u <-> (r = u mod m, y = u mod p).
// colour(u) = F[(I(y) + s*r) mod e]          if y != 0, I = dlog_g(y) mod e,  F: Z_e -> {0,1}
//           = G[r]                            if y == 0
// e in {2,4,6} (e | p-1), s in Z_e, F any non-constant map, G any map. Brute-force check of every k-AP of Z_q.
// Prints every block of size q >= qmin that is k-polychromatic (each k-AP with nonzero difference has both colours).
// usage: fam2 k qmin qmax mmax
#include <stdio.h>
#include <stdlib.h>
static int isprime(long n){if(n<2)return 0;for(long i=2;i*i<=n;i++)if(n%i==0)return 0;return 1;}
static long pw(long a,long e,long m){long r=1;a%=m;while(e){if(e&1)r=r*a%m;a=a*a%m;e>>=1;}return r;}
static long primroot(long p){long f[32];int nf=0;long n=p-1;for(long i=2;i*i<=n;i++)if(n%i==0){f[nf++]=i;while(n%i==0)n/=i;}if(n>1)f[nf++]=n;
 for(long g=2;;g++){int ok=1;for(int i=0;i<nf;i++)if(pw(g,(p-1)/f[i],p)==1){ok=0;break;}if(ok)return g;}}
static char col[200000]; static int lg[200000];
static int check(long q,int k){ for(long d=1;d<q;d++) for(long a=0;a<q;a++){int seen=0;long x=a;for(int j=0;j<k;j++){seen|=1<<col[x];if(seen==3)break;x+=d;if(x>=q)x-=q;} if(seen!=3) return 0;} return 1;}
int main(int argc,char**argv){int k=atoi(argv[1]);long qmin=atol(argv[2]),qmax=atol(argv[3]);int mmax=atoi(argv[4]); long tested=0,found=0;
 for(long q=qmin;q<=qmax;q++) for(int m=1;m<=mmax;m++){ if(q%m) continue; long p=q/m; if(!isprime(p)||p<=k) continue;
  long g=primroot(p),x=1; for(long j=0;j<p-1;j++){lg[x]=j;x=x*g%p;}
  int es[6]={2,4,6,8,10,12};
  for(int ei=0;ei<6;ei++){int e=es[ei]; if((p-1)%e) continue;
   for(int F=1;F<(1<<e)-1;F++){ if(F&1) continue;                       // fix F[0]=0 (colour swap symmetry)
    for(int s=0;s<e;s++){ if(m==1&&s) continue;
     for(int G=0;G<(1<<(m<10?m:10));G++){
      for(long u=0;u<q;u++){long r=u%m,y=u%p; col[u]= y? (F>>(((lg[y]%e)+s*r)%e))&1 : (G>>r)&1;}
      tested++;
      if(check(q,k)){found++; printf("FOUND k=%d q=%ld = %d x %ld  e=%d F=%d s=%d G=%d\n",k,q,m,p,e,F,s,G); fflush(stdout);
        char fn[64]; sprintf(fn,"blk2_k%d_q%ld.txt",k,q); FILE*o=fopen(fn,"w"); for(long u=0;u<q;u++) fputc('0'+col[u],o); fputc('\n',o); fclose(o); goto nextq;}
     }}}}
  nextq:; }
 fprintf(stderr,"tested %ld candidates, found %ld\n",tested,found);}
