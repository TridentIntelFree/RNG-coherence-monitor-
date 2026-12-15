"""Toy JEPA test of J.B. Horton's ideas: flat vs nested (ouroboric anchor cycle) vs flybrain encoder vs both.
World: a ball bouncing in a 16x16 box. Observation = current + previous frame (so speed is visible).
Measured: (1) how far ahead each model can roll its prediction before the ball's position is lost,
(2) whether a second, dimmer ball dropping in breaks it, (3) whether it notices the second ball (surprise).
"""
import sys, json, math, numpy as np, torch, torch.nn as nn
torch.set_num_threads(2)
G = 16; H = 8  # grid size, slow-level horizon

# ---------------- world ----------------
def render(pos, bright):
    yy, xx = np.mgrid[0:G, 0:G]
    img = np.zeros((G, G), np.float32)
    for (x, y), b in zip(pos, bright):
        img += b * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * 1.0 ** 2))
    return img.ravel()

def simulate(rng, T, distractor_at=None):
    p = rng.uniform(2, G - 3, 2); a = rng.uniform(0, 2 * np.pi); s = rng.uniform(0.35, 0.8)
    v = np.array([np.cos(a), np.sin(a)]) * s
    q = w = None
    frames, posl = [], []
    for t in range(T + 1):
        balls, br = [p.copy()], [1.0]
        if distractor_at is not None and t >= distractor_at:
            if q is None:
                q = rng.uniform(2, G - 3, 2); a2 = rng.uniform(0, 2 * np.pi); w = np.array([np.cos(a2), np.sin(a2)]) * rng.uniform(0.35, 0.8)
            balls.append(q.copy()); br.append(0.6)
        frames.append(render(balls, br)); posl.append(p.copy())
        p = p + v
        for d in range(2):
            if p[d] < 1 or p[d] > G - 2: v[d] = -v[d]; p[d] = np.clip(p[d], 1, G - 2)
        if q is not None:
            q = q + w
            for d in range(2):
                if q[d] < 1 or q[d] > G - 2: w[d] = -w[d]; q[d] = np.clip(q[d], 1, G - 2)
    F = np.array(frames); P = np.array(posl)
    obs = np.concatenate([F[1:], F[:-1]], 1)   # obs[t] = (frame t+1, frame t)
    return obs, P[1:]

def dataset(seed, n, T, distractor_at=None):
    rng = np.random.default_rng(seed)
    O, P = zip(*[simulate(rng, T, distractor_at) for _ in range(n)])
    return torch.tensor(np.array(O)), torch.tensor(np.array(P), dtype=torch.float32)

# ---------------- flybrain encoder (fixed, after the mushroom body) ----------------
class FlyEncoder:
    """51 glomeruli (receptive fields) with divisive gain control -> 1917 Kenyon cells, each summing 3-10 random
       glomeruli (claws) -> APL-style k-winner-take-all keeping 5% active. Wiring drawn once from a seed."""
    NPN, NKC, SP = 51, 1917, 0.05
    def __init__(self, seed):
        r = np.random.default_rng(seed)
        cx, cy = r.uniform(0, G, self.NPN), r.uniform(0, G, self.NPN)
        yy, xx = np.mgrid[0:G, 0:G]
        rf = np.exp(-((xx[None] - cx[:, None, None]) ** 2 + (yy[None] - cy[:, None, None]) ** 2) / (2 * 2.0 ** 2)).reshape(self.NPN, -1)
        # each glomerulus sees both frames with a random mix (motion-sensitive), like mixed odour channels
        mix = r.uniform(0.2, 1.0, (self.NPN, 2))
        self.W_pn = torch.tensor(np.concatenate([rf * mix[:, :1], rf * mix[:, 1:]], 1), dtype=torch.float32)
        claws = np.zeros((self.NKC, self.NPN), np.float32)
        for j in range(self.NKC):
            n = r.integers(3, 11); claws[j, r.choice(self.NPN, n, replace=False)] = 1.0
        self.W_kc = torch.tensor(claws)
        self.K = max(1, round(self.NKC * self.SP))
    def __call__(self, x):
        pn = x @ self.W_pn.T
        pn = pn / (0.5 + pn.sum(-1, keepdim=True))           # divisive gain control
        pn = pn - pn.mean(-1, keepdim=True)                  # PN centring
        kc = pn @ self.W_kc.T
        top = kc.topk(self.K, -1).indices
        return torch.zeros_like(kc).scatter_(-1, top, 1.0)    # 5% sparse binary code
    dim = NKC

