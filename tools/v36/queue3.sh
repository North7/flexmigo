# both deadlifts, both bodies, after the overhead press (hands are the ones made for the overhead press: same straight grip)
cd $WORK/ppf/t; . ./env.sh
until grep -q total R_ohp_f.log 2>/dev/null; do sleep 3; done; sleep 2
A="gap=.0015 still=0 skin=300 every=1 tt=.8 cy=1000 cs=.6 cb=20 sd=.24 model=snhk nu=.42";F="sb=4 ss=1.2 rs=1"
for m in deadlift sumo; do
 (time $PY run2.py $m R_${m}_m ${=A} sb=40 bar=${m}_bar.npz) > R_${m}_m.log 2>&1; echo $m him $(tail -c 100 R_${m}_m.log)
 (time SUB=F/ $PY run2.py $m R_${m}_f ${=A} ${=F} bar=${m}_bar.npz) > R_${m}_f.log 2>&1; echo $m her $(tail -c 100 R_${m}_f.log)
done
