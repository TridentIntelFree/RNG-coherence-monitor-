// Exact check of the Legendre base on {0..(k-1)p}: beta(i)=[i QNR mod p] if p!|i, beta(jp)=j mod 2.
// A k-AP x_j=a+jD in range: if p|D then D=p, a=0, colours alternate -> fine.
// Else residues are D*(b+j) for b in Z_p (distinct, at most one zero) and colour of nonzero terms is
// QNR(b+j) xor QNR(D). So the base is valid if, for every window W_b={b..b+k-1} mod p, the QNR bits of
// its nonzero elements are not all equal. Windows containing 0 with constant bits are reported for
// separate analysis (they are not automatically failures).
#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){int k=atoi(argv[1]);long p=atol(argv[2]);
 for(long i=2;i*i<=p;i++) if(p%i==0){printf("p=%ld is NOT prime\n",p);return 1;}
 char*qr=calloc(p,1); for(long x=1;x<p;x++) qr[x*x%p]=1;
 long badnz=0,badz=0;
 for(long b=0;b<p;b++){int s0=-1,cst=1,hz=0;
   for(int j=0;j<k;j++){long y=(b+j)%p; if(y==0){hz=1;continue;} int v=!qr[y]; if(s0<0)s0=v; else if(v!=s0){cst=0;break;}}
   if(cst){ if(hz) badz++; else badnz++; } }
 printf("k=%d p=%ld prime, length %ld: constant windows without 0: %ld, with 0: %ld\n",k,p,(k-1)*p+1,badnz,badz);
 if(!badnz&&!badz) printf("BASE VALID: W(2,%d) > %ld\n",k,(k-1)*p+1);
}