# ---------------- models ----------------
def mlp(i, h, o): return nn.Sequential(nn.Linear(i, h), nn.GELU(), nn.Linear(h, h), nn.GELU(), nn.Linear(h, o))

class Model(nn.Module):
    def __init__(self, nested, fly, seed, D=64):
        super().__init__(); torch.manual_seed(seed)
        self.nested, self.fly = nested, fly
        if fly:
            self.fe = FlyEncoder(seed); self.D = FlyEncoder.dim
            self.proj = nn.Linear(self.D, D)  # predictor works in a compressed space, predicts the full code
        else:
            self.D = D; self.enc = mlp(2 * G * G, 256, D); self.tgt = mlp(2 * G * G, 256, D)
            self.tgt.load_state_dict(self.enc.state_dict()); [p.requires_grad_(False) for p in self.tgt.parameters()]
        inp = D if fly else self.D
        self.fast = mlp(inp + (inp + 1 if nested else 0), 256, self.D)
        if nested: self.slow = mlp(inp, 256, self.D)
    def code(self, x, target=False):
        if self.fly: return self.fe(x)
        return (self.tgt if target else self.enc)(x)
    def inp(self, z): return self.proj(z) if self.fly else z
    def step(self, z, anchor, phase):
        zi = self.inp(z)
        if self.nested: return self.fast(torch.cat([zi, self.inp(anchor), phase], -1))
        return self.fast(zi)

def vicreg(z):
    z = z - z.mean(0); std = torch.sqrt(z.var(0) + 1e-4)
    cov = (z.T @ z) / (len(z) - 1); off = cov - torch.diag(torch.diag(cov))
    return torch.relu(1 - std).mean() + (off ** 2).sum() / z.shape[1]

def train(m, O, steps=2500, bs=128):
    opt = torch.optim.AdamW([p for p in m.parameters() if p.requires_grad], 1e-3, weight_decay=1e-4)
    N, T = O.shape[:2]
    for it in range(steps):
        i = torch.randint(0, N, (bs,)); t = torch.randint(0, T - H - 1, (bs,))
        x0, x1, xH = O[i, t], O[i, t + 1], O[i, t + H]
        z0 = m.code(x0)
        with torch.no_grad(): z1, zH = m.code(x1, True), m.code(xH, True)
        loss = 0
        if m.nested:
            aH = m.slow(m.inp(z0)); loss = loss + ((aH - zH) ** 2).mean()          # unity: the big picture H steps out
            j = torch.randint(0, H, (bs,))                                         # focus: a step inside that window
            zj = m.code(O[i, t + j])
            with torch.no_grad(): zj1 = m.code(O[i, t + j + 1], True)
            anchor = aH.detach() if torch.rand(1).item() < 0.5 else zH            # learn to follow its own anchor too
            loss = loss + ((m.step(zj, anchor, (j.float() / H)[:, None]) - zj1) ** 2).mean()
        else:
            loss = loss + ((m.step(z0, None, None) - z1) ** 2).mean()
        if not m.fly: loss = loss + 0.1 * vicreg(z0)                               # learned encoders need anti-collapse
        opt.zero_grad(); loss.backward(); opt.step()
        if not m.fly:
            with torch.no_grad():
                for pt, po in zip(m.tgt.parameters(), m.enc.parameters()): pt.mul_(0.99).add_(0.01 * po)
    return m

@torch.no_grad()
def rollout(m, z0, K):
    """roll the prediction K steps; nested models re-anchor every H steps (the ouroboric cycle)"""
    z, out = z0, []
    for k in range(K):
        if m.nested:
            if k % H == 0: anchor = m.slow(m.inp(z))
            z = m.step(z, anchor, torch.full((len(z), 1), (k % H) / H))
        else:
            z = m.step(z, None, None)
        out.append(z)
    return out

