#!/bin/sh
# Two parallel job streams (2 cores). Results append to results/atlas_k*.jsonl; safe to re-run (later lines win).
cd "$(dirname "$0")"
gcc -O2 -o hcheck hcheck.c
mkdir -p results
( python3 atlas.py 7 20 150 60 results; python3 atlas.py 8 8 200 60 results ) > results/streamA.log 2>&1 &
( python3 atlas.py 9 9 200 90 results; python3 atlas.py 10 100 160 90 results ) > results/streamB.log 2>&1 &
wait
python3 report.py results > results/report.log 2>&1
