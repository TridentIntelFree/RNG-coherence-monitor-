// Verify a power-residue block on Z_q (q prime, q = 1 mod h): m(u) = dlog_g(u) mod h for u != 0, m(0) = z.
// m is k-polychromatic iff for every shift S in Z_h and every window W_b = {b,...,b+k-1} (cyclic),
// the values {(I(y)+S) mod h : y in W_b, y != 0} together with z (if 0 in W_b) cover all h colours.
// (Every AP {a+jd}, d != 0, equals d*W_{a/d}, and multiplying by d adds dlog(d) mod h.)
// Tries every z; prints the first that works. usage: primblock h k q
#include <stdio.h>
#include <stdlib.h>
static long pw(long a,long e,long m){long r=1;a%=m;while(e){if(e&1)r=r*a%m;a=a*a%m;e>>=1;}return r;}
int main(int c,char**v){int h=atoi(v[1]),k=atoi(v[2]);long q=atol(v[3]);
 for(long i=2;i*i<=q;i++) if(q%i==0){printf("q=%ld not prime\n",q);return 1;}
 if((q-1)%h){printf("q-1 not divisible by h\n");return 1;}
 long f[64];int nf=0;long n=q-1;for(long i=2;i*i<=n;i++)if(n%i==0){f[nf++]=i;while(n%i==0)n/=i;}if(n>1)f[nf++]=n;
 long g=2; for(;;g++){int ok=1;for(int i=0;i<nf;i++)if(pw(g,(q-1)/f[i],q)==1){ok=0;break;}if(ok)break;}
 int*I=malloc(sizeof(int)*q); long x=1; for(long j=0;j<q-1;j++){I[x]=j%h;x=x*g%q;} I[0]=-1;
 int full=(1<<h)-1;
 for(int z=0;z<h;z++){ int ok=1;
  for(int S=0;S<h&&ok;S++) for(long b=0;b<q&&ok;b++){ int seen=0; for(int j=0;j<k;j++){ long y=(b+j)%q; seen|= 1<<(y? (I[y]+S)%h : z); } if(seen!=full) ok=0; }
  if(ok){ printf("h=%d k=%d q=%ld: VALID with m(0)=%d\n",h,k,q,z); return 0; } }
 printf("h=%d k=%d q=%ld: NOT polychromatic for any m(0)\n",h,k,q); return 0; }
