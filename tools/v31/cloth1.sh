#!/bin/zsh
# cloth for one movement from start to page: collider track, bar, simulation, pack
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
WK="$FLEXMIGO/walker"; m=$1; T0=$SECONDS
v/bin/python v19/track.py "$WK" $m > v19/sim/$m.track.log 2>&1
grep -q "^$m .*rod=" v19/moves.txt && v/bin/python v24/rod.py "$WK" $m >> v19/sim/$m.track.log 2>&1
rm -f v19/sim/$m.log; v/bin/python v19/sim.py $m > v19/sim/$m.log 2>&1 || { echo "DONE failed" >> v19/sim/$m.log; echo "$m SIM FAILED"; exit 1; }
[ "$m" = squat ] || NOIRON=1 zsh v19/fin.sh $m
echo "$m done in $((SECONDS-T0)) s: $(tail -1 v19/sim/$m.log | cut -c1-120)"
