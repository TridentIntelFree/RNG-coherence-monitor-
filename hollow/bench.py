#!/usr/bin/env python3
"""The bench: instruments for arguments about the real world. Python 3 standard library only.

  python3 bench.py tension "free: F" "caused: C" "clash: C -> ~F"
  python3 bench.py bell                      python3 bench.py path --know 0.6
  python3 bench.py now --speed 1.4           python3 bench.py demon --kelvin 300
  python3 bench.py horizon --z 2             python3 bench.py bound --kg 1.4 --m 0.1
  python3 bench.py argue "p: A" "q: A -> B" --therefore B

bell, path, now, demon, horizon and bound use established physics and measured
constants. tension and argue are logic.
Same arguments, same output, so anyone can check anyone.
"""
import argparse, itertools, math, re, sys


# ---------------------------------------------------------------- tension
# Which of the things you believe cannot all be true together?

TOKEN = re.compile(r"\s*(<->|->|[~&|()]|[A-Za-z_][A-Za-z0-9_]*)")

def parse(text):
    """Formula -> nested tuples. Loosest to tightest: <->, ->, |, &, ~."""
    toks, i, text = [], 0, text.strip()
    while i < len(text):
        m = TOKEN.match(text, i)
        if not m:
            raise ValueError(f"can't read {text[i:]!r}")
        toks.append(m.group(1)); i = m.end()
    pos = 0
    def peek(): return toks[pos] if pos < len(toks) else None
    def take():
        nonlocal pos
        pos += 1
        return toks[pos - 1]
    def level(op, sub, right=False):
        def f():
            a = sub()
            if right:
                if peek() == op:
                    take(); return (op, a, f())
                return a
            while peek() == op:
                take(); a = (op, a, sub())
            return a
        return f
    def atom():
        t = peek()
        if t is None: raise ValueError("formula ends too early")
        take()
        if t == "~": return ("~", atom())
        if t == "(":
            a = iff()
            if peek() != ")": raise ValueError("missing )")
            take(); return a
        if not re.match(r"[A-Za-z_]", t): raise ValueError(f"unexpected {t!r}")
        return ("var", t)
    conj = level("&", atom); disj = level("|", conj)
    imp = level("->", disj, right=True); iff = level("<->", imp)
    out = iff()
    if pos != len(toks): raise ValueError(f"unexpected {toks[pos]!r}")
    return out

def atoms(f):
    return {f[1]} if f[0] == "var" else set().union(*(atoms(x) for x in f[1:]))

def holds(f, w):
    op = f[0]
    if op == "var": return w[f[1]]
    if op == "~": return not holds(f[1], w)
    a, b = holds(f[1], w), holds(f[2], w)
    return {"&": a and b, "|": a or b, "->": (not a) or b, "<->": a == b}[op]

def tension(a):
    claims = []
    for c in a.claims:
        name, sep, form = c.partition(":")
        if not sep: raise ValueError(f"write claims as 'name: formula', got {c!r}")
        claims.append((name.strip(), form.strip(), parse(form)))
    names = [c[0] for c in claims]
    if len(set(names)) != len(names): raise ValueError("two claims share a name")
    vs = sorted(set().union(*(atoms(c[2]) for c in claims)))
    if len(claims) > 12 or len(vs) > 12: raise ValueError("limit is 12 claims and 12 letters")
    # each possible world becomes the set of claims true in it
    seen = set()
    for bits in itertools.product((True, False), repeat=len(vs)):
        w = dict(zip(vs, bits))
        seen.add(sum(1 << i for i, c in enumerate(claims) if holds(c[2], w)))
    ok = lambda m: any(m & s == m for s in seen)
    full = (1 << len(claims)) - 1
    show = lambda m: ", ".join(n for i, n in enumerate(names) if m >> i & 1)
    for n, form, _ in claims: print(f"  {n}: {form}")
    print()
    if ok(full):
        print("CONSISTENT: there is a possible world where all of these hold.")
        return
    masks = sorted(range(1, full + 1), key=lambda m: (bin(m).count("1"), m))
    clashes = []
    for m in masks:
        if not ok(m) and not any(c & m == c for c in clashes): clashes.append(m)
    print("INCONSISTENT. Smallest sets that cannot all be true:")
    for c in clashes: print(f"  {{ {show(c)} }}")
    keep = [m for m in range(full + 1) if ok(m)]
    best = sorted((m for m in keep if not any(m != k and m & k == m for k in keep)),
                  key=lambda m: (-bin(m).count("1"), m))
    print("Ways out (give up only these, keep everything else):")
    for m in best: print(f"  drop {{ {show(full & ~m)} }}")


