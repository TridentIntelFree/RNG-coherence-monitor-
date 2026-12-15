#include "th.h"
static double rnd(){return rand()/(RAND_MAX+1.0);}
int main(int c,char**v){int n=atoi(v[1]),R=atoi(v[2]);srand(atoi(v[3]));double*x=malloc(8*3*n),*b=malloc(8*3*n);double best=1e300;
 for(int r=0;r<R;r++){for(int i=0;i<n;i++){double z=2*rnd()-1,p=6.283185307*rnd(),s=sqrt(1-z*z);x[3*i]=s*cos(p);x[3*i+1]=s*sin(p);x[3*i+2]=z;}
  double E=lbfgs(n,x,5000,1e-9);if(E<best){best=E;memcpy(b,x,8*3*n);}}
 FILE*f=fopen(v[4],"w");for(int i=0;i<n;i++)fprintf(f,"%.17g %.17g %.17g\n",b[3*i],b[3*i+1],b[3*i+2]);fclose(f);printf("%d %.7f\n",n,best);}
