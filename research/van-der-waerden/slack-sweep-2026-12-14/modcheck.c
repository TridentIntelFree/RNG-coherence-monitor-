/* Streaming check of a van der Waerden colouring by modulus q (the leaps-in-bounds method, streamed).
   Pass 1: ./modcheck 1 K Q < colouring   -> per colour, residues used; no K-AP mod Q in any colour's residue set;
            canonical column hashes; prints one representative residue per distinct column class.
   Pass 2: ./modcheck 2 K Q r1 r2 ... < colouring -> brute-force K-APs inside those columns.
   Newlines are ignored; symbols are '0'..'9'. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint64_t u64;
#define BUF (1<<24)
int main(int argc,char**argv){int pass=atoi(argv[1]),K=atoi(argv[2]);long Q=atol(argv[3]);
 static unsigned char buf[BUF]; long pos=0; size_t n;
 if(pass==1){
  unsigned short *used=calloc(Q,2); u64 *h=calloc(Q,8); unsigned char *map=malloc(Q*10); memset(map,255,Q*10);
  unsigned char *nm=calloc(Q,1); long *len=calloc(Q,8);
  while((n=fread(buf,1,BUF,stdin))>0) for(size_t i=0;i<n;i++){int c=buf[i]; if(c=='\n')continue; c-='0';
    long s=pos%Q; used[s]|=1<<c; unsigned char *m=map+s*10; if(m[c]==255)m[c]=nm[s]++;
    h[s]=h[s]*1000003ULL+m[c]+1; len[s]++; pos++;}
  fprintf(stderr,"total %ld integers\n",pos);
  long W=(Q+63)/64; int bad=0;
  for(int c=0;c<10;c++){ u64 *S=calloc(W,8); long cnt=0;
   for(long s=0;s<Q;s++) if(used[s]>>c&1){S[s>>6]|=1ULL<<(s&63);cnt++;}
   if(!cnt){free(S);continue;}
   u64 *A=malloc(W*8),*T=malloc(W*8);
   // for each d in 1..Q-1 (d and Q-d give same AP sets; check d<=Q/2): A = AND_{i<K} rot(S, i*d)
   for(long d=1;d<=Q/2 && !bad;d++){ memcpy(A,S,W*8);
     for(int i=1;i<K;i++){ long sh=(long)((__int128)i*d%Q);
       // T[x] = S[(x+sh)%Q]
       for(long x=0;x<Q;x++){} // placeholder replaced below
       memset(T,0,W*8);
       for(long w=0;w<W;w++){ u64 word=A[w]; if(!word)continue;
         while(word){int b=__builtin_ctzll(word); word&=word-1; long x=w*64+b; long y=x+sh; if(y>=Q)y-=Q;
           if(S[y>>6]>>(y&63)&1) T[w]|=1ULL<<b; } }
       memcpy(A,T,W*8); }
     for(long w=0;w<W;w++) if(A[w]){ long x=w*64+__builtin_ctzll(A[w]); printf("BAD colour %d: %d-AP mod %ld start %ld diff %ld\n",c,K,Q,x,d); bad=1;break;} }
   fprintf(stderr,"colour %d: %ld residues, residue-AP test %s\n",c,cnt,bad?"FAILED":"passed"); free(S);free(A);free(T);}
  // column classes
  int nc=0; u64 hs[1000]; long lens[1000]; long rep[1000];
  for(long s=0;s<Q;s++){int f=-1; for(int j=0;j<nc;j++) if(hs[j]==h[s]&&lens[j]==len[s]){f=j;break;}
    if(f<0){ if(nc<1000){hs[nc]=h[s];lens[nc]=len[s];rep[nc]=s;nc++;} else {printf("too many classes\n");return 1;}}}
  printf("RESULT residue_test=%s classes=%d reps:",bad?"FAIL":"PASS",nc); for(int j=0;j<nc;j++)printf(" %ld(len %ld)",rep[j],lens[j]); printf("\n");
  return bad;}
 else { int nr=argc-4; long *r=malloc(nr*8); unsigned char **col=malloc(nr*sizeof(void*)); long *L=calloc(nr,8);
  for(int j=0;j<nr;j++){r[j]=atol(argv[4+j]); col[j]=malloc(200000000/ (Q>1?1:1) > 0 ? 400000 : 400000);}
  while((n=fread(buf,1,BUF,stdin))>0) for(size_t i=0;i<n;i++){int c=buf[i]; if(c=='\n')continue; long s=pos%Q;
    for(int j=0;j<nr;j++) if(r[j]==s) col[j][L[j]++]=c; pos++;}
  int bad=0;
  for(int j=0;j<nr;j++){ long m=L[j]; unsigned char *C=col[j]; long found=0;
   for(long d=1;(long)(K-1)*d<m && !found;d++) for(long a=0;a+(long)(K-1)*d<m;a++){int ok=1; for(int i=1;i<K;i++) if(C[a+i*d]!=C[a]){ok=0;break;} if(ok){found=1;printf("BAD column %ld: AP start %ld diff %ld\n",r[j],a,d);break;}}
   printf("column %ld length %ld: %s\n",r[j],m,found?"FAIL":"no monochromatic AP"); bad|=found;}
  return bad;}
}
