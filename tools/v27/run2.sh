#!/bin/zsh
# Romanian deadlift (arms solved again) and upright row (wider grip): cloth again, after the yoga pair has finished
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
W="$FLEXMIGO"
until grep -q ARMSDONE v26/rearms.log; do sleep 3; done
v/bin/python v19/track.py "$W" rdl uprow | tail -2; v/bin/python v24/rod.py "$W" rdl
for m in rdl uprow; do rm -f v19/sim/$m.log; (v/bin/python v19/sim.py $m > v19/sim/$m.log 2>&1 &); done
NOIRON=1 zsh v19/fin.sh rdl uprow; echo RUN2DONE
