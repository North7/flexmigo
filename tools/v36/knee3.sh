P=$WORK/ppf; . $P/t/env.sh; cd $P/t; A="cloth=0 gap=.0015 still=0 skin=300 every=2 tt=.8 model=snhk nu=.49"
$PY run2.py bsquat K1 ${=A} > K1.log 2>&1; grep -E "sim s|Error" K1.log | cut -c1-200
$PY run2.py bsquat K2 ${=A} fibr=1 > K2.log 2>&1; grep -E "sim s|Error" K2.log | cut -c1-200
$PY run2.py bsquat K3 ${=A} fibr=1 skin=1200 > K3.log 2>&1; grep -E "sim s|Error" K3.log | cut -c1-200
