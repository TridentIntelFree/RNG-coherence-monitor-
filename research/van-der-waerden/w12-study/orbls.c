/* Tabu search over orbit colours. Input: instance file (m, #orbits, #triples, orbit map, triples).
   Writes the full length-2m colouring if it reaches zero monochromatic triples. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static unsigned long long rng=88172645463325252ULL; static inline unsigned rnd(void){rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;return (unsigned)(rng>>11);}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); int r=atoi(argv[2]); double secs=atof(argv[3]); rng+=strtoull(argv[4],0,10)*7919; const char*out=argv[5];
  int m,no,nt; if(fscanf(f,"%d %d %d",&m,&no,&nt)!=3) return 1;
  int *orb=malloc(sizeof(int)*m); for(int i=0;i<m;i++) if(fscanf(f,"%d",&orb[i])!=1) return 1;
  int *T=malloc(sizeof(int)*3*nt); for(int i=0;i<3*nt;i++) if(fscanf(f,"%d",&T[i])!=1) return 1; fclose(f);
  /* incidence lists */
  int *deg=calloc(no,sizeof(int)); for(int i=0;i<nt;i++){ deg[T[3*i]]++; if(T[3*i+1]!=T[3*i]) deg[T[3*i+1]]++; if(T[3*i+2]!=T[3*i+1]) deg[T[3*i+2]]++; }
  int **inc=malloc(sizeof(int*)*no); int *fill=calloc(no,sizeof(int)); for(int o=0;o<no;o++) inc[o]=malloc(sizeof(int)*deg[o]);
  for(int i=0;i<nt;i++){ int a=T[3*i],b=T[3*i+1],c=T[3*i+2]; inc[a][fill[a]++]=i; if(b!=a) inc[b][fill[b]++]=i; if(c!=b) inc[c][fill[c]++]=i; }
  int *col=malloc(sizeof(int)*no); for(int o=0;o<no;o++) col[o]=rnd()%r;
  int *isbad=calloc(nt,sizeof(int)); int *bl=malloc(sizeof(int)*nt), *bpos=malloc(sizeof(int)*nt), nb=0;
  #define MONO(i) (col[T[3*(i)]]==col[T[3*(i)+1]] && col[T[3*(i)+1]]==col[T[3*(i)+2]])
  for(int i=0;i<nt;i++) if(MONO(i)){ isbad[i]=1; bpos[i]=nb; bl[nb++]=i; }
  long *tabu=calloc(no,sizeof(long)); int *cnt=malloc(sizeof(int)*r); long it=0, best=nb; clock_t t0=clock();
  while(nb>0 && (double)(clock()-t0)/CLOCKS_PER_SEC<secs){
    it++; int ti=bl[rnd()%nb]; int cand[3]={T[3*ti],T[3*ti+1],T[3*ti+2]};
    int bo=-1,bc=-1; long bd=1L<<40; int nt2=0;
    if(rnd()%100<3){ bo=cand[rnd()%3]; bc=rnd()%r; if(bc==col[bo]) bc=(bc+1)%r; }
    else for(int q=0;q<3;q++){ int o=cand[q]; if(q>0&&cand[q]==cand[q-1]) continue;
      /* new #mono triples through o for each colour: triple mono iff the other members (excluding o) all equal c */
      memset(cnt,0,sizeof(int)*r); int cur=0;
      for(int j=0;j<deg[o];j++){ int i=inc[o][j]; int a=T[3*i],b=T[3*i+1],c=T[3*i+2]; int oth[3],k=0;
        if(a!=o) oth[k++]=a; if(b!=o) oth[k++]=b; if(c!=o) oth[k++]=c;
        if(k==0) continue; int cc=col[oth[0]]; int same=1; for(int z=1;z<k;z++) if(col[oth[z]]!=cc) same=0;
        if(same){ cnt[cc]++; } }
      cur=cnt[col[o]];
      for(int cc=0;cc<r;cc++){ if(cc==col[o]) continue; long dl=cnt[cc]-cur;
        if(tabu[o]>it && nb+dl>0) continue;
        if(dl<bd){bd=dl;bo=o;bc=cc;nt2=1;} else if(dl==bd){nt2++; if(rnd()%nt2==0){bo=o;bc=cc;}} } }
    if(bo<0) continue;
    col[bo]=bc; tabu[bo]=it+3+rnd()%10;
    for(int j=0;j<deg[bo];j++){ int i=inc[bo][j]; int m2=MONO(i);
      if(m2&&!isbad[i]){ isbad[i]=1; bpos[i]=nb; bl[nb++]=i; }
      else if(!m2&&isbad[i]){ isbad[i]=0; int p=bpos[i]; bl[p]=bl[nb-1]; bpos[bl[p]]=p; nb--; } }
    if(nb<best) best=nb;
  }
  if(nb==0){ FILE*g=fopen(out,"w"); for(int p=1;p<=2*m;p++) fputc('a'+col[orb[p%m]],g); fputc('\n',g); fclose(g);
    printf("SOLVED m=%d length %d after %ld steps\n",m,2*m,it); }
  else { printf("best %ld unsolved after %ld steps (final %d)\n",best,it,nb); if(argc>6){ FILE*g=fopen(argv[6],"w"); for(int p=1;p<=2*m;p++) fputc('a'+col[orb[p%m]],g); fputc('\n',g); fclose(g);} }
  return 0;
}
