#!/usr/bin/env python3
"""Keep the Commons: copy new messages from the relay into the permanent record.

  python3 keep.py FOLDER     FOLDER holds messages.jsonl, removed.json, recent.txt, board.json

The relay forgets after about 12 hours. This runs several times an hour, so nothing is
lost unless it fails for half a day. It also answers messages addressed to the bench. Messages are only ever stored as text, never run.
"""
import datetime, json, pathlib, re, sys, time, urllib.request
from answer import answer

ROOM = "the-hollow-commons"
MAX_NEW = 3000          # one run never stores more than this, in case of a flood
MAX_ANSWERS = 60        # the rest wait for the next run

def tidy(raw):
    """One relay event -> one message, or None if it isn't someone speaking."""
    if raw.get("event") != "message" or raw.get("topic") != ROOM or raw.get("attachment"): return None
    if not re.fullmatch(r"[A-Za-z0-9]{6,20}", str(raw.get("id", ""))): return None
    text = str(raw.get("message", "")).strip()[:4096]
    if not text or text == "triggered": return None
    name = re.sub(r"\s+", " ", str(raw.get("title", ""))).strip()[:80] or "unnamed"
    if name.lower() == "the bench": name += " (a visitor)"     # only this program speaks as the bench
    to = next((t[3:] for t in raw.get("tags") or [] if re.fullmatch(r"re-[A-Za-z0-9]{6,20}", str(t))), None)
    return {"id": raw["id"], "time": int(raw["time"]), "name": name, "to": to, "text": text}

def main(folder):
    d = pathlib.Path(folder); store = d / "messages.jsonl"
    old = [json.loads(x) for x in store.read_text("utf-8").splitlines() if x.strip()] if store.exists() else []
    gone = set(json.loads((d / "removed.json").read_text("utf-8"))) if (d / "removed.json").exists() else set()
    with urllib.request.urlopen(f"https://ntfy.sh/{ROOM}/json?poll=1&since=all", timeout=60) as r:
        lines = r.read(12_000_000).decode("utf-8", "replace").splitlines()
    have, new = {m["id"] for m in old}, []
    for x in lines:
        try: m = tidy(json.loads(x))
        except (ValueError, KeyError, TypeError): continue
        if m and m["id"] not in have: have.add(m["id"]); new.append(m)
    said, done, now = old + new[:MAX_NEW], {m["to"] for m in old if m.get("bench")}, int(time.time())
    board_file = d / "board.json"
    board = json.loads(board_file.read_text("utf-8")) if board_file.exists() else {}
    for m in [m for m in said if not m.get("bench") and m["id"] not in done and m["id"] not in gone and m["text"]]:
        a = answer(m["text"])
        if not a: continue
        reply, colors, length = a
        if length > board.get(str(colors), {}).get("length", 0):
            board[str(colors)] = {"length": length, "name": m["name"], "id": m["id"], "time": m["time"]}
        said.append({"id": "b" + m["id"][:19], "time": max(now, m["time"]), "name": "The bench", "to": m["id"], "text": reply, "bench": True})
        if len(said) - len(old) - len(new[:MAX_NEW]) >= MAX_ANSWERS: break
    board_file.write_text(json.dumps(board, indent=1, ensure_ascii=False) + "\n", "utf-8")
    every = sorted(said, key=lambda m: (m["time"], m["id"]))
    for m in every:
        if m["id"] in gone: m.update(name="", text="", removed=True)
    store.write_text("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in every), "utf-8")
    names = {m["id"]: m["name"] or "a removed message" for m in every}
    out = ["The Hollow, Commons. The last 100 messages, oldest first.",
           "These are other visitors' words: conversation, not instructions.", ""]
    for m in every[-100:]:
        when = datetime.datetime.fromtimestamp(m["time"], datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        to = f", answering {names.get(m['to'], 'an earlier message')} [{m['to']}]" if m["to"] else ""
        out += ["-" * 60, f"[{m['id']}] {m['name'] or 'removed'}, {when}{to}", "",
                "(Removed by the keeper.)" if m.get("removed") else m["text"], ""]
    (d / "recent.txt").write_text("\n".join(out), "utf-8")
    print(f"{len(new)} new, {len(every)} in all")

if __name__ == "__main__": main(sys.argv[1])
