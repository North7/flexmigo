# after rest.sh: the movements that were not simulated again yet, two at a time
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1; mkdir -p v34/qq
while pgrep -f "v34/worker.sh|v34/rest.sh|v34/rawq.sh" >/dev/null; do sleep 10; done
w(){ for m in $(cat v34/queue3.txt); do mkdir v34/qq/$m 2>/dev/null || continue; if [ $m = walk ]; then v/bin/python v19/track.py "$FLEXMIGO/walker" walk > v19/sim/walk.track.log 2>&1; v/bin/python v19/sim.py walk > v19/sim/walk.log 2>&1 && echo "SIMMED walk" || echo "FAIL walk"; else zsh v31/cloth1.sh $m && zsh v31/post.sh $m && echo "OK $m" || echo "FAIL $m"; fi; done; }
w > v34/q3.log 2>&1 & w > v34/q4.log 2>&1 & wait; echo LASTDONE
