import json,struct,numpy as np,meshoptimizer as mo
b=open('../model/ecorche.meshopt.glb','rb').read()
n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); B=b[20+n+8:]
def acc(i):
    a=g['accessors'][i]; e=g['bufferViews'][a['bufferView']]['extensions']['EXT_meshopt_compression']
    raw=B[e['byteOffset']:e['byteOffset']+e['byteLength']]; c=e['count']; s=e['byteStride']
    if e['mode']=='ATTRIBUTES':
        d=np.asarray(mo.decode_vertex_buffer(c,s,raw)); d=np.frombuffer(d.tobytes(),np.uint8).reshape(c,s)
        k=4 if a['type']=='VEC4' else 3
        dt={5122:'<i2',5120:'i1',5121:'u1'}[a['componentType']]
        return np.frombuffer(d[:,:k*np.dtype(dt).itemsize].tobytes(),dt).reshape(c,k)
    assert e['mode']=='TRIANGLES',e['mode']
    d=np.asarray(mo.decode_index_buffer(c,s,raw)); d=np.frombuffer(d.tobytes()[:c*s],'<u2' if s==2 else '<u4').astype(np.uint32); assert d.max()<65536*8; return d
if any('filter' in v['extensions']['EXT_meshopt_compression'] for v in g['bufferViews']): print('FILTERS!')
V=[];N=[];Col=[];I=[];M=[];o=0
for nd in g['nodes']:
    if 'mesh' not in nd: continue
    p=g['meshes'][nd['mesh']]['primitives'][0]; at=p['attributes']
    v=acc(at['POSITION'])*1e-4; f=acc(p['indices'])
    V.append(v);N.append(acc(at['NORMAL']));Col.append(acc(at['COLOR_0']));I.append(f+o)
    x=dict(nd['extras']); x.update(v0=o,v1=o+len(v),i0=sum(map(len,I[:-1])),i1=sum(map(len,I))); M.append(x); o+=len(v)
np.savez('m.npz',V=np.concatenate(V).astype('f4'),N=np.concatenate(N),C=np.concatenate(Col),I=np.concatenate(I)); json.dump(M,open('m.json','w'))
V=np.concatenate(V)
print(V.shape,V.min(0),V.max(0),max(map(int,np.concatenate(I)[:0]),default=0))
for x in M:
    if any(k==x['name'] for k in ['Left hip bone','Left femur','Left patella','Left tibia','Left fibula','Left talus','Left calcaneus','Left first metatarsal bone','Proximal phalanx of left big toe','Left humerus','Left ulna','Left radius','Left scapula','Left clavicle','Left third metacarpal bone','Left lunate','Sacrum','Fifth lumbar vertebra','First thoracic vertebra','Seventh cervical vertebra','Atlas','Occipital bone','Intervertebral disk of fifth lumbar vertebra','Intervertebral disk of twelfth thoracic vertebra','Intervertebral disk of first thoracic vertebra','Left gluteus maximus','Left calcaneal tendon']):
        v=V[x['v0']:x['v1']]; print(x['name'],v.min(0).round(3),v.max(0).round(3))
