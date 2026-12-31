#!/bin/bash
export OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2; cd $WORK/work; read m N lead te x <<< "$(grep "^$1 " v14/all.txt)"; v/bin/python v14/c7.py $m $m $N ${NF:-42} 34 12 $lead > v14/pack_$m.txt 2>&1; echo "$m $(grep 'err\|bytes' v14/pack_$m.txt | tr '\n' ' ')"
