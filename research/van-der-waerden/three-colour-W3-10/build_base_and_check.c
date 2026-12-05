#include <stdio.h>
#include <stdlib.h>
int main(){int p=11497,k=10;int n=(k-1)*p+1;char*b=malloc(n);
 char*qr=calloc(p,1);for(long x=1;x<p;x++)qr[(x*x)%p]=1;
 for(int i=0;i<n;i++) b[i]= (i%p)? (qr[i%p]?0:1) : ((i/p)&1);
 FILE*f=fopen("base10.txt","w");for(int i=0;i<n;i++)fputc('0'+b[i],f);fclose(f);
 long bad=0,cnt=0;
 for(int d=1;(long)d*(k-1)<n;d++) for(int a=0;a+(long)d*(k-1)<n;a++){cnt++;int c=b[a],j;for(j=1;j<k;j++) if(b[a+j*d]!=c)break; if(j==k){bad++; if(bad<5)printf("mono a=%d d=%d\n",a,d);}}
 printf("n=%d progressions=%ld monochromatic=%ld\n",n,cnt,bad);}
