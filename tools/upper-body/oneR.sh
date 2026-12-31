cd $WORK/work; m=bentrow
{ v/bin/python v11/c5u.py $m $m Bt=5e-6 Bs=1.6e-5 hemB=4 && ./v11/clothrod v11/sim/$m.in v11/sim/$m.out bdamp=.05 self=.006 mu=.3 rod=v11/sim/bentrow.rod && rm v11/sim/$m.in && v/bin/python v11/c7u.py $m $m 216 42 34 12 160 && echo ALLDONE; } > v11/sim/$m.log 2>&1
