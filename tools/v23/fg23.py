# the finger angles of the moves that have them, written into the page: python v23/fg23.py <walker>
import sys,json
RD=sys.argv[1]+'/';s=open(RD+'app.js').read()
FG={'curl':json.load(open('v23/grip_dumbbell.json'))['v1'],'pushup':json.load(open('v23/flat_floor.json'))['p1']}
i=s.index("const FG=");j=s.index(";\n",i);s=s[:i]+"const FG="+json.dumps(FG,separators=(',',':'))+s[j:];open(RD+'app.js','w').write(s);print({k:list(v) for k,v in FG.items()})
