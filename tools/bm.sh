cd $WORK/work; W="$1"; [ -n "$2" ] && v/bin/python mov.py; python3 multi.py "$W" && python3 glow.py "$W" && python3 - "$W" <<'P'
import json,sys,os,shutil
for m in('lunge','rdl','press','bsquat','thrust','calf','legext','legcurl','hipabd','hipadd'):
    j=json.load(open('mov/%s.json'%m));CL=os.path.exists('mov/%s.cloth.json'%m)
    if CL:j['cloth']=json.load(open('mov/%s.cloth.json'%m))
    if os.path.exists('mov/%s.act.json'%m):j['act']=json.load(open('mov/%s.act.json'%m))
    json.dump(j,open(sys.argv[1]+'/%s.json'%m,'w'),separators=(',',':'),ensure_ascii=False);CL and shutil.copy('mov/%s.bin'%m,sys.argv[1]+'/%s.bin'%m)
P
