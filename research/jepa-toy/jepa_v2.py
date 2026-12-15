"""Toy JEPA v2: a harder world and the flybrain in its proper seat (a readout).
World: two balls (bright, dim) in a 24x24 box with gravity, bouncing off walls and off each other.
Models: flat JEPA vs nested (ouroboric anchor cycle). 5 seeds.
Tests: (1) roll predictions up to 48 steps, read both balls' positions, (2) detect subtle surprises at t=20:
gravity flips, one ball speeds up, a third ball drops in. Detectors: raw prediction error; flybrain readout of the
error stream (mushroom body = has this kind of error happened before?; 16-wedge ring = do errors keep pointing the
same way?); and the two together.
"""
import sys, os, json, numpy as np, torch, torch.nn as nn
torch.set_num_threads(2)
G = 24; H = 8; T = 64; EV = 20

def render(pos, br):
    yy, xx = np.mgrid[0:G, 0:G]; img = np.zeros((G, G), np.float32)
    for (x, y), b in zip(pos, br): img += b * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2.0)
    return img.ravel()

def simulate(rng, event=None):
    g = 0.05
    P = [rng.uniform(3, G - 4, 2) for _ in range(2)]
    while np.linalg.norm(P[0] - P[1]) < 4: P[1] = rng.uniform(3, G - 4, 2)
    V = [rng.normal(0, 0.45, 2) for _ in range(2)]
    br = [1.0, 0.6]; extra = None
    frames, pos = [], []
    for t in range(T + 1):
        if event and t == EV:
            if event == 'gravity_flip': g = -g
            if event == 'speed_kick': V[0] = V[0] * 1.7
            if event == 'third_ball': extra = [rng.uniform(3, G - 4, 2), rng.normal(0, 0.45, 2)]
        balls = P + ([extra[0]] if extra else []); bb = br + ([0.8] if extra else [])
        frames.append(render(balls, bb)); pos.append(np.concatenate(P))
        for i in range(2): V[i] = V[i] + np.array([0, g]); P[i] = P[i] + V[i]
        d = P[0] - P[1]; r = np.linalg.norm(d)
        if r < 2.2 and r > 1e-6:                                  # elastic collision, equal masses
            n = d / r; rel = np.dot(V[0] - V[1], n)
            if rel < 0: V[0] = V[0] - rel * n; V[1] = V[1] + rel * n
        for i in range(2):
            for k in range(2):
                if P[i][k] < 1 or P[i][k] > G - 2: V[i][k] = -V[i][k]; P[i][k] = np.clip(P[i][k], 1, G - 2)
        if extra:
            extra[1] = extra[1] + np.array([0, g]); extra[0] = extra[0] + extra[1]
            for k in range(2):
                if extra[0][k] < 1 or extra[0][k] > G - 2: extra[1][k] = -extra[1][k]; extra[0][k] = np.clip(extra[0][k], 1, G - 2)
    F = np.array(frames); obs = np.concatenate([F[1:], F[:-1]], 1)
    return obs, np.array(pos)[1:]

def dataset(seed, n, event=None):
    rng = np.random.default_rng(seed); O, P = zip(*[simulate(rng, event) for _ in range(n)])
    return torch.tensor(np.array(O)), torch.tensor(np.array(P), dtype=torch.float32)

def mlp(i, h, o): return nn.Sequential(nn.Linear(i, h), nn.GELU(), nn.Linear(h, h), nn.GELU(), nn.Linear(h, o))

class Model(nn.Module):
    def __init__(self, nested, seed, D=64):
        super().__init__(); torch.manual_seed(seed); self.nested, self.D = nested, D
        self.enc = mlp(2 * G * G, 384, D); self.tgt = mlp(2 * G * G, 384, D)
        self.tgt.load_state_dict(self.enc.state_dict()); [p.requires_grad_(False) for p in self.tgt.parameters()]
        self.fast = mlp(D + (D + 1 if nested else 0), 256, D)
        if nested: self.slow = mlp(D, 256, D)
    def code(self, x, target=False): return (self.tgt if target else self.enc)(x)
    def step(self, z, anchor, phase):
        return self.fast(torch.cat([z, anchor, phase], -1)) if self.nested else self.fast(z)

def vicreg(z):
    z = z - z.mean(0); std = torch.sqrt(z.var(0) + 1e-4); cov = (z.T @ z) / (len(z) - 1)
    return torch.relu(1 - std).mean() + ((cov - torch.diag(torch.diag(cov))) ** 2).sum() / z.shape[1]

