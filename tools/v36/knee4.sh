P=$WORK/ppf; . $P/t/env.sh; cd $P/t; A="cloth=0 gap=.0015 still=0 skin=300 every=2 tt=.8 model=snhk"
$PY run2.py bsquat K4 ${=A} nu=.45 > K4.log 2>&1; grep -E "sim s|Error" K4.log | cut -c1-200
$PY run2.py bsquat K5 ${=A} nu=.40 > K5.log 2>&1; grep -E "sim s|Error" K5.log | cut -c1-200
