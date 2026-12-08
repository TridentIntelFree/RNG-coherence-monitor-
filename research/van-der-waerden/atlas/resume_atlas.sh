#!/bin/sh
# Resume after container restart at 01:2x UTC: k=8 stopped after q=94, k=9 after q=130.
cd "$(dirname "$0")"
( python3 atlas.py 8 95 200 60 results ) >> results/streamA.log 2>&1 &
( python3 atlas.py 9 131 200 90 results; python3 atlas.py 10 100 160 90 results ) >> results/streamB.log 2>&1 &
wait
python3 report.py results > results/report.log 2>&1
