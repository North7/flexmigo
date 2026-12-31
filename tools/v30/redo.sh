#!/bin/zsh
# second pass of the yoga poses: cloth again for the four that changed (two sims at a time), collars tidied where the first pass did it
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
WK="$FLEXMIGO"
for m in chair warrior1 warrior2 downdog; do v/bin/python v19/track.py "$WK" $m > v19/sim/$m.track.log 2>&1; echo "track $m $(tail -1 v19/sim/$m.track.log | cut -c1-120)"; done
pair(){ for m in "$@"; do rm -f v19/sim/$m.log; (v/bin/python v19/sim.py $m > v19/sim/$m.log 2>&1 &); done; NOIRON=1 zsh v19/fin.sh "$@"; }
pair chair warrior1; pair warrior2 downdog
for m in chair warrior1; do v/bin/python v19/tidy.py $m collar push | tail -2; zsh v19/hid.sh $m; python3 v19/put.py "$WK" $m; done
echo CLOTHDONE
