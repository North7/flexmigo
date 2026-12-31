# after everything is simulated: pack again whatever was packed before the body knew about the bent elbow, then measure
cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1; mkdir -p v34/fq; rm -rf v34/fq/*
while pgrep -f "v34/last.sh|v34/worker.sh|v34/rest.sh|v34/rawq.sh" >/dev/null; do sleep 8; done
awk '$1!~/^#/&&NF{print $1}' v19/moves.txt | grep -v "^walk$\|^squat$" > v34/all.txt
w(){ for m in $(cat v34/all.txt); do mkdir v34/fq/$m 2>/dev/null || continue; [ v19/mov/$m.bin -nt v34/kp.stamp ] || zsh v34/raw.sh $m; done; }
w & w & w & wait
echo FINALDONE