def train(m, O, steps=3000, bs=128):
    opt = torch.optim.AdamW([p for p in m.parameters() if p.requires_grad], 1e-3, weight_decay=1e-4)
    N, TT = O.shape[:2]
    for it in range(steps):
        i = torch.randint(0, N, (bs,)); t = torch.randint(0, TT - H - 1, (bs,))
        z0 = m.code(O[i, t])
        with torch.no_grad(): z1, zH = m.code(O[i, t + 1], True), m.code(O[i, t + H], True)
        if m.nested:
            aH = m.slow(z0); loss = ((aH - zH) ** 2).mean()
            j = torch.randint(0, H, (bs,)); zj = m.code(O[i, t + j])
            with torch.no_grad(): zj1 = m.code(O[i, t + j + 1], True)
            anchor = aH.detach() if torch.rand(1).item() < 0.5 else zH
            loss = loss + ((m.step(zj, anchor, (j.float() / H)[:, None]) - zj1) ** 2).mean()
        else:
            loss = ((m.step(z0, None, None) - z1) ** 2).mean()
        loss = loss + 0.1 * vicreg(z0)
        opt.zero_grad(); loss.backward(); opt.step()
        with torch.no_grad():
            for pt, po in zip(m.tgt.parameters(), m.enc.parameters()): pt.mul_(0.99).add_(0.01 * po)
    return m

@torch.no_grad()
def rollout(m, z, K):
    out = []
    for k in range(K):
        if m.nested:
            if k % H == 0: anchor = m.slow(z)
            z = m.step(z, anchor, torch.full((len(z), 1), (k % H) / H))
        else: z = m.step(z, None, None)
        out.append(z)
    return out

