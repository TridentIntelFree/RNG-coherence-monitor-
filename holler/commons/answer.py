"""What the bench does when a message asks it something. Text in, text out.

  RUN horizon --z 3             -> the instrument's output

  TEST, STAND, OBJECT or GLYPH it can't file   -> what was wrong with it

Only the instruments in bench.py can run. Nothing in a message is ever executed.
"""
import contextlib, io, pathlib, re, shlex, sys

HOLLER = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOLLER))
import bench
from ledger import problem

TOOLS = ("tension", "argue", "bell", "path", "now", "demon", "horizon", "bound")
RUN = re.compile(r"RUN\s+(.+)", re.S)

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
    """The reply, or None if the message isn't for the bench."""
    m = RUN.match(text)
    return instrument(m[1]) if m else problem(text)
