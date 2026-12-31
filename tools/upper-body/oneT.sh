# move N lead back/ride args...
cd $WORK/work; m=$1; N=$2; lead=$3; shift 3
export OMP_NUM_THREADS=2
{ v/bin/python v11/c5u.py $m $m Bt=5e-6 Bs=1.6e-5 hemB=4 "$@" && ./v11/clothsim v11/sim/$m.in v11/sim/$m.out bdamp=.05 self=.006 mu=.3 tether=.07 && rm v11/sim/$m.in && v/bin/python v11/c7u.py $m $m $N 42 34 12 $lead && echo ALLDONE; } > v11/sim/$m.log 2>&1
