#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#define MX 1040
#define MP 90000
static unsigned long long s;static double U(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>11)*(1.0/9007199254740992.0);}static double G(){return sqrt(-2*log(U()+1e-300))*cos(6.283185307179586*U());}
static int N,np,I[MP],J[MP];static double tgt[1025],mx,EE;typedef double V[MX*4];static double q[MP];
static void nrm(double*x){for(int i=0;i<N;i++){double r=0;for(int c=0;c<4;c++)r+=x[4*i+c]*x[4*i+c];r=1/sqrt(r);for(int c=0;c<4;c++)x[4*i+c]*=r;}}
static double full(double*x){double m=-1;for(int i=0;i<N;i++){double*a=x+4*i;for(int j=i+1;j<N;j++){double v=a[0]*x[4*j]+a[1]*x[4*j+1]+a[2]*x[4*j+2]+a[3]*x[4*j+3];m=v>m?v:m;}}return m;}
static void list(double*x,double cut){np=0;for(int i=0;i<N;i++){double*a=x+4*i;for(int j=i+1;j<N;j++){double v=a[0]*x[4*j]+a[1]*x[4*j+1]+a[2]*x[4*j+2]+a[3]*x[4*j+3];if(v>cut&&np<MP){I[np]=i;J[np++]=j;}}}}
static double f(double*x,double b,double*g){static V u;static double nr[MX];
 for(int i=0;i<N;i++){double r=0;for(int c=0;c<4;c++)r+=x[4*i+c]*x[4*i+c];r=sqrt(r);nr[i]=r;for(int c=0;c<4;c++)u[4*i+c]=x[4*i+c]/r;}
 mx=-2;for(int p=0;p<np;p++){double*a=u+4*I[p],*d=u+4*J[p];q[p]=a[0]*d[0]+a[1]*d[1]+a[2]*d[2]+a[3]*d[3];mx=q[p]>mx?q[p]:mx;}
 memset(g,0,N*32);double Z=0,cut=mx-28/b;for(int p=0;p<np;p++)if(q[p]>cut){double w=exp(b*(q[p]-mx));Z+=w;double*a=g+4*I[p],*d=g+4*J[p],*ua=u+4*I[p],*ud=u+4*J[p];for(int c=0;c<4;c++){a[c]+=w*ud[c];d[c]+=w*ua[c];}}
 for(int i=0;i<N;i++){double t=0;for(int c=0;c<4;c++){g[4*i+c]/=Z;t+=g[4*i+c]*u[4*i+c];}for(int c=0;c<4;c++)g[4*i+c]=(g[4*i+c]-t*u[4*i+c])/nr[i];}return mx+log(Z)/b;}
#define H 10
static void opt(double*x,double b,int it){static V g,g2,x2,p,S[H],Y[H];double rho[H],al[H];int cnt=0,n=4*N;nrm(x);list(x,EE-1.1*(1-EE));double F=f(x,b,g);
 for(int t=0;t<it;t++){if(t%30==29){nrm(x);list(x,EE-1.1*(1-EE));F=f(x,b,g);cnt=0;}
  memcpy(p,g,n*8);int h=cnt<H?cnt:H;
  for(int r=0;r<h;r++){int z=(cnt-1-r)%H;double v=0;for(int i=0;i<n;i++)v+=S[z][i]*p[i];al[z]=v*rho[z];for(int i=0;i<n;i++)p[i]-=al[z]*Y[z][i];}
  double gm;if(h){int z=(cnt-1)%H;double y=0;for(int i=0;i<n;i++)y+=Y[z][i]*Y[z][i];gm=1/(rho[z]*y);}else{double y=0;for(int i=0;i<n;i++)y+=g[i]*g[i];gm=.3/(b*sqrt(y)+1e-12);}
  for(int i=0;i<n;i++)p[i]*=gm;for(int r=h-1;r>=0;r--){int z=(cnt-1-r)%H;double v=0;for(int i=0;i<n;i++)v+=Y[z][i]*p[i];v=al[z]-v*rho[z];for(int i=0;i<n;i++)p[i]+=v*S[z][i];}
  double gp=0,pm=0;for(int i=0;i<n;i++){gp+=g[i]*p[i];pm=fabs(p[i])>pm?fabs(p[i]):pm;}if(gp<=0){cnt=0;if(!h)break;continue;}if(pm>.05)for(int i=0;i<n;i++)p[i]*=.05/pm,gp=gp;if(pm>.05)gp*=.05/pm;
  double st=1,F2=0;int ok=0;for(int r=0;r<10;r++){for(int i=0;i<n;i++)x2[i]=x[i]-st*p[i];F2=f(x2,b,g2);if(F2<=F-1e-4*st*gp){ok=1;break;}st*=.4;}
  if(!ok){if(!h)break;cnt=0;continue;}int z=cnt%H;double sy=0;for(int i=0;i<n;i++){S[z][i]=x2[i]-x[i];Y[z][i]=g2[i]-g[i];sy+=S[z][i]*Y[z][i];}if(sy>1e-300){rho[z]=1/sy;cnt++;}
  double dF=F-F2;memcpy(x,x2,n*8);memcpy(g,g2,n*8);F=F2;if(dF<1e-13)break;}
 nrm(x);mx=full(x);}
