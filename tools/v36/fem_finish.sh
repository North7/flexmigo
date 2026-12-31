# her skin on the solved surface, clothes lifted the same, packed for the page. fem_finish.sh <move> <tag> <loop start> <loop length> ; run in work/F
T=../../ppf/t; PF=../../ppfF; Y=../v/bin/python; export OMP_NUM_THREADS=4
HP=../../ppfH $Y $T/skin4.py $PF $1 $2_body.npy $2_skin.npy 1 HA && $Y $T/lift.py $PF $1 $2 $2_skin.npy && FEM=1 $Y $T/webpack.py $PF $1 $2 $3 $4 24 24 14000 ../../web/FEM/new
