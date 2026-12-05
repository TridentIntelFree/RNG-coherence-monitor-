/* Cyclic insertion search.
   A colouring of [0,2m) of the form L = A.A (block A of length m written twice).
   Step: insert one new residue at a random place inside A (m -> m+1), then repair with
   tabu search where a move recolours residue s, i.e. BOTH copies L[s] and L[s+m] at once.
   Objective: number of monochromatic 3-APs in L. Each success adds 2 to the length.
   Usage: cyc <start.cert (length 2m, periodic)> <r> <seconds> <seed> <outprefix> */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static int m, n, r; static unsigned char *A, *L; static long *tabu;
static int *BA,*BD,nb,bcap; static unsigned long long rng;
static inline unsigned rnd(void){ rng^=rng<<13; rng^=rng>>7; rng^=rng<<17; return (unsigned)(rng>>11); }
static void addap(int a,int d){ if(nb==bcap){bcap*=2;BA=realloc(BA,bcap*sizeof(int));BD=realloc(BD,bcap*sizeof(int));} BA[nb]=a;BD[nb]=d;nb++; }
static void drop_x(int x){ for(int i=0;i<nb;){ int a=BA[i],d=BD[i]; if(a==x||a+d==x||a+2*d==x){BA[i]=BA[nb-1];BD[i]=BD[nb-1];nb--;} else i++; } }
static void add_x(int x){ int col=L[x];
  for(int d=1;x+2*d<n;d++) if(L[x+d]==col&&L[x+2*d]==col) addap(x,d);
  for(int d=1;x-d>=0&&x+d<n;d++) if(L[x-d]==col&&L[x+d]==col) addap(x-d,d);
  for(int d=1;x-2*d>=0;d++) if(L[x-d]==col&&L[x-2*d]==col) addap(x-2*d,d); }
static void build(void){ n=2*m; for(int i=0;i<m;i++){L[i]=A[i];L[i+m]=A[i];}
  nb=0; for(int i=0;i<n;i++) for(int d=1;i+2*d<n;d++) if(L[i]==L[i+d]&&L[i]==L[i+2*d]) addap(i,d); }
static void setres(int s,int col){ /* recolour residue s (both copies) keeping the bad list exact */
  drop_x(s); drop_x(s+m); A[s]=L[s]=L[s+m]=(unsigned char)col; add_x(s);
  /* add_x(s+m) would double-add triples containing both s and s+m; only (s, s+m/2, s+m) when m even */
  int col2=L[s+m]; int x=s+m;
  for(int d=1;x+2*d<n;d++) if(L[x+d]==col2&&L[x+2*d]==col2) addap(x,d);
  for(int d=1;x-d>=0&&x+d<n;d++) if(L[x-d]==col2&&L[x+d]==col2 && x-d!=s) addap(x-d,d);
  for(int d=1;x-2*d>=0;d++) if(L[x-d]==col2&&L[x-2*d]==col2 && x-2*d!=s) addap(x-2*d,d); }
/* new bad count through residue s if it took colour col, for all col at once */
static void through_res(int s,int *cnt){
  memset(cnt,0,sizeof(int)*r);
  int xs[2]={s,s+m};
  for(int q=0;q<2;q++){ int x=xs[q];
    for(int d=1;x+2*d<n;d++){ int y=x+d,z=x+2*d; if(y==s||y==s+m||z==s||z==s+m) continue; if(L[y]==L[z]) cnt[L[y]]++; }
    for(int d=1;x-d>=0&&x+d<n;d++){ int y=x-d,z=x+d; if(y==s||y==s+m||z==s||z==s+m) continue; if(L[y]==L[z]) cnt[L[y]]++; }
    for(int d=1;x-2*d>=0;d++){ int y=x-d,z=x-2*d; if(y==s||y==s+m||z==s||z==s+m) continue; if(L[y]==L[z]) cnt[L[y]]++; } }
  if(m%2==0){ int mid=s+m/2; cnt[L[mid]]++; }   /* the triple (s, s+m/2, s+m) */
}
static long full_bad(void){ long b=0; for(int i=0;i<n;i++) for(int d=1;i+2*d<n;d++) if(L[i]==L[i+d]&&L[i]==L[i+2*d]) b++; return b; }
int main(int argc,char**argv){
  if(argc<6) return 1;
  r=atoi(argv[2]); double secs=atof(argv[3]); rng=strtoull(argv[4],0,10)*2654435761ULL+99; const char*pre=argv[5];
  A=calloc(1<<16,1); L=calloc(1<<17,1); tabu=calloc(1<<16,sizeof(long)); bcap=4096; BA=malloc(bcap*4); BD=malloc(bcap*4);
  unsigned char *best=calloc(1<<16,1); int bestm;
  FILE*f=fopen(argv[1],"r"); int len=0,ch; unsigned char *tmp=calloc(1<<17,1);
  while((ch=fgetc(f))!=EOF) if(ch>='a'&&ch<='z') tmp[len++]=ch-'a'; fclose(f);
  m=len/2; for(int i=0;i<m;i++){ if(tmp[i]!=tmp[i+m]){fprintf(stderr,"not periodic at %d\n",i);return 1;} A[i]=tmp[i]; }
  build(); if(nb){fprintf(stderr,"start has %d bad\n",nb);return 1;}
  memcpy(best,A,m); bestm=m; fprintf(stderr,"start block m=%d (length %d) r=%d\n",m,2*m,r);
  int *cnt=malloc(sizeof(int)*r); clock_t t0=clock(); long it=0;
  while((double)(clock()-t0)/CLOCKS_PER_SEC<secs){
    /* insert a new residue at random place k */
    memcpy(A,best,bestm); m=bestm; int k=rnd()%(m+1);
    memmove(A+k+1,A+k,m-k); A[k]=rnd()%r; m++; memset(tabu,0,sizeof(long)*m); build();
    long steps=0,limit=3000000;
    while(nb>0 && steps<limit && (double)(clock()-t0)/CLOCKS_PER_SEC<secs){
      steps++; it++;
      int i=rnd()%nb; int a=BA[i],d=BD[i]; int pos[3]={a%m,(a+d)%m,(a+2*d)%m};
      int bs=-1,bc=-1; long bd=1L<<40; int nt=0;
      if(rnd()%100<2){ bs=pos[rnd()%3]; bc=rnd()%r; if(bc==A[bs]) bc=(bc+1)%r; }
      else for(int q=0;q<3;q++){ int s=pos[q]; if(q&&pos[q]==pos[q-1]) continue; through_res(s,cnt); int cur=A[s];
        for(int col=0;col<r;col++){ if(col==cur) continue; long dl=cnt[col]-cnt[cur];
          if(tabu[s]>it && nb+dl!=0) continue;
          if(dl<bd){bd=dl;bs=s;bc=col;nt=1;} else if(dl==bd){nt++; if(rnd()%nt==0){bs=s;bc=col;}} } }
      if(bs<0) continue;
      setres(bs,bc); tabu[bs]=it+2+rnd()%7;
    }
    if(nb==0 && full_bad()==0){
      memcpy(best,A,m); bestm=m;
      char fn[256]; sprintf(fn,"%s_%d.cert",pre,2*m); FILE*g=fopen(fn,"w"); for(int i=0;i<2*m;i++) fputc('a'+L[i],g); fputc('\n',g); fclose(g);
      fprintf(stderr,"  block %d -> length %d (t=%.0fs)\n",m,2*m,(double)(clock()-t0)/CLOCKS_PER_SEC);
    }
  }
  fprintf(stderr,"done best length %d steps %ld\n",2*bestm,it); return 0;
}
