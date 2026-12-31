import json,struct,numpy as np,meshoptimizer as mo,ctypes,sys
b=open(sys.argv[1],'rb').read()
n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); bin=b[20+n+8:]
print(g['extensionsUsed'],g['materials'],{k:len(v) for k,v in g.items() if isinstance(v,list)})
print(json.dumps(g['nodes'][:3])[:600]); print(json.dumps(g['bufferViews'][:3])); print(g['accessors'][:5]); print(g['meshes'][0])
print([x for x in dir(mo) if not x.startswith('_')])
