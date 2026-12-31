# waits for the queue, then the leftovers, then measures everything. No looking in between.
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
while pgrep -f "v34/worker.sh|v34/redo.sh" >/dev/null; do sleep 10; done
ok=0
for v in "170 small=9+10+11/18+19+20" "230 small=9+10+11/18+19+20" "230 small=9+10+11/18+19+20 sim:mu=.3"; do
  l=${v%% *}; r=${v#* }
  sed -i '' "s|^frontsquat .*|frontsquat 264 48 $l 0 sim:skin=.003 sim:rod=v19/sim/frontsquat.rod sim:rodr=.0178 sim:rodx=.6 ride=1 $r|" v19/moves.txt
  echo "try frontsquat $v"; zsh v31/cloth1.sh frontsquat && v/bin/python v34/slvok.py frontsquat && { ok=1; break; }
done
[ $ok = 1 ] && zsh v31/post.sh frontsquat || echo "PROBLEM frontsquat sleeve"
zsh v31/cloth1.sh tree && zsh v31/post.sh tree || echo "PROBLEM tree"
echo "== measured"
for m in $(cat v34/queue.txt) ohext goodmorning warrior2 tree frontsquat; do
  if [ ! -f v19/sim/$m.out ] || [ v19/sim/$m.raw -nt v19/sim/$m.out ]; then echo "again $m"; zsh v34/redo.sh $m; fi
  grep -q Error v19/mov/$m.log && echo "PROBLEM $m pack"
  v/bin/python v34/slvok.py $m || echo "PROBLEM $m sleeve"
done
echo ALLDONE
