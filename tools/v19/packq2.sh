# packs each movement as soon as its cloth is ready. packq.sh move...
cd $WORK/work; W="$FLEXMIGO"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for m in "$@"; do for i in $(seq 900); do grep -q DONE v19/sim/$m.log 2>/dev/null && break; sleep 3; done
./v19/pack.sh $m; python3 v19/put.py "$W" $m
true; done
