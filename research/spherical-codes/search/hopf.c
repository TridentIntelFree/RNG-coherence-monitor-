// symmetric spherical code search: cyclic group Z_m acting by rotations on planes, k seed points
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#define MD 32
#define MN 1040
static double eff[33][1025];
static unsigned long long s;static double U(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>11)*(1.0/9007199254740992.0);}
static double G(){return sqrt(-2*log(U()+1e-300))*cos(6.283185307179586*U());}
static int d,m,k,N,a[16],sg;
static double C[MN][16],S[MN][16],sgn[MN];
static double Y[MD][MN];
static void setup(){for(int j=0;j<m;j++){for(int p=0;p<d/2;p++){double t=6.283185307179586*((long)a[p]*j%m)/m;C[j][p]=cos(t);S[j][p]=sin(t);}sgn[j]=(sg&&(j&1))?-1:1;}}
static double maxc;
static double f(const double*x,double b,double*g){
  static double u[MD*512],nr[1024];
  for(int i=0;i<k;i++){double r=0;for(int c=0;c<d;c++)r+=x[i*d+c]*x[i*d+c];r=sqrt(r);nr[i]=r;for(int c=0;c<d;c++)u[i*d+c]=x[i*d+c]/r;}
  for(int l=0;l<k;l++)for(int p=0;p<d/2;p++){double A=u[l*d+2*p],B=u[l*d+2*p+1];double*y0=Y[2*p]+l*m,*y1=Y[2*p+1]+l*m;for(int j=0;j<m;j++){y0[j]=C[j][p]*A-S[j][p]*B;y1[j]=S[j][p]*A+C[j][p]*B;}}
  if(d&1)for(int l=0;l<k;l++)for(int j=0;j<m;j++)Y[d-1][l*m+j]=sgn[j]*u[l*d+d-1];
  static double P[512*MN/8+MN*512];double mx=-2;
  for(int i=0;i<k;i++){double*q=P+(long)i*N;memset(q,0,N*sizeof(double));for(int c=0;c<d;c++){double v=u[i*d+c];double*y=Y[c];for(int n=0;n<N;n++)q[n]+=v*y[n];}q[i*m]=-9;for(int n=0;n<N;n++)mx=q[n]>mx?q[n]:mx;}
  maxc=mx;double Z=0;memset(g,0,k*d*sizeof(double));
  double cut=mx-30/b;
  for(int i=0;i<k;i++){double*q=P+(long)i*N;double*gi=g+i*d;for(int n=0;n<N;n++)if(q[n]>cut){double w=exp(b*(q[n]-mx));Z+=w;for(int c=0;c<d;c++)gi[c]+=w*Y[c][n];}}
  for(int i=0;i<k;i++){double t=0;for(int c=0;c<d;c++){g[i*d+c]*=2/Z;t+=g[i*d+c]*u[i*d+c];}for(int c=0;c<d;c++)g[i*d+c]=(g[i*d+c]-t*u[i*d+c])/nr[i];}
  return mx+log(Z)/b;
}
#define H 8
static void lbfgs(double*x,double b,int it){
  int n=k*d;static double g[MD*512],g2[MD*512],x2[MD*512],p[MD*512],SS[H][MD*512],YY[H][MD*512];double rho[H],al[H];int cnt=0;
  double F=f(x,b,g);
  for(int t=0;t<it;t++){
    memcpy(p,g,n*8);int h=cnt<H?cnt:H;
    for(int q=0;q<h;q++){int z=(cnt-1-q)%H;double v=0;for(int i=0;i<n;i++)v+=SS[z][i]*p[i];al[z]=v*rho[z];for(int i=0;i<n;i++)p[i]-=al[z]*YY[z][i];}
    double gm;if(h){int z=(cnt-1)%H;double yy=0;for(int i=0;i<n;i++)yy+=YY[z][i]*YY[z][i];gm=1/(rho[z]*yy);}else{double gg=0;for(int i=0;i<n;i++)gg+=g[i]*g[i];gm=0.3/(b*sqrt(gg)+1e-12);}
    for(int i=0;i<n;i++)p[i]*=gm;
    for(int q=h-1;q>=0;q--){int z=(cnt-1-q)%H;double v=0;for(int i=0;i<n;i++)v+=YY[z][i]*p[i];v=al[z]-v*rho[z];for(int i=0;i<n;i++)p[i]+=v*SS[z][i];}
    double gp=0;for(int i=0;i<n;i++)gp+=g[i]*p[i];if(gp<=0){cnt=0;if(!h)break;continue;}
    double st=1,F2;int ok=0;for(int r=0;r<12;r++){for(int i=0;i<n;i++)x2[i]=x[i]-st*p[i];F2=f(x2,b,g2);if(F2<=F-1e-4*st*gp){ok=1;break;}st*=0.4;}
    if(!ok){if(!h)break;cnt=0;continue;}
    int z=cnt%H;double sy=0;for(int i=0;i<n;i++){SS[z][i]=x2[i]-x[i];YY[z][i]=g2[i]-g[i];sy+=SS[z][i]*YY[z][i];}
    if(sy>1e-300){rho[z]=1/sy;cnt++;}
    double dF=F-F2;memcpy(x,x2,n*8);memcpy(g,g2,n*8);F=F2;if(dF<1e-15)break;
  }
}
int main(int c,char**v){
  s=atoll(v[1])*0x9E3779B97F4A7C15ULL+1;double T=atof(v[2]);int d0=atoi(v[3]),d1=atoi(v[4]),Nmin=atoi(v[5]),Nmax=atoi(v[6]);
  FILE*e=fopen("eff.txt","r");for(int D=3;D<33;D++)for(int n=0;n<1025;n++)if(fscanf(e,"%lf",&eff[D][n])!=1)return 1;
  static double x[MD*512],g[MD*512];static float best[33][1025];for(int i=0;i<33;i++)for(int j=0;j<1025;j++)best[i][j]=9;
  time_t t0=time(0);long tries=0,hits=0;
  while(time(0)-t0<T){
    d=d0+(int)(U()*(d1-d0+1));N=Nmin+(int)(U()*(Nmax-Nmin+1));
    // choose m dividing N, m>=3, with k<=60
    int dv[64],nd=0;for(int q=3;q<=N;q++)if(N%q==0&&N/q<=110)dv[nd++]=q;if(!nd)continue;
    m=dv[(int)(U()*nd)];k=N/m;
    a[0]=1;{int r=(int)(U()*3);a[1]=(m%2==0&&r)?(1+m/2)%m:1;}sg=(d&1)&&m%2==0&&U()<.5;
    setup();for(int i=0;i<k*d;i++)x[i]=G();
    double E=eff[d][N];
    double b=20;for(int q=0;q<5;q++){lbfgs(x,b,40);b*=3;}
    f(x,b,g);tries++;
    if(maxc<E+0.02){for(int q=0;q<9;q++){lbfgs(x,b,150);b*=3.2;}f(x,b,g);}
    if(maxc-E<best[d][N])best[d][N]=maxc-E;
    if(maxc<E-1e-10){hits++;eff[d][N]=maxc;printf("HIT d=%d N=%d m=%d k=%d cos=%.12f old=%.12f gain=%.3e sg=%d a=",d,N,m,k,maxc,E,E-maxc,sg);for(int p=0;p<d/2;p++)printf("%d,",a[p]);printf(" x=");for(int i=0;i<k*d;i++)printf("%.15g ",x[i]);puts("");fflush(stdout);}
  }
  printf("tries %ld hits %ld\n",tries,hits);
  for(int D=d0;D<=d1;D++){int near=0,tie=0,tot=0;for(int n=Nmin;n<=Nmax;n++)if(best[D][n]<5){tot++;near+=best[D][n]<0.005;tie+=fabs(best[D][n])<1e-7;}printf("d=%d cells touched %d within .005: %d ties %d\n",D,tot,near,tie);}
}
