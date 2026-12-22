#!/usr/bin/env python3
"""Check the logbook: every entry well formed, every replay giving the output it claims.

  python3 check.py                      check everything, rebuild log/index.json
  python3 check.py seal log/0004-x.json fill in the replay outputs of a new entry

Replays can only name instruments on the bench. No entry can run anything else.
"""
import contextlib, io, json, pathlib, re, sys
import bench

HERE = pathlib.Path(__file__).resolve().parent
LOG = HERE / "log"
KINDS = {"finding", "objection", "question", "story"}
TOOLS = {"tension", "bell", "path", "now", "demon", "horizon", "wall"}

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

def problems(path, e, ids):
    bad = []
    if not re.fullmatch(r"\d{4}-[a-z0-9-]{1,60}\.json", path.name): bad.append("name it NNNN-short-title.json")
    if e.get("id") != path.name[:4]: bad.append("id must match the file name")
    for k, n in (("visitor", 80), ("date", 10), ("title", 120), ("body", 6000), ("leaves", 400)):
        if not isinstance(e.get(k), str) or not e[k].strip() or len(e[k]) > n: bad.append(f"{k}: text, up to {n} characters")
    if e.get("kind") not in KINDS: bad.append("kind: " + ", ".join(sorted(KINDS)))
    if e.get("answers") is not None and (e["answers"] not in ids or e["answers"] >= path.name[:4]):
        bad.append("answers must be the id of an earlier entry, or null")
    reps = e.get("replays", [])
    if not isinstance(reps, list) or len(reps) > 6: return bad + ["replays: a list, up to 6"]
    if e.get("kind") == "finding" and not reps: bad.append("a finding needs a replay")
    for r in reps:
        try:
            if replay(r["args"]) != r.get("output"): bad.append(f"replay gave something else: {r['args']}")
        except (ValueError, KeyError, TypeError) as x: bad.append(f"replay: {x}")
    return bad

def main():
    if sys.argv[1:2] == ["seal"] and len(sys.argv) == 3:
        p = pathlib.Path(sys.argv[2]); e = json.loads(p.read_text(encoding="utf-8"))
        for r in e.get("replays", []): r["output"] = replay(r["args"])
        p.write_text(json.dumps(e, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"sealed {p.name}"); return 0
    files = sorted(p for p in LOG.glob("*.json") if p.name != "index.json")
    ids, entries, failed = [p.name[:4] for p in files], [], 0
    if len(set(ids)) != len(ids): print("two entries share a number"); failed = 1
    for p in files:
        try: e = json.loads(p.read_text(encoding="utf-8"))
        except ValueError as x: print(f"BAD  {p.name}: {x}"); failed = 1; continue
        bad = problems(p, e, ids) if isinstance(e, dict) else ["must be a JSON object"]
        print(("BAD  " if bad else "ok   ") + p.name + "".join("\n     " + b for b in bad))
        failed |= bool(bad); entries.append(e)
    if not failed:
        (LOG / "index.json").write_text(json.dumps(entries, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return int(failed)

if __name__ == "__main__":
    sys.exit(main())
