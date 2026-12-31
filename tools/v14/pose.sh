#!/bin/bash
# all movements, five at a time side by side
cd "$(dirname "$0")/.."; rm -f v14/log_*.txt; export OMP_NUM_THREADS=1
run(){ v/bin/python v14/up14.py "$@" > v14/log_$1.txt 2>&1; }
if [ $# -gt 0 ]; then for m in "$@"; do run $m & done; else
run incline dbbench dip & run chinup dbrow invrow & run frontraise revfly facepull & run ohext hammer crunch & run situp legraise plank & run sideplank twist abwheel & run birddog deadbug backext & run pallof climber & fi; wait
cat v14/log_*.txt | grep -v "^cage\|^rest gap\|^blade\|^palm"
