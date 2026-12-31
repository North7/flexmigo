# upright row, both bodies, after the sumo deadlift (straight-bar hands HMO/HFO)
cd $WORK/ppf/t; . ./env.sh
until grep -q total R_sumo_f.log 2>/dev/null; do sleep 3; done; sleep 2
A="gap=.0015 still=0 skin=300 every=1 tt=.8 cy=1000 cs=.6 cb=20 sd=.24 model=snhk nu=.42";F="sb=4 ss=1.2 rs=1"
(time $PY run2.py uprow R_uprow_m ${=A} sb=40 bar=uprow_bar.npz) > R_uprow_m.log 2>&1; echo him $(tail -c 100 R_uprow_m.log)
(time SUB=F/ $PY run2.py uprow R_uprow_f ${=A} ${=F} bar=uprow_bar.npz) > R_uprow_f.log 2>&1; echo her $(tail -c 100 R_uprow_f.log)
