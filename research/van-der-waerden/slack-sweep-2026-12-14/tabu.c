// min-conflicts tabu for c-polychromatic colourings of Z_q: every k-AP (d!=0 mod q, incl. degenerate) meets all c colours
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
int q,k,c,NA; int *ap; int *cnt; int *col; int **inc; int *ninc;
int main(int argc,char**argv){q=atoi(argv[1]);k=atoi(argv[2]);c=atoi(argv[3]);double tl=atof(argv[4]);srand(atoi(argv[5]));
 // enumerate APs as multisets canonical: (u,d) with d in 1..q-1; skip (u,d) if its reverse (u+(k-1)d, q-d) already counted: keep d<=q/2 ; for d=q/2 keep all (dup harmless)
 NA=0; ap=malloc(sizeof(int)*(size_t)q*q*k);
 for(int d=1;d<=q/2;d++)for(int u=0;u<q;u++){for(int i=0;i<k;i++)ap[(size_t)NA*k+i]=(u+(long)i*d)%q;NA++;}
 ninc=calloc(q,sizeof(int)); for(long a=0;a<NA;a++)for(int i=0;i<k;i++)ninc[ap[a*k+i]]++;
 inc=malloc(q*sizeof(int*)); for(int u=0;u<q;u++){inc[u]=malloc(ninc[u]*sizeof(int));ninc[u]=0;}
 for(long a=0;a<NA;a++)for(int i=0;i<k;i++){int u=ap[a*k+i]; inc[u][ninc[u]++]=a;} // dup entries for degenerate APs ok (counts)
 col=malloc(q*sizeof(int)); for(int u=0;u<q;u++)col[u]=rand()%c;
 cnt=calloc((size_t)NA*c,sizeof(int)); for(long a=0;a<NA;a++)for(int i=0;i<k;i++)cnt[a*c+col[ap[a*k+i]]]++;
 long viol=0; for(long a=0;a<NA;a++)for(int j=0;j<c;j++)if(!cnt[a*c+j])viol++;
 int *tabu=calloc((size_t)q*c,sizeof(int)); long it=0,best=viol; clock_t t0=clock();
 int *dl=malloc(sizeof(int)*c);
 while(viol>0){ it++;
  if((it&255)==0 && (double)(clock()-t0)/CLOCKS_PER_SEC>tl)break;
  int bu=-1,bj=-1; long bd=1L<<40; int ties=0;
  for(int u=0;u<q;u++){int o=col[u]; for(int j=0;j<c;j++)dl[j]=0;
   for(int t=0;t<ninc[u];t++){long a=inc[u][t]; // remove one o, add one j
     if(cnt[a*c+o]==1) for(int j=0;j<c;j++) if(j!=o) dl[j]++; // o becomes missing (unless j==o)
     for(int j=0;j<c;j++) if(j!=o && cnt[a*c+j]==0) dl[j]--; }
   // note: degenerate APs with u appearing twice are approximated
   for(int j=0;j<c;j++){ if(j==o)continue; long d=dl[j];
     int tb=tabu[u*c+j]>it; if(tb && viol+d>=best)continue;
     if(d<bd){bd=d;bu=u;bj=j;ties=1;} else if(d==bd && rand()%(++ties)==0){bu=u;bj=j;} } }
  if(bu<0)continue; int o=col[bu];
  for(int t=0;t<ninc[bu];t++){long a=inc[bu][t]; cnt[a*c+o]--; if(!cnt[a*c+o])viol++; if(!cnt[a*c+bj])viol--; cnt[a*c+bj]++;}
  col[bu]=bj; tabu[bu*c+o]=it+5+rand()%10; if(viol<best)best=viol; }
 // exact recount
 long v2=0; for(long a=0;a<NA;a++){int seen[64]={0};for(int i=0;i<k;i++)seen[col[ap[a*k+i]]]=1;for(int j=0;j<c;j++)if(!seen[j])v2++;}
 printf("q=%d k=%d c=%d viol=%ld best=%ld it=%ld\n",q,k,c,v2,best,it);
 if(!v2){char fn[64];sprintf(fn,"tb_k%d_c%d_q%d.txt",k,c,q);FILE*f=fopen(fn,"w");for(int u=0;u<q;u++)fputc('0'+col[u],f);fclose(f);}
}
