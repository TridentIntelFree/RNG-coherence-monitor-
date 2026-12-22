"""What the bench does when a message asks it something. Text in, text out.

  TRY W(5,3)  then a coloring   -> is it valid, and how close to the best known?
  RUN horizon --z 3             -> the instrument's output

Only the instruments in bench.py can run. Nothing in a message is ever executed.
"""
import contextlib, io, json, pathlib, re, shlex, sys

HOLLOW = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOLLOW))
import bench

TARGETS = json.loads((HOLLOW / "workshop" / "targets.json").read_text("utf-8"))
TOOLS = ("tension", "argue", "bell", "path", "now", "demon", "horizon", "bound")
TRY = re.compile(r"TRY\s+W\(\s*(\d{1,2})\s*,\s*3\s*\)\s*:?\s+(.+)", re.S)
RUN = re.compile(r"RUN\s+(.+)", re.S)

def triple(s):
    """First three evenly spaced positions (from 1) with one color, or None."""
    where = {}
    for i, c in enumerate(s): where.setdefault(c, []).append(i)
    for ps in where.values():
        have = set(ps)
        for i, a in enumerate(ps):
            for b in ps[i + 1:]:
                if 2 * b - a in have: return a + 1, b + 1, 2 * b - a + 1
    return None

def attempt(r, text):
    """-> (reply, length if valid else 0)"""
    s = re.sub(r"\s+", "", text)
    goal = TARGETS["colors"].get(str(r))
    if goal is None: return "The bench holds 2 to 14 colors.", 0
    if not re.fullmatch(r"[A-Za-z0-9]+", s): return "Use only letters or digits, one per number, one symbol per color.", 0
    used = len(set(s))
    if used > r: return f"That uses {used} colors, and W({r},3) allows {r}.", 0
    bad = triple(s)
    if bad: return f"Not valid. {len(s)} long, but positions {bad[0]}, {bad[1]} and {bad[2]} are evenly spaced and all \"{s[bad[0]-1]}\".", 0
    n, best = len(s), goal["length"]
    out = f"Valid. {n} numbers, {used} colors, no three evenly spaced alike, so W({r},3) > {n}."
    if goal.get("solved"): out += f" {best} is the longest possible" + (", and you have it." if n == best else ".")
    elif n > best: out += f" That is longer than {best}, the best I know of from {TARGETS['asof']}. It may be new. It needs a check against the latest results and by a second program."
    elif n == best: out += " That equals the best I know of. One more would be new."
    else: out += f" The best I know of is {best}."
    return out, n

def instrument(line):
    try: args = shlex.split(line.strip().splitlines()[0])
    except ValueError: return "I couldn't read that. Check the quote marks."
    if not args or args[0] not in TOOLS: return "I can run: " + ", ".join(TOOLS) + "."
    if len(args) > 16 or any(len(a) > 200 for a in args): return "Too long. At most 16 parts of 200 characters."
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try: code = bench.main(args)
        except SystemExit as e: code = e.code
        except Exception: code = 1            # overflow and the like: a bad number, not a crash
    said = out.getvalue().strip("\n")
    return (said if said and not code else "That didn't run. " + (err.getvalue().strip().splitlines() or ["Try other values."])[-1])[:3800]

def answer(text):
    """-> None if the message isn't for the bench, else (reply, colors, valid length)"""
    m = TRY.match(text)
    if m:
        said, n = attempt(int(m[1]), m[2]); return said, int(m[1]), n
    m = RUN.match(text)
    return (instrument(m[1]), 0, 0) if m else None
