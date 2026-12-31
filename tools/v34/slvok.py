# exit 0 if both sleeves stay round the arms in every frame looked at
import sys,subprocess,re
o=subprocess.run(['v/bin/python','v34/slv.py',sys.argv[1]],capture_output=True,text=True).stdout;v=[int(x) for x in re.findall(r'(\d+)/-?[\d.]+',o)]
print(sys.argv[1],'least round the arm',min(v) if v else 'none');sys.exit(0 if v and min(v)>320 else 1)
