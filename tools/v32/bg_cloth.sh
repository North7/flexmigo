# his clothes for the three folded-arm moves, two at a time
cd $WORK/work; export OMP_NUM_THREADS=1
printf 'crunch\nsitup\nbackext\n' | xargs -P 2 -n 1 zsh v31/cloth1.sh > v31/cloth6.log 2>&1; for m in crunch situp backext; do zsh v31/post.sh $m; done; echo folded posted
