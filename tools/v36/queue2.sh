# hands for the straight-bar grip, then the woman's front squat once its bar is set right (QF.ready), then good morning and overhead press, both bodies. one solver at a time
cd $WORK/ppf/t; . ./env.sh
A="gap=.0015 still=0 skin=300 every=1 tt=.8 cy=1000 cs=.6 cb=20 sd=.24 model=snhk nu=.42";F="sb=4 ss=1.2 rs=1"
[ -s ../dl/root/out/HMO/HA_body.npy ] || SUB=HMO/ $PY hand_run.py HA > HMO.log 2>&1
[ -s ../dl/root/out/HFO/HA_body.npy ] || SUB=HFO/ $PY hand_run.py HA > HFO.log 2>&1
echo hands; until [ -e QF.ready ]; do sleep 2; done
(time SUB=F/ $PY run2.py frontsquat QF ${=A} ${=F} bar=frontsquat_bar.npz) > QF.log 2>&1; echo front squat her $(tail -c 100 QF.log)
for m in goodmorning ohp; do
 (time $PY run2.py $m R_${m}_m ${=A} sb=40 bar=${m}_bar.npz) > R_${m}_m.log 2>&1; echo $m him $(tail -c 100 R_${m}_m.log)
 (time SUB=F/ $PY run2.py $m R_${m}_f ${=A} ${=F} bar=${m}_bar.npz) > R_${m}_f.log 2>&1; echo $m her $(tail -c 100 R_${m}_f.log)
done
