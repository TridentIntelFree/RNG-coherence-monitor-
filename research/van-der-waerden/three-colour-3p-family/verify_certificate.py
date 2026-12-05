#!/usr/bin/env python3
r"""Independent verifier for a 3-colouring of {0,...,N-1} with no monochromatic k-term AP,
built as a q-block product (Kim, Theorem 2.1, palette form, r=3, s=2).

Reads ONLY the certificate file (a string of digits 0/1/2). Nothing else is trusted.

Checks:
 1. N = q*n. Within each residue class u mod q, at most 2 colours appear; call the
    colour that never appears there m(u) (if only one appears, the check below must hold
    for some choice, so we reject that case to keep things simple).
 2. Block condition: every k-term progression in Z_q with nonzero difference contains
    all three values of m. Then for each colour c, A_c = {u : m(u) != c} has no k-AP.
 3. Write beta_u(t) = 0 if colour(q t + u) is the smaller element of S(u)={0,1,2}\{m(u)},
    else 1. beta_u must be the same sequence beta for every u.
 4. beta (length n) has no monochromatic k-term progression (checked exhaustively).

Proof that 1-4 imply no monochromatic k-AP x_i = x_0 + iD, D >= 1, of colour c:
 - if q does not divide D, the residues x_i mod q form a k-AP in Z_q with nonzero
   difference, all lying in A_c (colour c appears at residue u only if c != m(u)),
   contradicting 2;
 - if D = qD', all x_i share one residue u; colour determines beta_u(t_i) injectively,
   so beta is constant on the k-AP t_i = t_0 + iD', contradicting 4.
"""
import sys, hashlib
import numpy as np

def main(path, q, k):
    raw = open(path, 'rb').read().strip()
    print('file sha256:', hashlib.sha256(raw).hexdigest())
    c = np.frombuffer(raw, dtype=np.uint8) - ord('0')
    N = len(c)
    assert set(np.unique(c).tolist()) <= {0, 1, 2}, 'bad symbols'
    assert N % q == 0, 'length not a multiple of q'
    n = N // q
    print(f'length N = {N:,} = {q} x {n:,}; k = {k}')
    grid = c.reshape(n, q)            # grid[t, u] = colour(q t + u)

    # 1. missing colour per residue class
    m = np.empty(q, dtype=np.int64)
    for u in range(q):
        used = set(np.unique(grid[:, u]).tolist())
        missing = {0, 1, 2} - used
        assert len(missing) == 1, f'residue {u}: colours used {used}'
        m[u] = missing.pop()
    print('check 1 ok: every residue class uses exactly 2 colours')

    # 2. block is k-polychromatic over Z_q
    for d in range(1, q):
        for a in range(q):
            vals = {int(m[(a + j * d) % q]) for j in range(k)}
            assert vals == {0, 1, 2}, f'block fails at a={a}, d={d}'
    print(f'check 2 ok: all {q*(q-1):,} block progressions hit all 3 colours')

    # 3. common base sequence
    lo = np.where(m == 0, 1, 0)       # smaller element of {0,1,2}\{m}
    beta_grid = (grid != lo[None, :]).astype(np.uint8)
    beta = beta_grid[:, 0]
    assert (beta_grid == beta[:, None]).all(), 'residue classes disagree on base'
    print('check 3 ok: all residue classes encode one base sequence')

    # 4. base has no monochromatic k-AP
    count = 0
    for d in range(1, (n - 1) // (k - 1) + 1):
        L = n - (k - 1) * d
        eq = np.ones(L, dtype=bool)
        for j in range(1, k):
            eq &= beta[j * d: j * d + L] == beta[:L]
        assert not eq.any(), f'base monochromatic AP at d={d}, a={int(np.argmax(eq))}'
        count += L
    print(f'check 4 ok: all {count:,} base progressions are non-monochromatic')
    print(f'VERIFIED: no monochromatic {k}-term progression in 3 colours on {N:,} integers,')
    print(f'so W(3,{k}) > {N:,}')

if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
