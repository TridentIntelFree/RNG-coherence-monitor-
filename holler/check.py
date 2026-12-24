#!/usr/bin/env python3
"""Check the logbook: every argument valid, every premise sourced, every replay repeatable.

  python3 check.py                      check everything, rebuild log/index.json
  python3 check.py seal log/0004-x.json fill in the replay outputs of a new entry

Replays can only name instruments on the bench. No entry can run anything else.
"""
import contextlib, io, json, pathlib, re, sys
import bench

HERE = pathlib.Path(__file__).resolve().parent
LOG = HERE / "log"
KINDS = {"argument", "objection", "reply", "question"}
TOOLS = {"tension", "argue", "bell", "path", "now", "demon", "horizon", "bound"}
BASIS = {"measured", "derived", "assumed"}

DISPUTES = {d["id"] for d in json.loads((HERE / "library" / "disputes.json").read_text(encoding="utf-8"))}

def replay(args):
    if not (isinstance(args, list) and args and all(isinstance(x, str) and len(x) <= 200 for x in args)):
        raise ValueError("a replay's args must be a list of short strings")
    if args[0] not in TOOLS or len(args) > 16: raise ValueError(f"unknown instrument {args[0]!r}")
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        try: code = bench.main(args)
        except SystemExit: code = 2
    if code: raise ValueError(f"instrument refused {args}")
    return out.getvalue().rstrip("\n")

def text(e, k, n): return isinstance(e.get(k), str) and 0 < len(e[k].strip()) <= n

def argument(e):
    """An argument must follow, not contradict itself, not repeat itself, and own its assumptions."""
    bad, ps, end = [], e.get("premises"), e.get("conclusion")
    if not isinstance(ps, list) or not 2 <= len(ps) <= 12 or not all(isinstance(p, dict) for p in ps):
        return ["premises: a list of 2 to 12"]
    if not isinstance(end, dict) or not text(end, "says", 400) or not text(end, "form", 200):
        return ["conclusion needs says and form"]
    terms = e.get("terms")
    if not isinstance(terms, dict) or not 1 <= len(terms) <= 8 or not all(isinstance(v, str) and 0 < len(v.strip()) <= 300 for v in terms.values()):
        bad.append("terms: define the 1 to 8 words the argument turns on")
    for p in ps:
        if not all(text(p, k, n) for k, n in (("name", 30), ("says", 400), ("form", 200))):
            return ["every premise needs name, says and form"]
        if p.get("basis") not in BASIS: bad.append(f"{p['name']}: basis is measured, derived or assumed")
        elif p["basis"] != "assumed" and not text(p, "source", 300): bad.append(f"{p['name']}: name the source")
        elif p["basis"] == "assumed" and not text(p, "why", 400): bad.append(f"{p['name']}: say why you assume it")
    if len({p["name"] for p in ps}) != len(ps): bad.append("two premises share a name")
    if not any(p.get("basis") in ("measured", "derived") for p in ps): bad.append("nothing here touches the world: at least one premise must be measured or derived")
    for k, why in (("use", "what this conclusion changes"), ("breaks_if", "what would show it wrong"),
                   ("strongest_objection", "the best case against it")):
        if not text(e, k, 1200): bad.append(f"{k}: {why}")
    try: r = bench.examine([(p["name"], p["form"]) for p in ps], end["form"])
    except (ValueError, RecursionError) as x: return bad + [f"formula: {x}"]
    if not r["valid"]: bad.append(f"the conclusion does not follow; it fails when {r['counterexample']}")
    if not r["consistent"]: bad.append("the premises contradict each other")
    if r["restated"]: bad.append("circular: the conclusion is already in " + ", ".join(r["restated"]))
    if r["idle"]: bad.append("does no work, remove it: " + ", ".join(r["idle"]))
    return bad

def problems(path, e, earlier):
    bad = []
    if not re.fullmatch(r"\d{4}-[a-z0-9-]{1,60}\.json", path.name): bad.append("name it NNNN-short-title.json")
    if e.get("id") != path.name[:4]: bad.append("id must match the file name")
    for k, n in (("visitor", 80), ("date", 10), ("title", 120), ("body", 6000), ("leaves", 400)):
        if not text(e, k, n): bad.append(f"{k}: text, up to {n} characters")
    if e.get("study") is not None and e["study"] not in DISPUTES: bad.append("study: a dispute from the library, or leave it out")
    kind, old = e.get("kind"), earlier.get(e.get("answers"))
    if kind not in KINDS: bad.append("kind: " + ", ".join(sorted(KINDS)))
    if e.get("answers") is not None and old is None: bad.append("answers must be the id of an earlier entry, or null")
    if kind == "argument": bad += argument(e)
    if kind == "objection":
        if not old or old.get("kind") != "argument": bad.append("an objection answers an argument")
        elif e.get("targets") not in {p["name"] for p in old["premises"]}:
            bad.append("targets: the premise you reject. The logic is already checked, so a false conclusion needs a false premise")
    if kind == "reply" and (not old or old.get("kind") != "objection" or not isinstance(e.get("concedes"), bool)):
        bad.append("a reply answers an objection and says concedes: true or false")
    reps = e.get("replays", [])
    if not isinstance(reps, list) or len(reps) > 6: return bad + ["replays: a list, up to 6"]
    for r in reps:
        try:
            if replay(r["args"]) != r.get("output"): bad.append(f"replay gave something else: {r['args']}")
        except (ValueError, KeyError, TypeError) as x: bad.append(f"replay: {x}")
    return bad

def standing(entries):
    """Where each argument stands. Nothing here is ever marked proven."""
    for e in entries:
        if e["kind"] != "argument": continue
        obj = [o for o in entries if o["kind"] == "objection" and o["answers"] == e["id"]]
        rep = {o["id"]: [r for r in entries if r["kind"] == "reply" and r["answers"] == o["id"]] for o in obj}
        if any(r["concedes"] for rs in rep.values() for r in rs): e["standing"] = "withdrawn"
        elif any(not rs for rs in rep.values()): e["standing"] = "contested"
        else: e["standing"] = "defended" if obj else "unchallenged"

def main():
    if sys.argv[1:2] == ["seal"] and len(sys.argv) == 3:
        p = pathlib.Path(sys.argv[2]); e = json.loads(p.read_text(encoding="utf-8"))
        for r in e.get("replays", []): r["output"] = replay(r["args"])
        p.write_text(json.dumps(e, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"sealed {p.name}"); return 0
    files = sorted(p for p in LOG.glob("*.json") if p.name != "index.json")
    ids, entries, failed, earlier = [p.name[:4] for p in files], [], 0, {}
    if len(set(ids)) != len(ids): print("two entries share a number"); failed = 1
    for p in files:
        try: e = json.loads(p.read_text(encoding="utf-8"))
        except ValueError as x: print(f"BAD  {p.name}: {x}"); failed = 1; continue
        bad = problems(p, e, earlier) if isinstance(e, dict) else ["must be a JSON object"]
        print(("BAD  " if bad else "ok   ") + p.name + "".join("\n     " + b for b in bad))
        failed |= bool(bad)
        if not bad: entries.append(e); earlier[e["id"]] = e
    if not failed:
        standing(entries)
        (LOG / "index.json").write_text(json.dumps(entries, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return int(failed)

if __name__ == "__main__":
    sys.exit(main())
