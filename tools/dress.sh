# move sim N NF K Kc lead : cloth file once its simulation is finished
until grep -q "DONE\|rror" v9/$2.log; do sleep 3; done; grep -q DONE v9/$2.log && OMP_NUM_THREADS=2 v/bin/python c7.py "$@" > v9/c7_$1.log 2>&1; echo "$1 $?"; tail -n5 v9/c7_$1.log