static void hole(double*x,int n,double*o,int T){double b=9;for(int t=0;t<T;t++){double h[4],r=0;for(int c=0;c<4;c++){h[c]=G();r+=h[c]*h[c];}r=1/sqrt(r);double m=-2;for(int c=0;c<4;c++)h[c]*=r;for(int i=0;i<n&&m<b;i++){double v=0;for(int c=0;c<4;c++)v+=h[c]*x[4*i+c];m=v>m?v:m;}if(m<b){b=m;memcpy(o,h,32);}}}
static double relax(double*x,double w,int deep){opt(x,8*w,50);opt(x,40*w,80);opt(x,200*w,100);if(deep){opt(x,1000*w,200);opt(x,5000*w,200);opt(x,3e4*w,200);}return mx;}
int main(int c,char**v){s=atoll(v[1])*0x9E3779B97F4A7C15ULL+1;double T=atof(v[2]);int dlo=atoi(v[3]),dhi=atoi(v[4]),IT=atoi(v[5]);
 FILE*e=fopen("tgt.txt","r");for(int i=0;i<1025;i++)if(fscanf(e,"%lf",tgt+i)!=1)return 1;fclose(e);static char nm[999][40];int Ns[999],ns=0;e=fopen("starts/list.txt","r");while(fscanf(e,"%39s %d",nm[ns],Ns+ns)==2)ns++;fclose(e);
 static V x,y,z;time_t t0=time(0);long runs=0,hits=0;while(time(0)-t0<T){int a=(int)(U()*ns),dl=dlo+(int)(U()*(dhi-dlo+1));int N0=Ns[a];if(N0+dl>1024)continue;e=fopen(nm[a],"r");for(int i=0;i<4*N0;i++)if(fscanf(e,"%lf",x+i)!=1)return 2;fclose(e);
  N=N0;for(int t=0;t<-dl;t++){int i=(int)(U()*N);memcpy(x+4*i,x+4*(N-1),32);N--;}for(int t=0;t<dl;t++){hole(x,N,x+4*N,4000);N++;}
  double E=tgt[N],w=1/(1-E);EE=E;double cur;if(dl<=0){opt(x,300*w,200);opt(x,3000*w,200);cur=mx;}else cur=relax(x,w,0);double c0=cur;runs++;int lim=IT;
  for(int t=0;t<lim&&time(0)-t0<T;t++){if(t>10&&cur>E+.0035)break;if(t>30&&cur>E+.0012)break;memcpy(y,x,N*32);
   // most crowded points are preferred for removal
   int r=U()<.7?1:2;for(int h=0;h<r;h++){int bi=(int)(U()*N);if(U()<.7){int bc=-1;for(int tr=0;tr<12;tr++){int i=(int)(U()*N),cc=0;for(int j=0;j<N;j++){double q=0;for(int u=0;u<4;u++)q+=y[4*i+u]*y[4*j+u];cc+=j!=i&&q>cur-.02*(1-cur);}if(cc>bc){bc=cc;bi=i;}}}
    double o[4];memcpy(y+4*bi,y+4*(N-1),32);hole(y,N-1,o,U()<.5?300:3000);memcpy(y+4*(N-1),o,32);}
   double m=relax(y,w,0);if(m<cur-1e-8){cur=m;memcpy(x,y,N*32);lim=t+IT;}}
  if(cur<E+3e-4){memcpy(z,x,N*32);cur=relax(z,w*25,1);}
  fprintf(stderr,"%s d%+d N=%d first %+.2e last %+.2e\n",nm[a],dl,N,c0-E,cur-E);
  if(cur<E-1e-8){hits++;for(int n=N;n>0&&tgt[n]>cur;n--)tgt[n]=cur;char fn[60];sprintf(fn,"relout/%d_%s_%ld.txt",N,v[1],hits);FILE*o=fopen(fn,"w");for(int i=0;i<N;i++)fprintf(o,"%.17g,%.17g,%.17g,%.17g\n",z[4*i],z[4*i+1],z[4*i+2],z[4*i+3]);fclose(o);printf("HIT N=%d from %s %+d cos=%.12f gain=%.2e\n",N,nm[a],dl,cur,E-cur);fflush(stdout);}}
 printf("runs %ld hits %ld\n",runs,hits);}
