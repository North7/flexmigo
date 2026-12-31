#!/bin/zsh
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
rm -f v19/sim/tree.log; v/bin/python v19/sim.py tree > v19/sim/tree.log 2>&1; NOIRON=1 zsh v19/fin.sh tree; echo TREEDONE
