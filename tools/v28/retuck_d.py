# writes the depth byte (v28/tuck.npz) into the body: python v28/retuck_d.py <walker>
import sys,json,numpy as np;sys.path[:0]=['v13']
from lib import rd,mo
D=sys.argv[1].rstrip('/');K=json.load(open(D+'/walk.json'));h=np.round(255*np.load('v28/tuck.npz')['h']).astype('u1');buf=open(D+'/body.bin','rb').read();bl=bytearray();o=0;assert len(h)==sum(L['count'] for L in K['layers'])
INNER=[i for i,n in enumerate(K['names']) if __import__('re').search('rectus abdominis|internal oblique|transversus abdominis|quadratus lumborum|multifidus',n[0])];print('kept behind their sheets:',len(INNER),'pieces')
def enc(a):
    a=np.ascontiguousarray(a);n=len(a);raw=a.tobytes();st=len(raw)//n;q=bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),n,st));assert np.asarray(mo.decode_vertex_buffer(n,st,q)).tobytes()[:len(raw)]==raw;r=[len(bl),len(q),st];bl.extend(q+b'\0'*(-len(q)%4));return r
for L in K['layers']:
    c=rd(buf,L,'c').copy();hn=h[o:o+L['count']].copy();o+=L['count']
    # the abdominal wall and the deep back pieces lay wholly behind their covering sheets before the swap and were drawn that way; recomputed, a few per cent of their points came out as uncovered and stood in front of the rest in ragged patches.
    # They keep at least the value swap.py carried over from the piece they replace. The latissimus, the one outer sheet among the new pieces, takes the recomputed value alone.
    ids=rd(buf,L,'p').copy().view('<i2').reshape(-1,4)[:,3];inner=np.isin(ids,INNER);hn[inner]=np.maximum(hn[inner],c[inner,3]);c[:,3]=hn
    for k,v in list(L.items()):
        if k=='c':L[k]=enc(c)
        elif isinstance(v,list):L[k]=[len(bl)]+v[1:];bl.extend(buf[v[0]:v[0]+v[1]]+b'\0'*(-v[1]%4))
open(D+'/body.bin','wb').write(bl);json.dump(K,open(D+'/walk.json','w'),ensure_ascii=False,separators=(',',':'));print('body.bin',len(buf),len(bl))
