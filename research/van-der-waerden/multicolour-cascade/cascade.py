"""Ten multicolour bounds from Kim's Corollary 2.2 (arXiv:2610.32000):
W(r,k) > q * N  whenever an h-colour k-polychromatic block of size q exists, r >= h, and W(r - ceil(r/h), k) > N.
Inputs: our verified W(3,k) bounds and 3p blocks; Kim's quartic/quintic/sextic/Legendre blocks (re-verified with
primblock.c). Kim's own values are recomputed the same way and must match his Tables 2-3 to 3 significant figures."""
W3k={10:10036978,17:322418152373,26:30639564694458152,27:125953055019377007}       # Kim, Table 1
W3o={10:11485614,17:773497340367,26:31598500452164952,27:129115808571510693}       # ours (doi:10.5281/zenodo.24872105)
q3o={10:111,17:16671,26:594777,27:1183647}; q3k={10:97,17:6949,26:576727,27:1154653}
q4={17:1301,26:20873,27:27917,28:37049}; q5={17:61,26:2011,27:3121,28:3121}; q6={17:43,26:1447,27:1447,28:1447}
q5o=dict(q5); q5o[27]=3155; q5o[28]=3155   # our twisted quintic block 5 x 631 (block_h5_k27_q3155.txt)
W3k[28]=W3o[28]=159594201561100726; q3k[28]=q3o[28]=1376317           # Kim's W(3,28): our 3p family does not beat it
kim_table={(4,17):4.19e14,(4,26):6.40e20,(4,27):3.52e21,(5,17):2.56e16,(5,26):1.29e24,(5,27):1.10e25,(4,28):5.91e21,(5,28):1.85e25,(6,28):2.67e28,
           (6,10):1.15e11,(6,17):2.91e18,(6,26):1.86e27,(6,27):1.59e28}
def chain(W3,q3,q5):
    R={}
    for k in (17,26,27,28):
        W4=q4[k]*W3[k]; R[(4,k)]=(W4,f'quartic q={q4[k]} x W(3,{k})')
        R[(5,k)]=max((q5[k]*W4,f'quintic q={q5[k]} x W(4,{k})'),(q3[k]*W3[k],f'cubic q={q3[k]} x W(3,{k})'))
        R[(6,k)]=max((q3[k]*W4,f'cubic q={q3[k]} x W(4,{k})'),(q6[k]*R[(5,k)][0],f'sextic q={q6[k]} x W(5,{k})'))
    R[(6,10)]=(11497*W3[10],'Legendre q=11497 x W(3,10)')
    return R
K=chain(W3k,q3k,q5); O=chain(W3o,q3o,q5o)
for key in sorted(O):
    kv,_=K[key]; ov,how=O[key]
    if key==(4,28): continue          # unchanged: W(3,28) is Kim's
    assert abs(kv-kim_table[key])/kim_table[key]<0.006, key
    assert ov>kv
    print(f'W({key[0]},{key[1]}) > {ov:,}   (Kim: {kv:,}; x{ov/kv:.3f})   {how}')
print('all twelve: Kim recomputed matches his table; ours larger')