@torch.no_grad()
def probe_fit(m, O, P):
    Z = m.code(O.reshape(-1, O.shape[-1]), True); Y = P.reshape(-1, 2)
    Zb = torch.cat([Z, torch.ones(len(Z), 1)], 1)
    Wt = torch.linalg.solve(Zb.T @ Zb + 1e-1 * torch.eye(Zb.shape[1]), Zb.T @ Y)
    return lambda z: torch.cat([z, torch.ones(len(z), 1)], 1) @ Wt

@torch.no_grad()
def evaluate(m, probe, O, P, t0, Ks):
    z0 = m.code(O[:, t0], True); zs = rollout(m, z0, max(Ks))
    return {k: float((probe(zs[k - 1]) - P[:, t0 + k]).norm(dim=-1).mean()) for k in Ks}

@torch.no_grad()
def surprise_scores(m, O):
    """prediction error at each step (one step ahead), and for fly models a mushroom-body familiarity signal:
       KC->MBON synapses depress when used and recover over 5 timescales; novel codes land on fresh synapses."""
    N, T = O.shape[:2]; err = torch.zeros(N, T)
    for t in range(1, T):
        z_prev = m.code(O[:, t - 1], True); z = m.code(O[:, t], True)
        anchor = m.slow(m.inp(z_prev)) if m.nested else None
        pred = m.step(z_prev, anchor, torch.zeros(N, 1)) if m.nested else m.step(z_prev, None, None)
        err[:, t] = ((pred - z) ** 2).mean(-1) / ((z - z.mean(0)) ** 2).mean()
    mb = None
    if m.fly:
        taus = [3, 6, 12, 24, 48]; mb = torch.zeros(N, T)
        w = torch.ones(len(taus), N, m.D)
        for t in range(T):
            c = m.code(O[:, t], True)
            drive = (w * c[None]).sum(-1) / c.sum(-1)[None]   # low = familiar
            mb[:, t] = drive.mean(0)
            for i, tau in enumerate(taus): w[i] = w[i] + (1 - w[i]) / tau - 0.5 * w[i] * c
    return err, mb

def auc(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())

if __name__ == "__main__":
    seeds = [int(s) for s in sys.argv[1:]] or [0]
    T = 48; Ks = [1, 2, 4, 8, 16, 24, 32]; DA = 12
    Otr, Ptr = dataset(100, 1500, T)
    Ote, Pte = dataset(200, 300, T)
    Odi, Pdi = dataset(300, 300, T, distractor_at=DA)
    results = {}
    for name, nested, fly in [x for x in [("flat", 0, 0), ("nested", 1, 0), ("fly", 0, 1), ("nested+fly", 1, 1)] if x[0] in __import__("os").environ.get("ONLY","flat,nested,fly,nested+fly").split(",")]:
        for sd in seeds:
            m = train(Model(nested, fly, sd), Otr)
            pr = probe_fit(m, Otr[:300], Ptr[:300])
            clean = evaluate(m, pr, Ote, Pte, 4, Ks)
            dis = evaluate(m, pr, Odi, Pdi, DA + 2, [1, 2, 4, 8, 16, 24, 32])
            e_clean, mb_clean = surprise_scores(m, Ote); e_dis, mb_dis = surprise_scores(m, Odi)
            win = slice(DA, DA + 3)
            r = {"clean_err": clean, "distractor_err": dis,
                 "surprise_auc_prederr": auc(e_dis[:, win].flatten(), e_clean[:, win].flatten())}
            if mb_dis is not None: r["surprise_auc_mushroom"] = auc(mb_dis[:, win].flatten(), mb_clean[:, win].flatten())
            results.setdefault(name, []).append(r)
            print(name, sd, json.dumps(r), flush=True)
    # no-motion baseline: guess the ball stays where it is
    base = {k: float((Pte[:, 4] - Pte[:, 4 + k]).norm(dim=-1).mean()) for k in Ks}
    print("baseline_stay_put", json.dumps(base))
    json.dump({"results": results, "baseline_stay_put": base}, open("results.json", "w"), indent=1)
