# after a movement's cloth is packed: collar tidied when the arms go overhead, skin that shows through hidden, bare skin drawn, then into the page.  zsh v31/post.sh <move>
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1; m=$1; W1="$FLEXMIGO/walker"
v/bin/python v19/dec.py $m >/dev/null || exit 1
case $m in chair|warrior1|downdog|ohp|dbpress|chinup|ohext|pullup|legraise|pulldown|sapulldown|frontsquat) o=collar; [ $m = frontsquat ] && o="collar wide"; v/bin/python v19/tidy.py $m ${=o} >/dev/null && zsh v19/hid.sh $m >/dev/null && python3 v19/put.py "$W1" $m >/dev/null;; esac
v/bin/python v31/seen.py $m apply && zsh v31/take.sh $m
