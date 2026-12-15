#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
static double energy_grad(int n,const double*x,double*g){double E=0; if(g)memset(g,0,sizeof(double)*3*n);
 for(int i=0;i<n;i++){double xi=x[3*i],yi=x[3*i+1],zi=x[3*i+2],gx=0,gy=0,gz=0;
  for(int j=i+1;j<n;j++){double dx=xi-x[3*j],dy=yi-x[3*j+1],dz=zi-x[3*j+2];double r2=dx*dx+dy*dy+dz*dz;double ir=1.0/sqrt(r2);E+=ir;
   if(g){double f=ir*ir*ir;gx-=f*dx;gy-=f*dy;gz-=f*dz;g[3*j]+=f*dx;g[3*j+1]+=f*dy;g[3*j+2]+=f*dz;}}
  if(g){g[3*i]+=gx;g[3*i+1]+=gy;g[3*i+2]+=gz;}}
 return E;}
static void normalize(int n,double*x){for(int i=0;i<n;i++){double r=sqrt(x[3*i]*x[3*i]+x[3*i+1]*x[3*i+1]+x[3*i+2]*x[3*i+2]);x[3*i]/=r;x[3*i+1]/=r;x[3*i+2]/=r;}}
static void project(int n,const double*x,double*g){for(int i=0;i<n;i++){double d=g[3*i]*x[3*i]+g[3*i+1]*x[3*i+1]+g[3*i+2]*x[3*i+2];g[3*i]-=d*x[3*i];g[3*i+1]-=d*x[3*i+1];g[3*i+2]-=d*x[3*i+2];}}
/* L-BFGS on the product of spheres (retraction = renormalize). returns energy */
static double lbfgs(int n,double*x,int maxit,double gtol){int D=3*n,M=8;
 double *g=malloc(8*D),*s=malloc(8*D*M),*y=malloc(8*D*M),*rho=malloc(8*M),*al=malloc(8*M),*d=malloc(8*D),*xn=malloc(8*D),*gn=malloc(8*D);
 normalize(n,x);double E=energy_grad(n,x,g);project(n,x,g);int k=0,head=0;
 for(int it=0;it<maxit;it++){double gn2=0;for(int i=0;i<D;i++)gn2+=g[i]*g[i]; if(sqrt(gn2/n)<gtol)break;
  for(int i=0;i<D;i++)d[i]=-g[i];
  int m=k<M?k:M;
  for(int t=0;t<m;t++){int idx=(head-1-t+M)%M;double a=0;for(int i=0;i<D;i++)a+=s[idx*D+i]*d[i];a*=rho[idx];al[idx]=a;for(int i=0;i<D;i++)d[i]-=a*y[idx*D+i];}
  if(m){int idx=(head-1+M)%M;double sy=0,yy=0;for(int i=0;i<D;i++){sy+=s[idx*D+i]*y[idx*D+i];yy+=y[idx*D+i]*y[idx*D+i];}for(int i=0;i<D;i++)d[i]*=sy/yy;}
  else {double sc=0.01/sqrt(gn2+1e-300);for(int i=0;i<D;i++)d[i]*=sc*sqrt(n);}
  for(int t=m-1;t>=0;t--){int idx=(head-1-t+M)%M;double b=0;for(int i=0;i<D;i++)b+=y[idx*D+i]*d[i];b*=rho[idx];for(int i=0;i<D;i++)d[i]+=s[idx*D+i]*(al[idx]-b);}
  double dg=0;for(int i=0;i<D;i++)dg+=d[i]*g[i]; if(dg>=0){for(int i=0;i<D;i++)d[i]=-g[i]*0.01;dg=-gn2*0.01;k=0;}
  double step=1,En=0;
  for(int ls=0;ls<30;ls++){for(int i=0;i<D;i++)xn[i]=x[i]+step*d[i];normalize(n,xn);En=energy_grad(n,xn,gn);if(En<=E+1e-4*step*dg)break;step*=0.5;}
  if(En>E){break;}
  project(n,xn,gn);
  int idx=head;double sy=0;for(int i=0;i<D;i++){s[idx*D+i]=xn[i]-x[i];y[idx*D+i]=gn[i]-g[i];sy+=s[idx*D+i]*y[idx*D+i];}
  if(sy>1e-20){rho[idx]=1.0/sy;head=(head+1)%M;k++;}
  memcpy(x,xn,8*D);memcpy(g,gn,8*D);E=En;}
 free(g);free(s);free(y);free(rho);free(al);free(d);free(xn);free(gn);return E;}
static int readpts(const char*fn,double**x){FILE*f=fopen(fn,"r");int cap=1024,n=0;double*a=malloc(8*3*cap);
 while(fscanf(f,"%lf %lf %lf",&a[3*n],&a[3*n+1],&a[3*n+2])==3){n++;if(n==cap){cap*=2;a=realloc(a,8*3*cap);}}fclose(f);*x=a;return n;}
