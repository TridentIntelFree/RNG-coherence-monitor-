// Family: q = 3p, p prime = 1 mod 3. u <-> (r = u mod 3, y = u mod p).
// m(u) = (I(y) + c*r) mod 3 if y != 0, I = cubic index (dlog_g y mod 3);  m(u) = (a0 + c0*r) mod 3 if y == 0.
// Every AP in Z_q: r_j = r0 + j*rho, y_j = y0 + j*delta. If delta == 0 (p | d) then rho != 0 and colours cycle: fine.
// Else y_j = delta*(b + j) with b = y0/delta, and I(y_j) = S + I(b + j), S = I(delta). So m is k-polychromatic iff
// for all S, r0, rho in Z_3 and b in Z_p the k values below cover all 3 colours.
// usage: fam3p k pmin pmax   -> prints p, q=3p and the variant for every working p
#include <stdio.h>
#include <stdlib.h>
static int isprime(long n){if(n<2)return 0;for(long i=2;i*i<=n;i++)if(n%i==0)return 0;return 1;}
static long pw(long a,long e,long m){long r=1;a%=m;while(e){if(e&1)r=r*a%m;a=a*a%m;e>>=1;}return r;}
static long primroot(long p){long f[64];int nf=0;long n=p-1;for(long i=2;i*i<=n;i++)if(n%i==0){f[nf++]=i;while(n%i==0)n/=i;}if(n>1)f[nf++]=n;
 for(long g=2;;g++){int ok=1;for(int i=0;i<nf;i++)if(pw(g,(p-1)/f[i],p)==1){ok=0;break;}if(ok)return g;}}
int main(int argc,char**argv){int k=atoi(argv[1]);long pmin=atol(argv[2]),pmax=atol(argv[3]);
 char*I=malloc(pmax+1);
 for(long p=pmin;p<=pmax;p++){ if(p%3!=1||!isprime(p)) continue;
  long g=primroot(p),x=1; for(long j=0;j<p-1;j++){I[x]=j%3;x=x*g%p;} I[0]=9;
  for(int c=1;c<=2;c++) for(int c0=1;c0<=2;c0++) for(int a0=0;a0<3;a0++){
   int ok=1;
   for(int S=0;S<3&&ok;S++) for(int r0=0;r0<3&&ok;r0++) for(int rho=0;rho<3&&ok;rho++) for(long b=0;b<p&&ok;b++){
     int seen=0; long y=b; int r=r0;
     for(int j=0;j<k;j++){ int col = (y==0)? (a0+c0*r)%3 : (I[y]+S+c*r)%3; seen|=1<<col; if(seen==7)break;
       y++; if(y==p)y=0; r=(r+rho)%3; }
     if(seen!=7) ok=0; }
   if(ok){ printf("k=%d p=%ld q=%ld c=%d c0=%d a0=%d\n",k,p,3*p,c,c0,a0); fflush(stdout); goto next; } }
  next:; }
}
