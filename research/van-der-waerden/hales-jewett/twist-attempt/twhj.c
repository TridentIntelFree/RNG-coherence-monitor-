// Twisted generalised-Rabung colourings for Hales-Jewett lower bounds.
// Modulus M = m*p (p prime, gcd(m,p)=1, r | p-1). Letters a=1..t get weights w_a with w_a = s_a (mod p), = u_a (mod m).
// Level of a word: L = sum of its letters' weights mod M. Colour Psi(L) with x = L mod p, z = L mod m:
//   Psi = (chi(x) + f(z)) mod r  if x != 0   (chi = dlog_g mod r),    Psi = h(z) if x == 0.
// A line with k active coordinates (1 <= k <= n) has levels c + k*w_a. If n <= M-1 then k != 0 mod M and:
//  (A) k mod p != 0: p-parts are kp*(y + s_a) for some y; chi part = chi(kp) + chi(y+s_a). With z_a = cm + km*u_a:
//      need, for all S in Z_r, y in F_p, cm in Z_m, km in Z_m: values {chi(y+s_a)+S+f(z_a) | y+s_a!=0} U {h(z_a) | y+s_a==0}
//      not all equal.
//  (B) k mod p == 0 (so km != 0): p-parts all equal cp. Need for all cm, km != 0: if cp != 0, {f(cm+km*u_a)} not all
//      equal; if cp == 0, {h(cm+km*u_a)} not all equal.
// If (A) and (B) hold, [t]^(M-1) has a line-free r-colouring, so HJ(t,r) >= M.
// usage: twhj t r m pmin pmax trials seed     (searches random S with s_1=0, s_2=1; all u, f, h)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int isprime(long n){if(n<2)return 0;for(long i=2;i*i<=n;i++)if(n%i==0)return 0;return 1;}
static long pw(long a,long e,long m){long r=1;a%=m;while(e){if(e&1)r=r*a%m;a=a*a%m;e>>=1;}return r;}
static unsigned long long rs=88172645463325252ULL; static inline unsigned long long rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static int t,r,m; static long p; static int *chi; static long s[16]; static int u[16], f[16], h[16];
static int condB(){ for(int cm=0;cm<m;cm++) for(int km=1;km<m;km++){ int f0=f[(cm+km*u[0])%m], h0=h[(cm+km*u[0])%m], fs=1, hs=1;
    for(int a=1;a<t;a++){ int z=(cm+km*u[a])%m; if(f[z]!=f0) fs=0; if(h[z]!=h0) hs=0; } if(fs||hs) return 0; } return 1; }
static int condA(){ for(long y=0;y<p;y++) for(int cm=0;cm<m;cm++) for(int km=0;km<m;km++) for(int S=0;S<r;S++){
    int v0=-1, same=1;
    for(int a=0;a<t;a++){ long x=(y+s[a])%p; int z=(cm+km*u[a])%m; int v = x? (chi[x]+S+f[z])%r : h[z];
      if(v0<0) v0=v; else if(v!=v0){ same=0; break; } }
    if(same) return 0; } return 1; }
int main(int argc,char**argv){ t=atoi(argv[1]); r=atoi(argv[2]); m=atoi(argv[3]); long pmin=atol(argv[4]),pmax=atol(argv[5]);
  long trials=atol(argv[6]); rs+=atoll(argv[7])*2654435761ULL; chi=malloc(sizeof(int)*(pmax+1));
  long nu=1; for(int i=0;i<t;i++) nu*=m; long nf=1; for(int i=0;i<m;i++) nf*=r;
  for(p=pmax;p>=pmin;p--){ if(!isprime(p)||(p-1)%r||m%p==0||p<=t) continue;
    long fs_[64];int nfs=0;long n=p-1;for(long i=2;i*i<=n;i++)if(n%i==0){fs_[nfs++]=i;while(n%i==0)n/=i;}if(n>1)fs_[nfs++]=n;
    long g=2; for(;;g++){int ok=1;for(int i=0;i<nfs;i++)if(pw(g,(p-1)/fs_[i],p)==1){ok=0;break;}if(ok)break;}
    long x=1; for(long j=0;j<p-1;j++){chi[x]=j%r;x=x*g%p;} chi[0]=0;
    for(long tr=0;tr<trials;tr++){
      s[0]=0; s[1]=1; for(int a=2;a<t;a++){ int ok; do{ s[a]=rnd()%p; ok=1; for(int b=0;b<a;b++) if(s[b]==s[a]) ok=0; }while(!ok); }
      // quick filter: plain Mouhib condition (R) must hold (km = 0, f constant)
      int okR=1; for(long y=0;y<p&&okR;y++){ int v0=-1,same=1,cnt=0; for(int a=0;a<t;a++){ long xx=(y+s[a])%p; if(!xx) continue; cnt++; if(v0<0) v0=chi[xx]; else if(chi[xx]!=v0){same=0;break;} } if(same && cnt>0 && cnt==t) okR=0; }
      if(!okR) continue;
      for(long ui=0;ui<nu;ui++){ long q=ui; for(int a=0;a<t;a++){u[a]=q%m;q/=m;}
        for(long fi=0;fi<nf;fi++){ long q2=fi; for(int i=0;i<m;i++){f[i]=q2%r;q2/=r;} if(f[0]) continue;
          for(long hi=0;hi<nf;hi++){ long q3=hi; for(int i=0;i<m;i++){h[i]=q3%r;q3/=r;}
            if(!condB()) continue;
            if(condA()){ printf("FOUND t=%d r=%d m=%d p=%ld g=%ld M=%ld  S={",t,r,m,p,g,m*p); for(int a=0;a<t;a++) printf("%ld%s",s[a],a<t-1?",":"}");
              printf(" u="); for(int a=0;a<t;a++) printf("%d",u[a]); printf(" f="); for(int i=0;i<m;i++) printf("%d",f[i]); printf(" h="); for(int i=0;i<m;i++) printf("%d",h[i]);
              printf("   => HJ(%d,%d) >= %ld\n",t,r,m*p); fflush(stdout); return 0; } } } } } }
  printf("none found in p=[%ld,%ld]\n",pmin,pmax); return 0; }
