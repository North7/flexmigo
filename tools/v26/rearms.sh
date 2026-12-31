#!/bin/zsh
# chair and first warrior again after the elbows were turned forward: sim, pack, collar, hidden skin, page copy
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
W="$FLEXMIGO"
for m in chair warrior1; do rm -f v19/sim/$m.log; (v/bin/python v19/sim.py $m > v19/sim/$m.log 2>&1 &); done
NOIRON=1 zsh v19/fin.sh chair warrior1
for m in chair warrior1; do cp v19/page/$m.json v26/cloth0/$m.plain2.json; cp v19/page/$m.bin v26/cloth0/$m.plain2.bin; v/bin/python v19/tidy.py $m collar push | tail -2; zsh v19/hid.sh $m; python3 v19/put.py "$W" $m; done; echo ARMSDONE
