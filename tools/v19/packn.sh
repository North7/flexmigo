# pack.sh move : v19/sim/<move>.out -> v19/mov/<move>.bin + .cloth.json
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
read m N NF lead x <<< "$(grep "^$1 " v19/moves.txt)"; K=34; Kc=12; case $m in calf) K=20; Kc=10;; lunge) K=40;; bsquat) K=36;; esac
v/bin/python v19/c7n.py $m $m $N $NF $K $Kc $lead > v19/mov/$m.log 2>&1; echo "$m $(grep 'err\|bytes\|Error\|sunk' v19/mov/$m.log | tr '\n' ' ' | cut -c1-420)"
