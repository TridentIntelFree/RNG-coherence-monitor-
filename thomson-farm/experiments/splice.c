/* cut-and-splice: pool of layouts; child = A's dots on one side of a random plane through the centre + B's (randomly rotated)
   dots on the other side, count fixed by moving the plane; relax; replace the worst parent if lower and new. */
#include "th.h"
#include <time.h>
static double rnd(){return rand()/(RAND_MAX+1.0);}
static void randrot(double R[9]){double q0=rnd()*2-1,q1=rnd()*2-1,q2=rnd()*2-1,q3=rnd()*2-1,n=sqrt(q0*q0+q1*q1+q2*q2+q3*q3);q0/=n;q1/=n;q2/=n;q3/=n;
 R[0]=1-2*(q2*q2+q3*q3);R[1]=2*(q1*q2-q0*q3);R[2]=2*(q1*q3+q0*q2);R[3]=2*(q1*q2+q0*q3);R[4]=1-2*(q1*q1+q3*q3);R[5]=2*(q2*q3-q0*q1);R[6]=2*(q1*q3-q0*q2);R[7]=2*(q2*q3+q0*q1);R[8]=1-2*(q1*q1+q2*q2);}
static int cmpd(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return x<y?-1:x>y;}
int main(int argc,char**argv){int P=argc-4;double tl=atof(argv[1]);srand(atoi(argv[2]));const char*out=argv[3];
 double*pool[64];double E[64];int n=0;
 for(int i=0;i<P;i++){n=readpts(argv[4+i],&pool[i]);E[i]=lbfgs(n,pool[i],5000,1e-9);fprintf(stderr,"parent %d %.7f\n",i,E[i]);}
 double*c=malloc(8*3*n),*b=malloc(8*3*n),*key=malloc(8*n),*kb=malloc(8*n);clock_t t0=clock();long it=0;
 double best=1e300;for(int i=0;i<P;i++)if(E[i]<best)best=E[i];
 while((double)(clock()-t0)/CLOCKS_PER_SEC<tl){it++;int ia=rand()%P,ib=rand()%P;if(P>1)while(ib==ia)ib=rand()%P;
  double R[9];randrot(R);for(int i=0;i<n;i++){double*p=pool[ib]+3*i;b[3*i]=R[0]*p[0]+R[1]*p[1]+R[2]*p[2];b[3*i+1]=R[3]*p[0]+R[4]*p[1]+R[5]*p[2];b[3*i+2]=R[6]*p[0]+R[7]*p[1]+R[8]*p[2];}
  double z=2*rnd()-1,ph=6.2831853*rnd(),s=sqrt(1-z*z),nx=s*cos(ph),ny=s*sin(ph),nz=z;
  double*A=pool[ia];for(int i=0;i<n;i++){key[i]=A[3*i]*nx+A[3*i+1]*ny+A[3*i+2]*nz;kb[i]=b[3*i]*nx+b[3*i+1]*ny+b[3*i+2]*nz;}
  /* take A's top half by key (k dots) and B's bottom n-k dots by key, k random near n/2 */
  int k=n/2+(rand()%21-10); double*sa=malloc(8*n),*sb=malloc(8*n);memcpy(sa,key,8*n);memcpy(sb,kb,8*n);qsort(sa,n,8,cmpd);qsort(sb,n,8,cmpd);
  double ta=sa[n-k],tb=sb[n-k-1];int m=0;
  for(int i=0;i<n&&m<k;i++)if(key[i]>=ta){memcpy(c+3*m,A+3*i,24);m++;}
  for(int i=0;i<n&&m<n;i++)if(kb[i]<=tb){memcpy(c+3*m,b+3*i,24);m++;}
  free(sa);free(sb); if(m!=n)continue;
  double Ec=lbfgs(n,c,5000,1e-8);
  int w=0;for(int i=1;i<P;i++)if(E[i]>E[w])w=i; int dup=0;for(int i=0;i<P;i++)if(fabs(E[i]-Ec)<1e-6)dup=1;
  if(!dup&&Ec<E[w]){memcpy(pool[w],c,8*3*n);E[w]=Ec;}
  if(Ec<best-1e-7){best=Ec;FILE*f=fopen(out,"w");for(int i=0;i<n;i++)fprintf(f,"%.17g %.17g %.17g\n",c[3*i],c[3*i+1],c[3*i+2]);fclose(f);
   fprintf(stderr,"it %ld t=%.0fs NEW BEST %.7f\n",it,(double)(clock()-t0)/CLOCKS_PER_SEC,best);}
  if(it%200==0){double s2=0;for(int i=0;i<P;i++)s2+=E[i];fprintf(stderr,"it %ld pool mean %.4f best %.7f\n",it,s2/P,best);}
 }
 printf("best %.7f iters %ld\n",best,it);}
