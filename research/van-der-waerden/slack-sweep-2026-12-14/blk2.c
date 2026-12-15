#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
static u64 mp(u64 b,u64 e,u64 m){u64 r=1;b%=m;while(e){if(e&1)r=r*b%m;b=b*b%m;e>>=1;}return r;}
int main(int argc,char**argv){int k=atoi(argv[1]),c=atoi(argv[2]),a=atoi(argv[3]);u64 Q=atoll(argv[4]);
 char*s=calloc(Q+1,1);for(u64 i=2;i*i<=Q;i++)if(!s[i])for(u64 j=i*i;j<=Q;j+=i)s[j]=1;
 u64 best=0,cnt=0;
 for(u64 q=c+1;q<=Q;q+=c){ if(s[q])continue; u64 e=(q-1)/c; int ok=1;
  for(u64 v=0;v<q&&ok;v++){u64 vals[32];int nv=0;
    for(int i=0;i<k;i++){u64 x=(v+i)%q; if(!x)continue; u64 h=mp(x,e,q);int f=0;for(int j=0;j<nv;j++)if(vals[j]==h){f=1;break;} if(!f)vals[nv++]=h;}
    if(nv<a+1)ok=0;}
  if(ok){best=q;cnt++;}}
 printf("k=%d c=%d a=%d best=%llu n=%llu\n",k,c,a,best,cnt);}