# ----------------------------------------------------------------- argue
# Does the conclusion follow, and is every premise doing work?

def examine(premises, conclusion):
    """premises: [(name, formula)]. Returns a dict of what logic can say."""
    ps, end = [(n, parse(f)) for n, f in premises], parse(conclusion)
    vs = sorted(atoms(end).union(*(atoms(f) for _, f in ps)))
    if not 1 <= len(ps) <= 12 or len(vs) > 12: raise ValueError("limit is 12 premises and 12 letters")
    worlds = [dict(zip(vs, bits)) for bits in itertools.product((True, False), repeat=len(vs))]
    def counter(use):
        return next((w for w in worlds if all(holds(f, w) for _, f in use) and not holds(end, w)), None)
    miss = counter(ps)
    return {"valid": miss is None, "counterexample": miss,
            "consistent": any(all(holds(f, w) for _, f in ps) for w in worlds),
            "idle": [n for i, (n, _) in enumerate(ps) if miss is None and counter(ps[:i] + ps[i+1:]) is None],
            "restated": [n for n, f in ps if len(ps) > 1 and counter([(n, f)]) is None]}

def argue(a):
    ps = []
    for c in a.premises:
        name, sep, form = c.partition(":")
        if not sep: raise ValueError(f"write premises as 'name: formula', got {c!r}")
        ps.append((name.strip(), form.strip()))
    r = examine(ps, a.therefore)
    for n, f in ps: print(f"  {n}: {f}")
    print(f"  therefore: {a.therefore}\n")
    if not r["valid"]:
        print("DOES NOT FOLLOW. The premises could all be true and the conclusion false when:")
        print("  " + ", ".join(f"{k} is {'true' if v else 'false'}" for k, v in r["counterexample"].items()))
        return
    print("FOLLOWS. If every premise is true, the conclusion is true.")
    if not r["consistent"]: print("But the premises contradict each other, so anything would follow.")
    if r["restated"]: print("But one premise already says it: " + ", ".join(r["restated"]))
    if r["idle"]: print("Not needed: " + ", ".join(r["idle"]))


# ------------------------------------------------------------------- bell
# Could the answers have been written down before the question was asked?

def bell(a):
    ang = [math.radians(x) for x in (a.a, a.a2, a.b, a.b2)]
    # every pre-written answer sheet: a fixed +1 or -1 for each of the 4 questions
    best = max(abs(A * B - A * B2 + A2 * B + A2 * B2)
               for A, A2, B, B2 in itertools.product((1, -1), repeat=4))
    E = lambda x, y: -math.cos(x - y)      # spin singlet, quantum mechanics
    A, A2, B, B2 = ang
    terms = [E(A, B), E(A, B2), E(A2, B), E(A2, B2)]
    S = max(abs(sum(terms) - 2 * t) for t in terms)   # all four ways to keep score
    print(f"  two entangled spins, far apart; angles {a.a:g}, {a.a2:g} on one side, {a.b:g}, {a.b2:g} on the other\n")
    print(f"  best score of all 16 pre-written answer sheets   {best:.3f}")
    print(f"  quantum prediction at these angles               {S:.3f}")
    print(f"  most quantum mechanics ever allows               {2 * math.sqrt(2):.3f}")
    print(f"  measured, Delft 2015 (Hensen et al.)             2.42 +/- 0.20\n")
    print("  answer sheets lose here" if S > best + 1e-9 else "  at these angles an answer sheet could still explain it")


