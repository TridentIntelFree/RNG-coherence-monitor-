#!/bin/sh
# Free-twist search for k=12 (Kim's block: q=1087) and k=11 (same block), odd m only (even m are always UNSAT in tests).
cd "$(dirname "$0")"; mkdir -p results
odd_ms(){ m=$1; while [ $m -le $2 ]; do if [ $((m%2)) -eq 1 ] && [ $((m%3)) -ne 0 ]; then echo $m; fi; m=$((m+1)); done; }
run(){ k=$1; T=$2; shift 2; for m in "$@"; do for s in 1 2; do
  r=$(timeout $T python3 ftsat.py $k $m $s results 2>&1 | tail -n 1); [ -z "$r" ] && r="TIMEOUT k=$k q=$((3*m)) m=$m s=$s ($T s)"
  echo "$(date +%H:%M) $r" >> results/log_k$k.txt; done; done; }
( run 12 600 $(odd_ms 363 430) ) &
( run 12 600 $(odd_ms 431 500); run 11 300 $(odd_ms 363 400) ) &
wait
