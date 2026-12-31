import numpy as np,sys;import zlib,struct
sys.path.insert(0,'v11');from kp import posed
q=np.load('v11/body.npz');V,J,W,F=q['V'],q['J'].astype(int),q['W'],q['F'];mv=sys.argv[1];fr=[int(x) for x in sys.argv[2].split(',')];T=np.load('v11/sim/%s_cloth.npz'%mv)['T'];n=30591
m=np.memmap('v11/sim/%s.out'%mv,'<f4','r');Z=m[:len(m)//(3*n)*3*n].reshape(-1,n,3);M=np.load('v11/sim/track_%s.npz'%mv)['M'];print(mv,len(Z),'of',len(M));S=420;im=np.zeros((S*2,S*len(fr),3),'u1')
w=[(i/6,j/6) for i in range(7) for j in range(7-i)];w=np.array([(a,b,1-a-b) for a,b in w])
for k,f in enumerate(fr):
    f=min(f,len(Z)-1);b=posed(M[f],V,J,W);c=np.array(Z[f]);u=np.unique(T);e=np.linalg.norm(c[T[:,0]]-c[T[:,1]],axis=1);print(f,'max edge',e.max().round(3),'range',c[u].min(0).round(2),c[u].max(0).round(2))
    P=np.r_[b,c];tr=np.r_[F,T+len(b)];col=np.r_[np.tile([.72,.5,.4],(len(F),1)),np.tile([.85,.87,.9],(len(T),1))]
    for r,a in enumerate((.6,2.7)):
        R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);p=P@R.T;ce=c[u].mean(0)@R.T;t=p[tr];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;sh=np.clip(.25+.75*np.abs(nn@[.3,.6,.7]),0,1);C=col*sh[:,None]
        s=np.einsum('sk,tkj->tsj',w,t).reshape(-1,3);id_=np.repeat(np.arange(len(tr)),len(w));x=((s[:,0]-ce[0])/1.1*S+S/2).astype(int);y=(S/2-(s[:,1]-ce[1])/1.1*S).astype(int);g=(x>=0)&(x<S)&(y>=0)&(y<S);x,y,d,id_=x[g],y[g],s[g,2],id_[g];o=np.argsort(d);I=np.full((S,S,3),30,'u1');I[y[o],x[o]]=(C[id_[o]]*255).astype('u1');im[r*S:r*S+S,k*S:k*S+S]=I
h,w_=im.shape[:2];raw=b''.join(b'\0'+im[y].tobytes() for y in range(h));ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
open('v11/sim/%s.png'%mv,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w_,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b''))