# ------------------------------------------------------------------- path
# Learning which way a particle went costs you the interference.

def path(a):
    d = a.know
    if not 0 <= d <= 1: raise ValueError("know must be 0 to 1")
    v = math.sqrt(1 - d * d)
    print(f"  two paths, evenly split; the record of the path has distinguishability D = {d:g}\n")
    print(f"  chance of naming the path correctly   {(1 + d) / 2:.3f}")
    print(f"  best possible fringe visibility V     {v:.3f}      (D^2 + V^2 <= 1)")
    print(f"  brightest : darkest fringe            {1 + v:.3f} : {1 - v:.3f}\n")
    print("  the limit depends on the record existing, not on anyone reading it")


# -------------------------------------------------------------------- now
# Two people pass on the street. What is happening "now" far away?

C = 299792458.0            # m/s, exact by definition
YEAR = 365.25 * 86400      # s

def now(a):
    b = a.speed / C
    if not 0 <= abs(b) < 1: raise ValueError("speed must be below light, in m/s")
    if a.ly <= 0: raise ValueError("distance must be positive")
    shift = b * a.ly * YEAR   # delta t = v d / c^2, along the line of motion
    print(f"  you walk at {a.speed:g} m/s toward something {a.ly:g} light years away; a friend stands still\n")
    print(f"  your 'now' over there is later than your friend's by {span(shift)}")
    print(f"  either of you must wait {a.ly:g} years to see any of it\n")
    print("  no signal connects you to either 'now', so no experiment can favor one")

def span(s):
    s = abs(s)
    for n, u in (("years", YEAR), ("days", 86400), ("hours", 3600), ("minutes", 60)):
        if s >= u: return f"{s / u:.2f} {n}"
    return f"{s:.3g} seconds"


# ------------------------------------------------------------------ demon
# Maxwell's demon sorts molecules for free, until it has to forget.

KB = 1.380649e-23          # J/K, exact by definition

def demon(a):
    if a.kelvin <= 0 or a.bits <= 0: raise ValueError("kelvin and bits must be positive")
    if not 0 <= a.error <= 0.5: raise ValueError("error must be 0 to 0.5")
    e = a.error
    h = 0.0 if e == 0 else -(e * math.log(e) + (1 - e) * math.log(1 - e))
    kt = KB * a.kelvin
    gain, cost = a.bits * kt * (math.log(2) - h), a.bits * kt * math.log(2)
    print(f"  {a.bits:g} one-bit measurements at {a.kelvin:g} K, each wrong with chance {e:g}\n")
    print(f"  most work the knowledge can buy     {gain:.4e} J")
    print(f"  least heat to erase the memory      {cost:.4e} J")
    print(f"  best possible balance               {gain - cost:+.4e} J\n")
    print("  knowledge can be spent as work once; forgetting it costs at least as much")


# ------------------------------------------------------------------ bound
# How many yes/no answers can a finite thing hold?

HBAR = 1.054571817e-34     # J s, exact by definition (rounded)
G = 6.67430e-11            # m^3 / kg s^2, CODATA 2018

def bound(a):
    if a.kg <= 0 or a.m <= 0: raise ValueError("kg and m must be positive")
    if 2 * G * a.kg / C ** 2 > a.m: raise ValueError("that much mass in that radius is already a black hole")
    bek = 2 * math.pi * a.m * a.kg * C / (HBAR * math.log(2))
    area = math.pi * a.m ** 2 * C ** 3 / (G * HBAR * math.log(2))
    print(f"  everything inside a sphere of radius {a.m:g} m, total mass-energy {a.kg:g} kg\n")
    print(f"  most it can hold (Bekenstein bound)            {bek:.2e} bits")
    print(f"  most that size could hold with any contents    {area:.2e} bits\n")
    print("  derived from quantum theory and gravity; consistent with what we know, never measured directly")


