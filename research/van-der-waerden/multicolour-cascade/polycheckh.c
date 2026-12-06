// brute force: every k-term AP mod q (all d=1..q-1, all a) must contain all h colours. usage: polycheckh file k h
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int c,char**v){FILE*f=fopen(v[1],"r");int k=atoi(v[2]),h=atoi(v[3]);static char s[5000000];if(fscanf(f,"%s",s)!=1)return 1;long q=strlen(s);
 long bad=0,tot=0; int full=(1<<h)-1;
 #pragma omp parallel for reduction(+:bad,tot) schedule(dynamic,16)
 for(long d=1;d<q;d++) for(long a=0;a<q;a++){int seen=0;long x=a;for(int j=0;j<k;j++){seen|=1<<(s[x]-'0');x+=d;if(x>=q)x-=q;}tot++;if(seen!=full)bad++;}
 printf("q=%ld k=%d h=%d progressions=%ld missing-a-colour=%ld\n",q,k,h,tot,bad);}
