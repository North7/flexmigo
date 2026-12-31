# front squat, both bodies: hands, then bodies with clothes, one after another (one solver at a time). waits for the back squat to finish and pack
cd $WORK/ppf/t; . ./env.sh
until grep -q total FP.log && grep -qE "movement file|Error" FPpack.log; do sleep 3; done
SUB=HMF/ $PY hand_run.py HA > HMF.log 2>&1; SUB=HFF/ $PY hand_run.py HA > HFF.log 2>&1; echo hands done
C="gap=.0015 still=0 skin=300 every=1 tt=.8 cy=1000 cs=.6 cb=20 sd=.24 model=snhk nu=.42 bar=frontsquat_bar.npz"
(time $PY run2.py frontsquat QM ${=C} sb=40) > QM.log 2>&1; echo him $(tail -c 100 QM.log)