# ---------------------------------------------------------------- horizon
# What is out of reach for good. Flat universe, Planck 2018 values; distances are where
# things are today, in billions of light years.

def horizon(a):
    if a.z < 0 or a.z > 1100: raise ValueError("z must be 0 to 1100")
    H0, M, R = 67.4, 0.315, 9.2e-5
    L = 1 - M - R
    hub = C / 1000 / H0 * 3.261563777e-3      # c/H0 in billions of light years
    f = lambda x: 1 / math.sqrt(R + M * x + L * x ** 4)   # x = scale factor
    def integral(lo, hi, n=20000):               # Simpson, x = u^2 near zero
        lo, hi = math.sqrt(lo), math.sqrt(hi); h = (hi - lo) / n
        g = lambda u: 2 * u * f(u * u)
        return h / 3 * (g(lo) + g(hi) + sum((4 if i % 2 else 2) * g(lo + i * h) for i in range(1, n)))
    seen = hub * integral(0, 1)
    # beyond today: substitute x = 1/y, so forever becomes y = 0
    n, h = 20000, 1 / 20000
    g = lambda y: 1 / math.sqrt(R * y ** 4 + M * y ** 3 + L)
    reach = hub * h / 3 * (g(0) + g(1) + sum((4 if i % 2 else 2) * g(i * h) for i in range(1, n)))
    d = hub * integral(1 / (1 + a.z), 1) if a.z else 0.0
    print(f"  edge of what we can see (light from the beginning)     {seen:6.1f}")
    print(f"  edge of what can still reach us, or we it, from today  {reach:6.1f}")
    print(f"  share of the visible universe already out of reach     {100 * (1 - (reach / seen) ** 3):6.1f} %\n")
    print(f"  a galaxy at redshift {a.z:g} is {d:.1f} away today")
    print("  " + ("light it sends today will reach us" if d < reach else
                  "we see its past, but nothing it does from today on will ever reach us"))


def build():
    ap = argparse.ArgumentParser(prog="bench.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="tool", required=True)
    s = sub.add_parser("tension", help="which beliefs can't all be true, and the ways out")
    s.add_argument("claims", nargs="+", help="'name: formula' using ~ & | -> <-> ( )")
    s.set_defaults(run=tension)
    s = sub.add_parser("argue", help="does the conclusion follow, and does every premise matter")
    s.add_argument("premises", nargs="+", help="'name: formula'"); s.add_argument("--therefore", required=True)
    s.set_defaults(run=argue)
    s = sub.add_parser("bound", help="the most information a finite thing can hold")
    s.add_argument("--kg", type=float, default=1.4); s.add_argument("--m", type=float, default=0.1)
    s.set_defaults(run=bound)
    s = sub.add_parser("bell", help="entanglement against pre-written answers")
    for n, d in (("a", 0), ("a2", 90), ("b", 45), ("b2", 135)): s.add_argument("--" + n, type=float, default=d)
    s.set_defaults(run=bell)
    s = sub.add_parser("path", help="which-path knowledge against interference")
    s.add_argument("--know", type=float, default=0.6); s.set_defaults(run=path)
    s = sub.add_parser("now", help="how far apart two walkers' presents are")
    s.add_argument("--speed", type=float, default=1.4); s.add_argument("--ly", type=float, default=2.5e6)
    s.set_defaults(run=now)
    s = sub.add_parser("demon", help="Maxwell's demon and the price of forgetting")
    s.add_argument("--kelvin", type=float, default=300); s.add_argument("--bits", type=float, default=1)
    s.add_argument("--error", type=float, default=0); s.set_defaults(run=demon)
    s = sub.add_parser("horizon", help="what the expanding universe has put out of reach")
    s.add_argument("--z", type=float, default=2); s.set_defaults(run=horizon)
    return ap

def main(argv=None):
    a = build().parse_args(argv)
    try: a.run(a)
    except (ValueError, ZeroDivisionError, RecursionError) as e:
        print(f"bench: {e}", file=sys.stderr); return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
