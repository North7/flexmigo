# run.sh motion name B-args... -- solver args
cd $WORK/work; m=$1; o=$2; shift 2; P=(); while [ $# -gt 0 ] && [ "$1" != "--" ]; do P+=("$1"); shift; done; shift
v/bin/python c5.py $m $o "${P[@]}" && ./clothsim v9/$o.in v9/$o.out "$@" && echo DONE
