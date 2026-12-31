# every movement, three independent groups at once; $1 = frames
cd $WORK/work; export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
nice -n 10 v/bin/python v16/run.py $1 > v16/log.txt 2>&1; v/bin/python v16/show.py $(ls v16/out | sed 's/.npz//') > v16/cmp.txt
