# part.sh frames moves... : computed next to measured
cd $WORK/work; export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1;n=$1;shift
nice -n 10 v/bin/python v16/run.py $n $@ 2>&1 | sed 's/ | {.*//' | cut -c1-200; v/bin/python v16/show.py $@
