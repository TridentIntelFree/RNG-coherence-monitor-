// random + structured direct checks of chi(q t + u) = S(u)[beta(t)] on {0..q n-1}, k=17, computed on the fly
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char blk[20000], *qr; static long P=2899861, n=46397777, q; static int k=17;
static inline int beta(long t){long r=t%P; if(r==0) return (t/P)&1; return !qr[r];}
static inline int chi(long x){long u=x%q,t=x/q; int m=blk[u]-'0'; int lo=(m==0)?1:0, hi=(m==2)?1:2; return beta(t)?hi:lo;}
int main(){FILE*f=fopen("fam_q16671.txt","r"); if(fscanf(f,"%s",blk)!=1) return 1; q=strlen(blk);
 qr=calloc(P,1); for(long x=1;x<P;x++) qr[x*x%P]=1;
 long N=q*n, bad=0, tests=0; unsigned long long s=0x9E3779B97F4A7C15ULL;
 #define R() (s^=s<<13,s^=s>>7,s^=s<<17,s)
 for(long it=0;it<300000000;it++){ long maxD=(N-1)/(k-1), D;
   switch(it%4){case 0: D=1+R()%maxD; break; case 1: D=1+R()%100000; break; case 2: D=q*(1+R()%(maxD/q)); break; default: D=P*q*(1+R()%((maxD/q)/P+1)); if(D>maxD) D=q;}
   long a=R()%(N-(k-1)*D); int c=chi(a),j; for(j=1;j<k;j++) if(chi(a+j*D)!=c) break; tests++; if(j==k) bad++; }
 printf("N=%ld  sampled progressions=%ld  monochromatic=%ld\n",N,tests,bad);}
