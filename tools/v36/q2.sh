. $WORK/ppf/t/env.sh; cd $WORK/ppf/t
for m in ohp bsquat frontsquat; do $PY run2.py $m N_$m gap=.0022 still=0 skin=300 every=3 tt=.8 > N_$m.log 2>&1; $PY take.py N_$m > take_N_$m.log 2>&1; grep -E "sim s|Error|intersection detected" N_$m.log | cut -c1-160 | tail -3; done
