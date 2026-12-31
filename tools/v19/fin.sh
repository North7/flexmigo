# iron again (if the raw run is there), pack, put on the test page. fin.sh move...
cd $WORK/work; W="$FLEXMIGO"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for m in "$@"; do until grep -q DONE v19/sim/$m.log 2>/dev/null; do sleep 3; done
[ -f v19/sim/$m.raw ] && [ -z "$NOIRON" ] && v/bin/python v19/iron.py v19/sim/$m.raw v19/sim/$m.out $m > v19/mov/$m.iron.log 2>&1
./v19/packn.sh $m > /dev/null; python3 v19/put.py "$W" $m; echo "$m $(date +%T) $(grep -h 'Error\|caught\|kept hidden\|^bytes' v19/mov/$m.log | tr '\n' ' ' | cut -c1-260)"; done
