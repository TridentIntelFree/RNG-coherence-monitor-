#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned __int128 u128;
static uint64_t pw(uint64_t a,uint64_t e,uint64_t m){uint64_t r=1;a%=m;while(e){if(e&1)r=(u128)r*a%m;a=(u128)a*a%m;e>>=1;}return r;}
static int jac(uint64_t a,uint64_t n){int t=1; a%=n; while(a){while(!(a&1)){a>>=1; uint64_t r=n&7; if(r==3||r==5)t=-t;} uint64_t tmp=a;a=n;n=tmp; if((a&3)==3&&(n&3)==3)t=-t; a%=n;} return n==1?t:0;}
int main(int c,char**v){uint64_t P=strtoull(v[1],0,10),s=88172645463325252ULL; long dis=0;
 for(int i=0;i<1000000;i++){s^=s<<13;s^=s>>7;s^=s<<17; uint64_t y=1+s%(P-1); int e=pw(y,(P-1)/2,P)==1?1:-1; if(e!=jac(y,P)) dis++;}
 printf("P=%llu: Jacobi vs Euler disagreements on 1e6 random y: %ld\n",(unsigned long long)P,dis);}
