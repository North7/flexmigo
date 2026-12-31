cd $WORK/work; read a N NF lead x <<< "$(grep "^$1 " v19/moves.txt)"; v/bin/python v19/hid.py $1 $1 $N $NF 34 12 $lead 2>&1 | tail -2
