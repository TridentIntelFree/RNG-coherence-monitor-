// independent brute force: every k-term AP mod q (d=1..q-1, all a) must contain all 3 colours
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char**argv){FILE*f=fopen(argv[1],"r");int k=atoi(argv[2]);static char s[3000000];if(fscanf(f,"%s",s)!=1)return 1;long q=strlen(s);
 long bad=0,tot=0;
 #pragma omp parallel for reduction(+:bad,tot) schedule(dynamic,16)
 for(long d=1;d<q;d++) for(long a=0;a<q;a++){int seen=0;long x=a;for(int j=0;j<k;j++){seen|=1<<(s[x]-'0');x+=d;if(x>=q)x-=q;}tot++;if(seen!=7)bad++;}
 printf("q=%ld k=%d progressions=%ld missing-a-colour=%ld\n",q,k,tot,bad);}
