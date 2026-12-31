. $WORK/ppf/t/env.sh; cd $WORK/ppf/t
while pgrep -f "run2.py ohp D" >/dev/null; do sleep 2; done
$PY take.py D > take_D.log 2>&1
for m in bsquat situp; do $PY run2.py $m $m > $m.log 2>&1; $PY take.py $m > take_$m.log 2>&1; grep -E "sim s|Error|intersection detected" $m.log | cut -c1-160 | tail -3; done
