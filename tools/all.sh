cd $WORK/work
S="$1"
v/bin/python mh2.py "$S" && v/bin/python mh3.py && v/bin/python cloth3.py "$S" skin > v8/skin.meta && v/bin/python - "$S" <<'P'
import json,sys
m=json.loads(open('v8/skin.meta').read().rsplit(' ',1)[0]);open(sys.argv[1]+'/skin.bin','wb').write(open('v8/skin.bin','rb').read());json.dump({'skin':m},open('v8/meta.json','w'))
P
python3 edit9.py "$S"; ls -la "$S"; cp *.py *.sh "$S/../research/build-scripts/"; echo OK
