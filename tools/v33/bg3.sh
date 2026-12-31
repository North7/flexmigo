cd $WORK/work; export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
(zsh v31/cloth1.sh downdog; zsh v31/post.sh downdog) > v33/a.log 2>&1 &
(zsh v31/cloth1.sh backext; zsh v31/post.sh backext; zsh v31/cloth1.sh birddog; zsh v31/post.sh birddog) > v33/b.log 2>&1 &
wait; v/bin/python v32/root2.py downdog backext birddog
