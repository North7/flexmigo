#!/bin/bash
# move N lead tether extra...
export OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2; cd $WORK/work; m=$1; N=$2; lead=$3; te=$4; shift 4; export OMP_NUM_THREADS=2
[ "$te" != 0 ] && T="tether=$te" || T=""
{ date +%T; v/bin/python v14/c1.py $m && v/bin/python v11/c5u.py $m $m Bt=5e-6 Bs=1.6e-5 hemB=4 "$@" && ./v11/clothsim v11/sim/$m.in v11/sim/$m.out bdamp=.05 self=.006 mu=.3 $T; date +%T; rm v11/sim/$m.in; v/bin/python v14/c7.py $m $m $N ${NF:-42} 34 12 $lead && echo ALLDONE; date +%T; } > v11/sim/$m.log 2>&1
