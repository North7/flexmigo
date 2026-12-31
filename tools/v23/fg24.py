# every move's finger angles into the page: python v23/fg24.py <walker>
import sys,json;sys.path.insert(0,'v23');import specs
RD=sys.argv[1]+'/';s=open(RD+'app.js').read();SK=json.load(open('v23/sol_skin.json'));AN=json.load(open('v23/sol_anat.json'))
tup=lambda x:tuple(tup(y) for y in x) if isinstance(x,list) else x
SK={tup(json.loads(k)):v for k,v in SK.items()};AN={tup(json.loads(k)):v for k,v in AN.items()}
C=[];ix={};M={}
for m in specs.SV:
    pair=[]
    for i in(0,1):
        k=(i,specs.spec(m,i))
        if k not in ix:
            e=dict(a=SK[k]['a'],b=AN[k]['a'])
            if 's' in SK[k]:e['s']=SK[k]['s']
            ix[k]=len(C);C.append(e)
        pair.append(ix[k])
    M[m]=pair
END="FG[k]={a:[l.a,r.a],b:[l.b,r.b],s:[l.s,r.s]}}"
if "const FGC=" in s:i=s.index("const FGC=");j=s.index(END,i)+len(END)
else:i=s.index("const FG=");j=s.index(";\n",i)
new="const FGC="+json.dumps(C,separators=(',',':'))+",FGM="+json.dumps(M,separators=(',',':'))+",FG={};for(const k in FGM){const[l,r]=FGM[k].map(i=>FGC[i]);FG[k]={a:[l.a,r.a],b:[l.b,r.b],s:[l.s,r.s]}}"
s=s[:i]+new+s[j:];open(RD+'app.js','w').write(s);print(len(C),'cases',len(M),'moves',len(new),'chars')
