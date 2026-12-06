#!/bin/bash
# rows: t r p_mouhib
for row in "4 2 13" "4 3 163" "5 2 83" "6 2 503" "4 4 761" "7 2 1361"; do set -- $row
  for m in 2 3 4 5; do
    lo=$(( ($3 + 1) / m + 1 )); [ $lo -lt 7 ] && lo=7
    out=$(timeout 150 ./twhj $1 $2 $m $lo $3 3000 1 | tail -1)
    echo "HJ($1,$2) Mouhib >= $(( $3 + 1 )) | twist m=$m, p in [$lo,$3]: ${out:-timeout (150 s)}"
  done
done
