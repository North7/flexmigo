# meas.sh <tag> <seconds> <drive> args.. : how much movement is done in so many seconds
P=$WORK/ppf; . $P/t/env.sh; cd $P/t; t=$1; s=$2; d=$3; shift 3
perl -e 'alarm shift; exec @ARGV' $s $PY run2.py $d $t "$@" > $t.log 2>&1; pkill -f "fm_$t/session"; sleep 1; L=$P/dl/root/local/share/ppf-cts/git-main/fm_$t/session/stdout.log
awk -v t="$t $*" '/final_dt/{a+=$3;n++} /linsolve/{k++} END{printf "%s: moved %.3f s of movement in %d steps, %d solves\n",t,a,n,k}' $L
