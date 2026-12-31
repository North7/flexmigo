# offline picture of cloth (grey) and skin (orange) as the data has them, seen from the chest's az/el. python v34/rast.py move t az el out.png
import sys,numpy as np,zlib,struct;mv,t,az,el,out=sys.argv[1],*map(float,sys.argv[2:5]),sys.argv[5];cx=[float(v) for v in (sys.argv[6] if len(sys.argv)>6 else '.1,1.45,.03').split(',')];sys.argv=['x'];sys.path[:0]=['v13','v11','v31']
exec(open('v31/seen.py').read().split("if __name__")[0])
a=np.load('v19/sim/%s.xs.npz'%mv);k=int(t*len(a['X']))%len(a['X']);x=a['X'][k].astype(float);M=a['M'][k];y=posed(M,SV,SJ,SW)
S=json.load(open('v19/page/%s.json'%mv))['cloth'];b=open('v19/page/%s.bin'%mv,'rb').read();o,l=S['hid'];hid=np.unpackbits(np.frombuffer(b[o:o+l],'u1'))[:len(SV)].astype(bool)
R=M[1][:,:3];d=R@np.array([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)]);up=R@[0,1,0];u=np.cross(up,d);u/=np.linalg.norm(u);v=np.cross(d,u);to=R@cx+M[1][:,3];N=420;s=N/.42
Z=np.full((N,N),-9.);I=np.zeros((N,N,3),'u1')
def draw(V,F,col):
    DD=float(__import__('os').environ.get('D','.6'));zz=DD-(V-to)@d;ff=N/2/np.tan(np.radians(float(__import__('os').environ.get('FOV','30'))/2))/np.maximum(zz,.02);q=np.stack([(V-to)@u*ff+N/2,N/2-(V-to)@v*ff,1/np.maximum(zz,.02)-1],1);F=F[(zz[F]>.05).all(1)];fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12;sh=fn@d
    for f,g in zip(F,sh):
        p=q[f];x0,y0=np.floor(p[:,:2].min(0)).astype(int);x1,y1=np.ceil(p[:,:2].max(0)).astype(int)
        if x1<0 or y1<0 or x0>=N or y0>=N:continue
        gx,gy=np.meshgrid(np.arange(max(x0,0),min(x1,N-1)+1),np.arange(max(y0,0),min(y1,N-1)+1))
        if not gx.size:continue
        A=np.array([[p[1,0]-p[0,0],p[2,0]-p[0,0]],[p[1,1]-p[0,1],p[2,1]-p[0,1]]]);D=A[0,0]*A[1,1]-A[0,1]*A[1,0]
        if abs(D)<1e-9:continue
        b1=((gx-p[0,0])*A[1,1]-(gy-p[0,1])*A[0,1])/D;b2=((gy-p[0,1])*A[0,0]-(gx-p[0,0])*A[1,0])/D;w=(b1>=-.01)&(b2>=-.01)&(b1+b2<=1.01);z_=p[0,2]*(1-b1-b2)+p[1,2]*b1+p[2,2]*b2;w&=z_>Z[gy,gx]
        Z[gy[w],gx[w]]=z_[w];I[gy[w],gx[w]]=np.array(col if g>0 else [c*.45 for c in col])*(.35+.65*abs(g))
from lib import rd,RD,skinL
import meshoptimizer as mo
b=open(RD+'skin.bin','rb').read();L=skinL();P=rd(b,L,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;J2=rd(b,L,'j').astype(int);W2=rd(b,L,'w')/255.;W2/=W2.sum(1,keepdims=True);o,l,c=L['i'];F2=np.asarray(mo.decode_index_buffer(c,4,b[o:o+l])).astype(np.int64).reshape(-1,3) if 0 else None
from scipy.spatial import cKDTree as K_
src=open('v34/wom.py').read();q_=src[src.index("o,l,k=L['i'];Fc=")+len("o,l,k=L['i'];"):].split(';')[0].split('\n')[0];k=c;exec(q_)
F2=np.asarray(Fc).reshape(-1,3).astype(int);print('faces',F2.shape,'use points up to',F2.max())
Y=posed(M,P,J2,W2);h2=np.zeros(len(P),bool);h2[:len(hid)]=hid
draw(x,TS,[210,210,215]);ok=(np.abs((Y[F2[:,0]]-to)@u)<.3)&(np.abs((Y[F2[:,0]]-to)@v)<.3);draw(Y,F2[ok],[235,130,80])
raw=b''.join(b'\0'+I[r].tobytes() for r in range(N));ch=lambda t,d_:struct.pack('>I',len(d_))+t+d_+struct.pack('>I',zlib.crc32(t+d_));open(out,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',N,N,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
