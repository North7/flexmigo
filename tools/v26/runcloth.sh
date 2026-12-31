#!/bin/zsh
# cloth for the six yoga poses, two at a time; each sim irons itself, then pack and put on the test page
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
pair(){ for m in "$@"; do rm -f v19/sim/$m.log; (v/bin/python v19/sim.py $m > v19/sim/$m.log 2>&1 &) ; done; NOIRON=1 ./v19/fin.sh "$@"; }
pair chair warrior2; pair tree warrior1; pair downdog cobra; echo ALLDONE
