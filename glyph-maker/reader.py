P = None
# Glyph v2 reader (standalone). Usage: python reader.py picture.png
# The copy stored inside each glyph has its settings (P) built in; this one finds them in the picture.
# Reads the cells, repairs damage with Reed-Solomon, unpacks bz2, writes the file.
# Needs numpy and Pillow. Format: github.com/TridentIntelFree/RNG-coherence-monitor-/tree/main/glyph-maker
import sys, bz2, zlib, numpy as np
from PIL import Image

EXP = [0]*512; LOG = [0]*256; x = 1
for i in range(255):
    EXP[i] = x; LOG[x] = i; x <<= 1
    if x & 256: x ^= 0x11d
for i in range(255, 512): EXP[i] = EXP[i-255]
EXPa, LOGa = np.array(EXP), np.array(LOG)
def mul(a, b): return 0 if a == 0 or b == 0 else EXP[LOG[a]+LOG[b]]
def inv(a): return EXP[255-LOG[a]]

def cells(path, mode="L"):                  # grey (or R,G,B) level at the centre of every cell
    g = np.asarray(Image.open(path).convert(mode), dtype=np.float64)
    if g.ndim == 2: g = g[:, :, None]
    h, w = g.shape[:2]; s = w / P["W"]; G, c, M = P["G"], P["c"], P["M"]
    ctr = np.minimum(((M + c*np.arange(G) + c/2) * s).astype(int), min(w, h)-1)
    k = int(c*s*0.3)                       # average a small box at each cell centre
    lo, hi = np.clip(ctr-k, 0, None), np.minimum(ctr+k+1, w)
    loy, hiy = np.clip(ctr-k, 0, None), np.minimum(ctr+k+1, h)
    out = []
    for ch in range(g.shape[2]):
        I = np.pad(g[:, :, ch], ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        A = I[hiy][:, hi] - I[loy][:, hi] - I[hiy][:, lo] + I[loy][:, lo]
        out.append(A / np.outer(hiy-loy, hi-lo))
    return out[0] if len(out) == 1 else np.stack(out, -1)

def smooth(v, w=2):                         # real cells are a random checkerboard; a flat 5x5 patch
    G = len(v); p = np.pad(v, w, mode="edge"); hi = lo = v   # means a stain, tape or blur: don't trust it
    for dy in range(2*w+1):
        for dx in range(2*w+1):
            q = p[dy:dy+G, dx:dx+G]; hi = np.maximum(hi, q); lo = np.minimum(lo, q)
    u = np.pad(hi - lo < 40, w); out = np.zeros((G, G), bool)
    for dy in range(2*w+1):
        for dx in range(2*w+1): out |= u[dy:dy+G, dx:dx+G]
    return out

def perm(T, seed):                          # xorshift32 Fisher-Yates: where each byte lives
    p = list(range(T)); s = seed
    for i in range(T-1, 0, -1):
        s ^= (s << 13) & 0xffffffff; s ^= s >> 17; s ^= (s << 5) & 0xffffffff
        j = s % (i+1); p[i], p[j] = p[j], p[i]
    return np.array(p)

def syndromes(R, nsym):                     # R: blocks x 255, first byte = highest power
    n = R.shape[1]; k = np.arange(n)[::-1]; L = LOGa[R]; S = np.zeros((len(R), nsym), int)
    for j in range(nsym):
        v = EXPa[(L + j*k) % 255]; v[R == 0] = 0
        S[:, j] = np.bitwise_xor.reduce(v, axis=1)
    return S

def fix(r, S, nsym, era):                   # errors + erasures, Berlekamp-Massey + Forney
    n = len(r); era = era[:nsym]; rho = len(era)
    lam = [1]
    for p in era:                           # erasure locator, lowest power first
        X = EXP[n-1-p]; lam = [lam[i] ^ (mul(X, lam[i-1]) if i else 0) for i in range(len(lam))] + [mul(X, lam[-1])]
    B, L = lam[:], rho
    for q in range(rho, nsym):
        d = 0
        for i, l in enumerate(lam):
            if q-i >= 0: d ^= mul(l, S[q-i])
        B = [0] + B
        if d:
            T = [(lam[i] if i < len(lam) else 0) ^ mul(d, B[i] if i < len(B) else 0) for i in range(max(len(lam), len(B)))]
            if 2*L <= q + rho: L = q + 1 + rho - L; B = [mul(b, inv(d)) for b in lam]
            lam = T
    while len(lam) > 1 and lam[-1] == 0: lam.pop()
    deg = len(lam)-1
    if deg == 0 or 2*(deg-rho) + rho > nsym - 6: return None   # keep 6 checks spare so a wrong fix can't pass
    kk = np.arange(n); val = np.zeros(n, int)          # Chien search over every position
    for i, l in enumerate(lam):
        if l: val ^= EXPa[(LOG[l] - i*kk) % 255]
    roots = np.nonzero(val == 0)[0]
    if len(roots) != deg: return None
    om = [0]*nsym
    for i in range(nsym):
        for j, l in enumerate(lam):
            if j <= i: om[i] ^= mul(l, S[i-j])
    r = list(r)
    for k in roots:
        Xi = EXP[(255-k) % 255]; o = 0; dd = 0
        for i in range(nsym-1, -1, -1): o = mul(o, Xi) ^ om[i]
        for i in range(1, len(lam), 2):
            dd ^= mul(lam[i], EXP[(LOG[Xi]*(i-1)) % 255]) if i > 1 else lam[i]
        if dd == 0: return None
        r[n-1-k] ^= mul(EXP[k], mul(o, inv(dd)))
    return r

def main(path):
    G, nsym, nb, T, bpc = P["G"], P["nsym"], P["ncw"], P["T"], P.get("bpc", 1)
    if bpc == 3:                            # colour glyph: each data cell holds red, green, blue bits
        v = cells(path, "RGB"); cut = P["ccut"]; sm = smooth(v[..., 0]) & smooth(v[..., 1]) & smooth(v[..., 2])
        conf = np.where(sm[..., None], -1.0, np.abs(v - cut))
    else:
        v = cells(path); cut = P["cut"]; conf = np.where(smooth(v), -1.0, np.abs(v - cut))
    bits = (v > cut).astype(np.uint8)
    keep = np.ones(G, bool)
    for a in P["bands"]: keep[a:a+P["r"]] = False
    D = np.packbits(bits[keep].ravel()[:T*8]); C = conf[keep].ravel()[:T*8].reshape(-1, 8).min(1)
    where = perm(T, P["seed"])[(np.arange(255)[None, :]*nb + np.arange(nb)[:, None])]
    R, Cf = D[where].astype(int), C[where]
    S = syndromes(R, nsym); bad = np.nonzero(S.any(1))[0]; fixed = 0
    for b in bad:
        order = list(np.argsort(Cf[b], kind="stable")); m0 = min(nsym, int((Cf[b] < 25).sum()))
        for m in dict.fromkeys([min(m0, nsym-6), 0, nsym//2, nsym//4, nsym*3//4, nsym-6]):   # erase the least certain bytes first
            out = fix(R[b], list(S[b]), nsym, order[:m])
            if out is not None and not syndromes(np.array([out]), nsym).any(): break
        else: sys.exit(f"Block {b} is too damaged to repair.")
        fixed += int((np.array(out) != R[b]).sum()); R[b] = out
    k = 255 - nsym; z = bytes(R[:, :k].astype(np.uint8).ravel()[:P["z"]])
    data = bz2.decompress(z)
    if zlib.crc32(data) != P["crc"]: sys.exit("Repaired, but the final check failed.")
    name = "".join(ch for ch in P["name"] if ch not in '/\\:*?"<>|') or "glyph_out"
    open(name, "wb").write(data)
    print(f"Read {len(data)} bytes into {name}. Repaired {fixed} bytes in {len(bad)} of {nb} blocks.")
    try: print(data.decode("utf-8")[:1500])
    except UnicodeDecodeError: pass

def find_P(path):                           # standalone use: locate and repair the reader strip, take P from it
    import json, math
    im = Image.open(path); w, h = im.size; g = np.asarray(im.convert("L"), dtype=np.float64)
    for G in range(128, 1609, 8):
        c = 3216 // G; W = G*c + 96
        if abs((W + 700)/W - h/w) > .004: continue
        global P; P = {"G": G, "c": c, "M": 48, "W": W}
        v = cells(path); B = v > 75; rows = [y for y in range(G) if np.packbits(B[y, :32]).tobytes() == b"GLY2"]
        if not rows: continue
        ns = [int.from_bytes(np.packbits(B[y]).tobytes()[4:8], "big") for y in rows]; n = max(set(ns), key=ns.count)
        r = math.ceil((8 + n + 4*math.ceil(n/16))*8/G); sm = smooth(v)
        for nc in sorted([3, 5, 7, 9, 11, 13], key=lambda k: -sum(math.floor(i*(G-r)/(k-1)+.5) in rows for i in range(k))):
            st = [math.floor(i*(G-r)/(nc-1)+.5) for i in range(nc)]; flat = [y*G for y in st]
            cp = [np.packbits(B.ravel()[a:a+(8+n+4*math.ceil(n/16))*8]) for a in flat]; out = b""; o = 8; i = 0
            while i < n:
                k = min(16, n-i); ok = lambda b: zlib.crc32(bytes(b[:k])) == int.from_bytes(bytes(b[k:k+4]), "big")
                got = next((bytes(c_[o:o+k]) for c_ in cp if ok(c_[o:o+k+4])), None)
                if got is None:                 # vote, weighting each copy by how clearly its cells read
                    idx = np.array(flat)[:, None] + np.arange(o*8, (o+k+4)*8)[None, :]
                    s = np.where(sm.ravel()[idx], 0, np.clip(v.ravel()[idx] - 75, -60, 60)).sum(0)
                    bits = (s > 0).astype(np.uint8); weak = np.argsort(np.abs(s), kind="stable")[:10]
                    for m in range(1024):           # flip the least certain bits until the checksum agrees
                        t = bits.copy(); t[weak[[j for j in range(10) if m >> j & 1]]] ^= 1; vb = np.packbits(t)
                        if ok(vb): got = bytes(vb[:k]); break
                if got is None: break
                out += got; i += k; o += k + 4
            if i >= n:
                src = zlib.decompress(out).decode(); return json.loads(src.split("\n", 1)[0][4:])
    sys.exit("Couldn't find a protected glyph in this picture. Use the original file.")

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "glyph.png"
    P = find_P(path); main(path)

