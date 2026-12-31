# External oblique: the line where its muscle ends and its flat tendon begins was saw-toothed . The muscle/tendon mark is one value per point and had been set in coarse steps.
# The mark is evened out over 1.5 cm and cut again softly, so the line runs as a smooth curve; the colour follows the same line (belly colour and tendon colour each taken from their own neighbourhood).
# python v30/eofix.py <walker>     rewrites body.bin (n byte 4 and c rgb of the external obliques) and walk.json (layer offsets)
import sys,json,re,numpy as np;sys.path[:0]=['v13']
from lib import rd,mo
from scipy.spatial import cKDTree
D=sys.argv[1].rstrip('/');K=json.load(open(D+'/walk.json'));buf=open(D+'/body.bin','rb').read();bl=bytearray();NAMES=[n[0] for n in K['names']];ids=[i for i,n in enumerate(NAMES) if re.search('external oblique',n,re.I)]
def enc(a):
    a=np.ascontiguousarray(a);n=len(a);raw=a.tobytes();st=len(raw)//n;q=bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),n,st));assert np.asarray(mo.decode_vertex_buffer(n,st,q)).tobytes()[:len(raw)]==raw;r=[len(bl),len(q),st];bl.extend(q+b'\0'*(-len(q)%4));return r
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
for L in K['layers']:
    p=rd(buf,L,'p').copy().view('<i2').reshape(-1,4);n=rd(buf,L,'n').copy();c=rd(buf,L,'c').copy()
    for i in ids:
        m=np.where(p[:,3]==i)[0]
        if not len(m):continue
        X=p[m,:3]*1e-4;b=n[m,3]/255.;col=c[m,:3].astype(float);d,j=cKDTree(X).query(X,k=min(160,len(m)));w=np.exp(-.5*(d/.015)**2)
        s=(w*b[j]).sum(1)/w.sum(1);t=sst(.38,.62,s);wb=w*b[j];wt=w*(1-b[j]);cb=np.einsum('vk,vkc->vc',wb,col[j])/np.maximum(wb.sum(1),1e-6)[:,None];ct=np.einsum('vk,vkc->vc',wt,col[j])/np.maximum(wt.sum(1),1e-6)[:,None]
        cb=np.where((wb.sum(1)>1e-3)[:,None],cb,col);ct=np.where((wt.sum(1)>1e-3)[:,None],ct,col)
        # the steps were centimetres long, more than a blur takes out: the line is read off height by height (as an angle round the trunk, 0 = front), smoothed along the height over 6 cm, and the mark is drawn again from that curve
        ang=np.arctan2(np.abs(X[:,0]),X[:,2]+.02);ys=np.arange(X[:,1].min(),X[:,1].max(),.005);ab=np.full(len(ys),np.nan)
        for k,y in enumerate(ys):
            q=(np.abs(X[:,1]-y)<.006)&(s>.3)&(s<.7)
            if q.sum()>=4:ab[k]=np.median(ang[q])
        ok=~np.isnan(ab)
        if ok.sum()<10:print(NAMES[i],'no line found');continue
        yy=ys[ok];aa=ab[ok];sm_=np.array([(np.exp(-.5*((yy-y)/.03)**2)*aa).sum()/np.exp(-.5*((yy-y)/.03)**2).sum() for y in yy]);lim=np.interp(X[:,1],yy,sm_);inr=(X[:,1]>=yy.min())&(X[:,1]<=yy.max())
        side=np.sign(np.median((ang-lim)[(b>.5)&inr]));t=sst(-.035,.035,side*(ang-lim));near=inr&(np.abs(ang-lim)<.30)&(s>.01)&(s<.99)|(inr&(np.abs(ang-lim)<.06))
        nb=b.copy();nb[near]=t[near];nc=col.copy();nc[near]=(ct*(1-t[:,None])+cb*t[:,None])[near]
        print('%-26s %5d points, %4d along the line redrawn; points that changed side %d'%(NAMES[i],len(m),near.sum(),int(((nb>.5)!=(b>.5)).sum())));n[m,3]=np.round(nb*255).astype('u1');c[m,:3]=np.round(nc).astype('u1')
    for k,v in list(L.items()):
        if k=='n':L[k]=enc(n)
        elif k=='c':L[k]=enc(c)
        elif isinstance(v,list):L[k]=[len(bl)]+v[1:];bl.extend(buf[v[0]:v[0]+v[1]]+b'\0'*(-v[1]%4))
open(D+'/body.bin','wb').write(bl);json.dump(K,open(D+'/walk.json','w'),ensure_ascii=False,separators=(',',':'));print('body.bin',len(buf),len(bl))
