cd $WORK/work
while pgrep -f v32/bg_held.sh >/dev/null; do sleep 3; done
printf 'birddog\ndowndog\nbackext\n' | xargs -P 2 -n 1 zsh v31/cloth1.sh > v31/cloth8.log 2>&1
for m in backext downdog crunch bench birddog bridge cgbench dbbench deadbug fly incdb incline skull thrust; do zsh v31/post.sh $m; done > v31/post8.log 2>&1
printf 'backext\ndowndog\ncrunch\nbench\nbirddog\nbridge\ncgbench\ndbbench\ndeadbug\nfly\nincdb\nincline\nskull\nthrust\n' | OMP_NUM_THREADS=1 xargs -P 3 -n 1 v/bin/python v32/root2.py | sort
grep -c taken v31/post8.log
