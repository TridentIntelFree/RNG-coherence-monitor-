// Streaming version of legcheck for large p (Legendre symbol by Jacobi reciprocity, no table).
// Same exact criterion: every cyclic window of k consecutive residues mod p must have non-constant
// QNR bits on its nonzero elements. usage: legcheck2 k p
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <omp.h>
typedef unsigned __int128 u128;
static uint64_t mulm(uint64_t a,uint64_t b,uint64_t m){return (u128)a*b%m;}
static uint64_t powm(uint64_t a,uint64_t e,uint64_t m){uint64_t r=1;a%=m;while(e){if(e&1)r=mulm(r,a,m);a=mulm(a,a,m);e>>=1;}return r;}
static int isprime(uint64_t n){ if(n<2)return 0; uint64_t d=n-1;int s=0;while(!(d&1)){d>>=1;s++;}
 uint64_t A[]={2,3,5,7,11,13,17,19,23,29,31,37}; for(int i=0;i<12;i++){uint64_t a=A[i]%n; if(!a)continue; uint64_t x=powm(a,d,n); if(x==1||x==n-1)continue; int ok=0; for(int r=1;r<s;r++){x=mulm(x,x,n); if(x==n-1){ok=1;break;}} if(!ok)return 0;} return 1;}
static int jac(uint64_t a,uint64_t n){int t=1; a%=n; while(a){while(!(a&1)){a>>=1; uint64_t r=n&7; if(r==3||r==5)t=-t;} uint64_t tmp=a;a=n;n=tmp; if((a&3)==3&&(n&3)==3)t=-t; a%=n;} return n==1?t:0;}
int main(int argc,char**argv){int k=atoi(argv[1]); uint64_t p=strtoull(argv[2],0,10);
 printf("p=%llu %s (Miller-Rabin, deterministic for 64-bit)\n",(unsigned long long)p,isprime(p)?"prime":"NOT PRIME"); if(!isprime(p))return 1;
 long badnz=0,badz=0; uint64_t CH=1<<22;
 #pragma omp parallel for schedule(dynamic,1) reduction(+:badnz,badz)
 for(uint64_t s=0;s<p;s+=CH){ uint64_t e=s+CH; if(e>p)e=p; uint64_t L=e-s+k; signed char*b=malloc(L);
   for(uint64_t i=0;i<L;i++){uint64_t y=(s+i)%p; b[i]= y? (jac(y,p)<0):2;}
   for(uint64_t i=0;i<e-s;i++){int v0=-1,cst=1,hz=0; for(int j=0;j<k;j++){int v=b[i+j]; if(v==2){hz=1;continue;} if(v0<0)v0=v; else if(v!=v0){cst=0;break;}}
     if(cst){ if(hz)badz++; else badnz++; } }
   free(b); }
 printf("k=%d p=%llu length %llu: constant windows without 0: %ld, with 0: %ld\n",k,(unsigned long long)p,(unsigned long long)((k-1)*p+1),badnz,badz);
 if(!badnz&&!badz) printf("BASE VALID: W(2,%d) > %llu\n",k,(unsigned long long)((k-1)*p+1));}
