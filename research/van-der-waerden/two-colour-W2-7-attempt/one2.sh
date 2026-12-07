#!/bin/bash
r=$(H=2 timeout $4 python3 -u polysat_h.py $1 $2 100000 $3 2>/dev/null | tail -n1)
echo "${r:-k=$1 q=$2 t=$3: undecided ($4 s)}"
