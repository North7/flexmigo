# helpers for the second pass. source v19/f.sh
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
re(){ for m in "$@"; do cp v19/pre2/$m.* v19/page/; cp v19/pre2/$m.bin v19/mov/$m.bin; python3 -c "
import json;json.dump(json.load(open('v19/pre2/$m.json'))['cloth'],open('v19/mov/$m.cloth.json','w'),separators=(',',':'))"; done; v/bin/python v19/dec.py "$@" >/dev/null; }
hidrun(){ read a N NF lead x <<< "$(grep "^$1 " v19/moves.txt)"; echo "$1 $(v/bin/python v19/hid.py $1 $1 $N $NF 34 12 $lead 2>&1 | grep -E 'now hidden|Error|hidden 0|bare neck' | sed 's/came through the shirt and is never in the open, now hidden/POKE/' | tr '\n' ' ')"; }
hidrun () {
	read a N NF lead x <<< "$(grep "^$1 " v19/moves.txt)"
	echo "$1 $(v/bin/python v19/hid.py $1 $1 $N $NF 34 12 $lead 2>&1 | grep -E 'now hidden|now drawn|Error|hidden 0|bare neck' | sed 's/came through the shirt and is never in the open, now hidden/POKE/;s/seen through a sleeve opening, now drawn/SLEEVE/;s/bare neck, always drawn: were hidden/NECK/' | tr '\n' ' ')"
}
