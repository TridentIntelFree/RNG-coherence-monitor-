#!/usr/bin/env python3
"""Check every quotation against its source on Project Gutenberg. Needs the network.

Only these are ignored: line breaks, italics marks, curly versus straight quotes,
and the page, line and footnote numbers printed inside a text.
"""
import json, pathlib, re, sys, time, urllib.request

def plain(t):
    t = re.sub(r"\[\d+\]|\{\d+\}|<<\d+>>|\[Note:[^\]]*\]", "", t).replace("_", "")
    t = re.sub("[\u201c\u201d\"]", "", t.replace("\u2019", "'"))
    return re.sub(r"\s+", " ", t)

data, texts, bad = json.loads((pathlib.Path(__file__).parent / "disputes.json").read_text("utf-8")), {}, 0
for d in data:
    for v in d["views"]:
        n = v["url"].rsplit("/", 1)[1]
        if n not in texts:
            with urllib.request.urlopen(f"https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt", timeout=60) as r:
                texts[n] = plain(r.read().decode("utf-8-sig"))
            time.sleep(1)
        for p in v["passages"]:
            ok = plain(p) in texts[n]; bad += not ok
            print("ok  " if ok else "BAD ", d["id"], v["who"], p[:50])
sys.exit(bool(bad))
