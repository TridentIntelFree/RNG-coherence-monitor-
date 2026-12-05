/* Extend an AP-free r-colouring of [0,n) by one position at a time, repairing with
   tabu search over monochromatic 3-term APs. Usage:
     ext <start.cert> <r> <seconds> <seed> <outprefix>
   Writes <outprefix>_<len>.cert every time a longer valid colouring is reached. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int n, r, cap, P=0, NG=0, *SG, *SPI; /* symmetry group: multiplier and colour map */
static unsigned char *c;
static int *tabu;
static unsigned long long rng;
static int *BA,*BD,nb,bcap;
static void addap(int a,int d){ if(nb==bcap){bcap*=2;BA=realloc(BA,bcap*sizeof(int));BD=realloc(BD,bcap*sizeof(int));} BA[nb]=a;BD[nb]=d;nb++; }
static void drop_x(int x){ for(int i=0;i<nb;){ int a=BA[i],d=BD[i]; if(a==x||a+d==x||a+2*d==x){ BA[i]=BA[nb-1];BD[i]=BD[nb-1];nb--; } else i++; } }
static void add_x(int x){ int col=c[x];
  for(int d=1;x+2*d<n;d++) if(c[x+d]==col&&c[x+2*d]==col) addap(x,d);
  for(int d=1;x-d>=0&&x+d<n;d++) if(c[x-d]==col&&c[x+d]==col) addap(x-d,d);
  for(int d=1;x-2*d>=0;d++) if(c[x-d]==col&&c[x-2*d]==col) addap(x-2*d,d); }
static void rebuild(void){ nb=0; for(int i=0;i<n;i++) for(int d=1;i+2*d<n;d++) if(c[i]==c[i+d]&&c[i]==c[i+2*d]) addap(i,d); }
static void setc(int x,int col){ drop_x(x); c[x]=(unsigned char)col; add_x(x); }
static inline unsigned rnd(void){ rng^=rng<<13; rng^=rng>>7; rng^=rng<<17; return (unsigned)(rng>>11); }

/* cnt[col] = number of 3-APs through x whose other two members both have colour col */
static void through(int x, int *cnt){
  memset(cnt,0,sizeof(int)*r);
  for(int d=1; x+2*d<n; d++){ if(c[x+d]==c[x+2*d]) cnt[c[x+d]]++; }
  for(int d=1; x-d>=0 && x+d<n; d++){ if(c[x-d]==c[x+d]) cnt[c[x-d]]++; }
  for(int d=1; x-2*d>=0; d++){ if(c[x-d]==c[x-2*d]) cnt[c[x-d]]++; }
}

static void through_ex(int x,int ex,int *cnt){
  memset(cnt,0,sizeof(int)*r);
  for(int d=1; x+2*d<n; d++){ int y=x+d,z=x+2*d; if(y==ex||z==ex) continue; if(c[y]==c[z]) cnt[c[y]]++; }
  for(int d=1; x-d>=0 && x+d<n; d++){ int y=x-d,z=x+d; if(y==ex||z==ex) continue; if(c[y]==c[z]) cnt[c[y]]++; }
  for(int d=1; x-2*d>=0; d++){ int y=x-d,z=x-2*d; if(y==ex||z==ex) continue; if(c[y]==c[z]) cnt[c[y]]++; }
}
/* best paired move: x and y (|x-y| = P) both to the same colour. Returns delta in *bd, colour in *bc */
static int *cx_,*cy_;
static void pair_best(int x,int y,long *bd,int *bc){
  if(x>y){int t=x;x=y;y=t;}
  through_ex(x,y,cx_); through_ex(y,x,cy_);
  int zs[3],nz=0, D=y-x;
  if(D%2==0) zs[nz++]=x+D/2;            /* (x, mid, y) */
  if(y+D<n) zs[nz++]=y+D;               /* (x, y, y+D) */
  if(x-D>=0) zs[nz++]=x-D;              /* (x-D, x, y) */
  long cur=cx_[c[x]]+cy_[c[y]]; for(int k=0;k<nz;k++) if(c[x]==c[y]&&c[zs[k]]==c[x]) cur++;
  *bd=1L<<40; *bc=-1;
  for(int col=0;col<r;col++){ if(col==c[x]&&col==c[y]) continue;
    long nw=cx_[col]+cy_[col]; for(int k=0;k<nz;k++) if(c[zs[k]]==col) nw++;
    long dl=nw-cur; if(dl<*bd){*bd=dl;*bc=col;} }
}

