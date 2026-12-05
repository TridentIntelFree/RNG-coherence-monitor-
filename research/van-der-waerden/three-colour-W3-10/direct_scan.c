#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <omp.h>
int main(int argc,char**argv){int k=10,q=109; double limit=atof(argv[1]);
 FILE*f=fopen("W_3_10_len11278666.txt","rb"); long N=11278666; char*c=malloc(N); if(fread(c,1,N,f)!=N) return 1; fclose(f);
 long maxD=(N-1)/(k-1); long bad=0; double t0=omp_get_wtime();
 long tested=0;
 // phase A: every D that is a multiple of q
 #pragma omp parallel for schedule(dynamic,8) reduction(+:bad,tested)
 for(long Dp=1;Dp<=maxD/q;Dp++){long D=Dp*q; for(long a=0;a+(k-1)*D<N;a++){char x=c[a];int j;for(j=1;j<k;j++) if(c[a+j*D]!=x)break; tested++; if(j==k) bad++;}}
 printf("phase A (all gaps divisible by 109, %ld gaps): %ld progressions, %ld monochromatic, %.0fs\n",maxD/q,tested,bad,omp_get_wtime()-t0); fflush(stdout);
 // phase B: all D from 1 upward until time limit
 long done=0; long tb=0; int stop=0;
 for(long base=1; base<=maxD && !stop; base+=2000){ long hi=base+1999; if(hi>maxD) hi=maxD;
  #pragma omp parallel for schedule(dynamic,4) reduction(+:bad,tb)
  for(long D=base;D<=hi;D++){ if(D%q==0) continue; for(long a=0;a+(k-1)*D<N;a++){char x=c[a];int j;for(j=1;j<k;j++) if(c[a+j*D]!=x)break; tb++; if(j==k) bad++;}}
  done=hi; printf("phase B: every gap 1..%ld done, %ld progressions so far, monochromatic %ld, %.0fs\n",done,tb,bad,omp_get_wtime()-t0); fflush(stdout);
  if(omp_get_wtime()-t0>limit) stop=1; }
 printf("FINAL: %ld progressions checked directly, %ld monochromatic\n",tested+tb,bad);}
