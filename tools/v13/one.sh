# move N NF lead rodr rodx extra...
cd $WORK/work; m=$1; N=$2; NF=$3; lead=$4; rr=$5; rx=$6; shift 6
export OMP_NUM_THREADS=2 KEEP=0
{ v/bin/python v11/c5u.py $m $m Bt=5e-6 Bs=1.6e-5 hemB=4 "$@" && ./v13/clothrod v11/sim/$m.in v11/sim/$m.out bdamp=.05 self=.006 mu=.3 rod=v11/sim/$m.rod rodr=$rr rodx=$rx && rm v11/sim/$m.in && v/bin/python v11/c7u.py $m $m $N $NF 34 12 $lead && echo ALLDONE; } > v11/sim/$m.log 2>&1
tail -n 9 v11/sim/$m.log
