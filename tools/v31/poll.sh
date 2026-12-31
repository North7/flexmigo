# waits for the cloth queues and finishes every movement as it comes in (2 at a time); done ones are listed in v31/posted.txt
cd $WORK/work; touch v31/posted.txt
while :; do
 L=(); for f in v31/cloth2.log v31/cloth3.log; do [ -f $f ] && for m in $(grep -o "^[a-z0-9]* done in" $f | cut -d' ' -f1); do grep -qx $m v31/posted.txt || L+=($m); done; done
 if [ ${#L} -gt 0 ]; then echo $L | tr ' ' '\n' | xargs -P 2 -n 1 zsh v31/post.sh; for m in $L; do echo $m >> v31/posted.txt; done
 else [ $(cat v31/cloth2.log v31/cloth3.log 2>/dev/null | grep -c "done in") -ge 34 ] && break; sleep 4; fi
done; echo all posted
