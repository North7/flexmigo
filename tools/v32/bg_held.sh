# clothes again for the movements whose shirt is held against the body, now held by the skin; two at a time
cd $WORK/work
printf 'crunch\nbench\nbirddog\nbridge\ncgbench\ndbbench\ndeadbug\nfly\nincdb\nincline\nskull\nthrust\n' | xargs -P 2 -n 1 zsh v31/cloth1.sh > v31/cloth7.log 2>&1; echo held done
