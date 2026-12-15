/* Ouroboric cycle search: alternate FOCUS moves (perturb a cap of dots around a flaw = dot with !=6 neighbours)
   and UNITY moves (small whole-sphere shake), relax with L-BFGS, keep if lower. */
#include "th.h"
#include <time.h>
static double rnd(){return rand()/(RAND_MAX+1.0);}
static double gauss(){double u=rnd()+1e-12,v=rnd();return sqrt(-2*log(u))*cos(6.283185307179586*v);}
/* neighbour count via k-nearest with distance threshold */
static void coordination(int n,const double*x,int*cn){double a=sqrt(8*3.14159265/(sqrt(3)*n)); double th=1.25*a; 
 for(int i=0;i<n;i++){cn[i]=0;for(int j=0;j<n;j++){if(i==j)continue;double dx=x[3*i]-x[3*j],dy=x[3*i+1]-x[3*j+1],dz=x[3*i+2]-x[3*j+2];if(dx*dx+dy*dy+dz*dz<th*th)cn[i]++;}}}
int main(int argc,char**argv){double*x;int n=readpts(argv[1],&x);double tl=atof(argv[2]);srand(atoi(argv[3]));const char*out=argv[4];
 double best=lbfgs(n,x,3000,1e-8);double*cur=malloc(8*3*n),*tr=malloc(8*3*n);memcpy(cur,x,8*3*n);double Ec=best;
 int*cn=malloc(4*n);clock_t t0=clock();long it=0;int acc=0;
 fprintf(stderr,"start %.7f\n",best);
 while((double)(clock()-t0)/CLOCKS_PER_SEC<tl){it++;memcpy(tr,cur,8*3*n);
  double a=sqrt(8*3.14159265/(sqrt(3)*n));
  if(it%2){ /* focus: around a flaw */
   coordination(n,tr,cn);int c=-1,tries=0;do{c=rand()%n;tries++;}while(cn[c]==6&&tries<5*n);
   double R=a*(1.5+3*rnd());double amp=a*(0.2+0.5*rnd());
   for(int i=0;i<n;i++){double dx=tr[3*i]-tr[3*c],dy=tr[3*i+1]-tr[3*c+1],dz=tr[3*i+2]-tr[3*c+2];if(dx*dx+dy*dy+dz*dz<R*R){tr[3*i]+=amp*gauss();tr[3*i+1]+=amp*gauss();tr[3*i+2]+=amp*gauss();}}
  } else { /* unity: whole-sphere small shake */
   double amp=a*(0.05+0.15*rnd());for(int i=0;i<3*n;i++)tr[i]+=amp*gauss();}
  double E=lbfgs(n,tr,3000,1e-7);
  if(E<Ec-1e-7){memcpy(cur,tr,8*3*n);Ec=E;acc++;}
  if(Ec<best-1e-7){best=Ec;FILE*f=fopen(out,"w");for(int i=0;i<n;i++)fprintf(f,"%.17g %.17g %.17g\n",cur[3*i],cur[3*i+1],cur[3*i+2]);fclose(f);
    fprintf(stderr,"it %ld t=%.0fs NEW BEST %.7f\n",it,(double)(clock()-t0)/CLOCKS_PER_SEC,best);}
 }
 printf("%d best %.7f iters %ld accepted %d\n",n,best,it,acc);}
