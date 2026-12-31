# her solid, drive, bar, clothes for one move. fem_prep.sh <move> <segments> ; run in work/F
T=../../ppf/t; PF=../../ppfF; Y=../v/bin/python; export OMP_NUM_THREADS=2
$Y $T/mat.py $PF | head -1; (HS=.8551 GRIP=1 $Y $T/drive.py $PF $1 $2 | cut -c1-200; $Y $T/bar.py $PF $1 v19/sim/$1.rod .014 ${3:-.27}|head -5) & $Y $T/cloth0.py $PF & wait; $Y $T/untangle.py $PF; $Y $T/cross.py $PF; echo crossed-check done