/* general pair move: x -> col, y -> mapped colour pi[col] (pi==NULL means same colour) */
static void pair_best_map(int x,int y,const int *pi,long *bd,int *bc){
  if(x==y){*bc=-1;return;}
  int lo=x<y?x:y, hi=x<y?y:x, D=hi-lo;
  through_ex(x,y,cx_); through_ex(y,x,cy_);
  int zs[3],nz=0; if(D%2==0) zs[nz++]=lo+D/2; if(hi+D<n) zs[nz++]=hi+D; if(lo-D>=0) zs[nz++]=lo-D;
  long cur=cx_[c[x]]+cy_[c[y]]; for(int k=0;k<nz;k++) if(c[x]==c[y]&&c[zs[k]]==c[x]) cur++;
  *bd=1L<<40; *bc=-1;
  for(int col=0;col<r;col++){ int cy2=pi?pi[col]:col; if(col==c[x]&&cy2==c[y]) continue;
    long nw=cx_[col]+cy_[cy2]; if(col==cy2) for(int k=0;k<nz;k++) if(c[zs[k]]==col) nw++;
    long dl=nw-cur; if(dl<*bd){*bd=dl;*bc=col;} }
}
static long total_bad(void){
  long b=0; for(int i=0;i<n;i++){ for(int d=1;i+2*d<n;d++) if(c[i]==c[i+d]&&c[i]==c[i+2*d]) b++; } return b;
}
/* find one bad AP touching the region, prefer ones near recently changed positions: random sample */
static int find_bad(int *a,int *b,int *e){ if(!nb) return 0; int i=rnd()%nb; *a=BA[i];*b=BA[i]+BD[i];*e=BA[i]+2*BD[i]; return 1; }
static void save(const char *pre){
  char fn[256]; sprintf(fn,"%s_%d.cert",pre,n);
  FILE *f=fopen(fn,"w"); for(int i=0;i<n;i++) fputc('a'+c[i],f); fputc('\n',f); fclose(f);
}
int main(int argc,char**argv){
  if(argc<6){fprintf(stderr,"usage\n");return 1;}
  FILE *f=fopen(argv[1],"r"); r=atoi(argv[2]); double secs=atof(argv[3]); rng=strtoull(argv[4],0,10)*2654435761ULL+12345; const char*pre=argv[5]; if(argc>6) P=atoi(argv[6]);
  if(argc>7){ FILE*sf=fopen(argv[7],"r"); SG=malloc(4096*sizeof(int)); SPI=malloc(4096*64*sizeof(int)); int g; while(fscanf(sf,"%d",&g)==1){ SG[NG]=g; for(int k=0;k<r;k++) fscanf(sf,"%d",&SPI[NG*64+k]); NG++; } fclose(sf); }
  cap=1<<16; c=calloc(cap,1); bcap=1024; BA=malloc(bcap*sizeof(int)); BD=malloc(bcap*sizeof(int)); tabu=calloc(cap,sizeof(int)); n=0; int ch;
  while((ch=fgetc(f))!=EOF) if(ch>='a'&&ch<='z') c[n++]=(unsigned char)(ch-'a'); fclose(f);
  if(total_bad()!=0){fprintf(stderr,"start not AP-free\n");return 1;}
  int best=n; clock_t t0=clock(); long it=0;
  int *cnt=malloc(sizeof(int)*r); cx_=malloc(sizeof(int)*r); cy_=malloc(sizeof(int)*r);
  fprintf(stderr,"start len %d r %d\n",n,r);
  while((double)(clock()-t0)/CLOCKS_PER_SEC<secs){
    /* extend */
    c[n]=rnd()%r; tabu[n]=0; n++; nb=0; add_x(n-1);
    long bad=nb; long steps=0, limit=400000+200L*n;
    while(bad>0 && steps<limit && (double)(clock()-t0)/CLOCKS_PER_SEC<secs){
      steps++; it++;
      int a,b,e; if(!find_bad(&a,&b,&e)) {bad=0;break;}
      int pos[3]={a,b,e}; int bx=-1,bcol=-1; long bdelta=1L<<40; int nties=0;
      if(rnd()%100<2){ bx=pos[rnd()%3]; bcol=rnd()%r; if(bcol==c[bx]) bcol=(bcol+1)%r;
        through(bx,cnt); bdelta=cnt[bcol]-cnt[c[bx]]; }
      else for(int q=0;q<3;q++){ int x=pos[q]; through(x,cnt); int cur=c[x];
        for(int col=0;col<r;col++){ if(col==cur) continue; long dl=cnt[col]-cnt[cur];
          int is_tabu = tabu[x] > it; if(is_tabu && !(bad+dl==0)) continue;   /* aspiration */
          if(dl<bdelta){bdelta=dl;bx=x;bcol=col;nties=1;} else if(dl==bdelta){ nties++; if(rnd()%nties==0){bx=x;bcol=col;} } } }
      int py=-1;
      if(P>0) for(int q=0;q<3;q++){ int x=pos[q]; int tw[2]={x+P,x-P};
        for(int t=0;t<2;t++){ int y=tw[t]; if(y<0||y>=n) continue; if(tabu[x]>it||tabu[y]>it) continue;
          long pd; int pc; pair_best(x,y,&pd,&pc); if(pc<0) continue;
          if(pd<bdelta || (pd==bdelta && rnd()%2)){ bdelta=pd; bx=x; bcol=pc; py=y; } } }
      int pyc=-1;
      if(NG>0 && P>0) for(int q=0;q<3;q++){ int x=pos[q]; if(tabu[x]>it) continue;
        for(int t=0;t<3;t++){ int k=rnd()%NG; int res=x%P; int yres=(int)(((long)SG[k]*(res+1)-1)%P);
          int y=yres+P*(x/P); if(y>=n) y-=P; if(y<0||y==x||tabu[y]>it) continue;
          long pd; int pc; pair_best_map(x,y,&SPI[k*64],&pd,&pc); if(pc<0) continue;
          if(pd<bdelta || (pd==bdelta && rnd()%2)){ bdelta=pd; bx=x; bcol=pc; py=y; pyc=SPI[k*64+pc]; } } }
      if(bx<0) continue;
      setc(bx,bcol); tabu[bx]=it+2+rnd()%7;
      if(py>=0){ setc(py, pyc>=0?pyc:bcol); tabu[py]=it+2+rnd()%7; }
      bad=nb;
    }
    if(bad==0 && total_bad()==0){
      if(n>best){ best=n; save(pre); fprintf(stderr,"  reached %d (t=%.0fs)\n",n,(double)(clock()-t0)/CLOCKS_PER_SEC); }
    } else { /* failed: drop the new position and perturb lightly, then retry */
      n--; /* restore last good state by re-reading the best file would be cleaner; repair instead */
      rebuild(); long b2=nb; long s2=0;
      while(b2>0 && s2<2000000){ s2++; it++; int a,b,e; if(!find_bad(&a,&b,&e)) break;
        int x=(rnd()%3==0)?a:((rnd()%2)?b:e); through(x,cnt); int cur=c[x],bc=cur; long bd=1L<<40;
        for(int col=0;col<r;col++){ if(col==cur) continue; long dl=cnt[col]-cnt[cur]; if(dl<bd){bd=dl;bc=col;} }
        setc(x,bc); b2=nb; }
      if(total_bad()!=0){ /* reload last saved best */
        char fn[256]; sprintf(fn,"%s_%d.cert",pre,best); FILE*g=fopen(fn,"r");
        if(!g){ g=fopen(argv[1],"r"); }
        n=0; while((ch=fgetc(g))!=EOF) if(ch>='a'&&ch<='z') c[n++]=(unsigned char)(ch-'a'); fclose(g); nb=0; }
    }
  }
  fprintf(stderr,"done best %d steps %ld\n",best,it);
  return 0;
}