def probe_fit(m, O, P, steps=1500):
    """small learned readout (same for every model): summary -> both balls' positions"""
    with torch.no_grad():
        Z = m.code(O.reshape(-1, O.shape[-1]), True); Y = P.reshape(-1, P.shape[-1])
    mu, sd = Z.mean(0), Z.std(0) + 1e-6
    torch.manual_seed(1); net = mlp(Z.shape[1], 256, Y.shape[1]); opt = torch.optim.Adam(net.parameters(), 2e-3)
    for it in range(steps):
        i = torch.randint(0, len(Z), (512,)); loss = ((net((Z[i] - mu) / sd) - Y[i]) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    net.eval()
    return lambda z: net((z - mu) / sd).detach()

@torch.no_grad()
def horizon_err(m, pr, O, P, t0, Ks):
    zs = rollout(m, m.code(O[:, t0], True), max(Ks))
    return {k: float(((pr(zs[k - 1]) - P[:, t0 + k]).reshape(-1, 2, 2).norm(dim=-1)).mean()) for k in Ks}

@torch.no_grad()
def error_stream(m, O):
    """one-step prediction error vectors e_t = z_t - predicted z_t, t = 1..T-1"""
    N, TT = O.shape[:2]; E = torch.zeros(N, TT, m.D)
    for t in range(1, TT):
        zp = m.code(O[:, t - 1], True); z = m.code(O[:, t], True)
        pred = m.step(zp, m.slow(zp), torch.zeros(N, 1)) if m.nested else m.step(zp, None, None)
        E[:, t] = z - pred
    return E

class FlyReadout:
    """The flybrain as a readout of the error stream (never an input to the model).
       Mushroom body: 51 glomeruli (random tunings of the error) with divisive gain control -> 1917 Kenyon cells
       on 3-10 random claws -> APL winner-take-all at 5% -> 5 MBON compartments whose synapses depress on use and
       recover at their own rates (fast to slow). High MBON drive = this kind of error hasn't been seen lately.
       Ring: 16 wedges tuned to directions of the error (2-D projection), leaky integration; bump sharpness (PVA)
       = errors keep pointing the same way."""
    def __init__(self, D, seed, train_err):
        r = np.random.default_rng(seed + 777)
        self.Wg = torch.tensor(r.normal(0, 1, (51, D)), dtype=torch.float32)
        cl = np.zeros((1917, 51), np.float32)
        for j in range(1917): cl[j, r.choice(51, r.integers(3, 11), replace=False)] = 1
        self.Wk = torch.tensor(cl); self.K = 96
        # ring reads the error along the two directions in which normal errors vary most (fixed from training data)
        e = train_err.reshape(-1, D); e = e - e.mean(0)
        _, _, Vt = torch.linalg.svd(e[torch.randperm(len(e))[:20000]], full_matrices=False)
        self.R = Vt[:2].T
        self.th = torch.arange(16) * (2 * np.pi / 16)
    def kc(self, e):
        g = torch.relu(e @ self.Wg.T); g = g / (1e-6 + g.sum(-1, keepdim=True))
        g = g - g.mean(-1, keepdim=True)
        k = g @ self.Wk.T; top = k.topk(self.K, -1).indices
        return torch.zeros_like(k).scatter_(-1, top, 1.0)
    def run(self, E):
        N, TT, _ = E.shape; taus = [3, 6, 12, 24, 48]
        w = torch.ones(len(taus), N, 1917); mbon = torch.zeros(N, TT); pva = torch.zeros(N, TT)
        ring = torch.zeros(N, 16)
        for t in range(1, TT):
            c = self.kc(E[:, t])
            mbon[:, t] = ((w * c[None]).sum(-1) / self.K).mean(0)
            for i, tau in enumerate(taus): w[i] = w[i] + (1 - w[i]) / tau - 0.5 * w[i] * c
            v = E[:, t] @ self.R; ang = torch.atan2(v[:, 1], v[:, 0]); mag = v.norm(dim=-1, keepdim=True)
            drive = torch.relu(torch.cos(self.th[None] - ang[:, None])) * mag
            ring = 0.8 * ring + 0.2 * drive
            vec = (ring * torch.exp(1j * self.th[None])).sum(-1)
            pva[:, t] = vec.abs() / (ring.sum(-1) + 1e-9)
        return mbon, pva

def auc(pos, neg):
    pos, neg = np.sort(np.asarray(pos)), np.sort(np.asarray(neg))
    return float((np.searchsorted(neg, pos, 'left') + np.searchsorted(neg, pos, 'right')).sum() / (2 * len(pos) * len(neg)))

def zsc(x, ref):
    r = ref[:, 5:].flatten(); return (x - r.mean()) / (r.std() + 1e-9)

if __name__ == "__main__":
    seeds = [int(s) for s in sys.argv[1:]] or [0]
    Ks = [1, 4, 8, 16, 24, 32, 48]
    Otr, Ptr = dataset(100, 2000)
    Ote, Pte = dataset(200, 300)
    events = {ev: dataset(300 + i, 300, ev) for i, ev in enumerate(['gravity_flip', 'speed_kick', 'third_ball'])}
    names = [x for x in [("flat", 0), ("nested", 1)] if x[0] in os.environ.get("ONLY", "flat,nested").split(",")]
    out = {}
    for name, nested in names:
        for sd in seeds:
            m = train(Model(nested, sd), Otr); pr = probe_fit(m, Otr[:400], Ptr[:400])
            r = {"horizon_err": horizon_err(m, pr, Ote, Pte, 4, Ks)}
            Etr = error_stream(m, Otr[:300]); fly = FlyReadout(m.D, sd, Etr[:, 5:])
            Ec = error_stream(m, Ote); mbc, pvc = fly.run(Ec); rawc = Ec.norm(dim=-1)
            det = {}
            for ev, (Oe, Pe) in events.items():
                Ee = error_stream(m, Oe); mbe, pve = fly.run(Ee); rawe = Ee.norm(dim=-1)
                win = slice(EV, EV + 6)
                sc = {"raw error": (zsc(rawe, rawc), zsc(rawc, rawc)),
                      "fly: mushroom body": (zsc(mbe, mbc), zsc(mbc, mbc)),
                      "fly: ring": (zsc(pve, pvc), zsc(pvc, pvc))}
                sc["fly: both"] = (sc["fly: mushroom body"][0] + sc["fly: ring"][0], sc["fly: mushroom body"][1] + sc["fly: ring"][1])
                sc["raw + fly"] = (sc["raw error"][0] + sc["fly: both"][0], sc["raw error"][1] + sc["fly: both"][1])
                det[ev] = {k: auc(a[:, win].flatten().numpy(), b[:, win].flatten().numpy()) for k, (a, b) in sc.items()}
            r["detect_auc"] = det
            out.setdefault(name, []).append(r); print(name, sd, json.dumps(r), flush=True)
            json.dump(out, open(f"v2_results_{os.environ.get('TAG','run')}.json", "w"), indent=1)
    base = {k: float((Pte[:, 4] - Pte[:, 4 + k]).reshape(-1, 2, 2).norm(dim=-1).mean()) for k in Ks}
    print("stay_put", json.dumps(base))
