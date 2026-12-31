# skin surface wrapped around the muscles and bones: per body part, dilate -> fill -> erode, then blend the parts
import json,re,sys,time,numpy as np
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
z=np.load('rig.npz');V=z['V'].astype('f4');I=z['I'].reshape(-1,3);J=z['J'];W=z['W'];M=json.load(open('m.json'))
h=.002;lo=np.array([-.36,-.02,-.20]);dim=np.array([361,900,205])
dom=J[np.arange(len(V)),W.argmax(1)]
part=np.select([dom<3,dom<8,dom<12,dom<17],[0,1,3,2],4)  # torso, legL, armL, legR, armR
bad=np.zeros(len(V),bool)
for m in M:
    v=V[m['v0']:m['v1']]
    if v[:,1].min()>=1.499 or re.search('hair|eyebrow',m['name']):bad[m['v0']:m['v1']]=1
bad|=V[:,1]>1.535
tri=I[~bad[I].any(1)]
rng=np.random.default_rng(1)
def pts(p):
    t=tri[(part[tri]==p).any(1)];a,b,c=V[t[:,0]],V[t[:,1]],V[t[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    n=np.ceil(ar/(h*h*.5)).astype(int)+1;i=np.repeat(np.arange(len(t)),n);r=rng.random((len(i),2));s=np.sqrt(r[:,:1]);
    return a[i]*(1-s)+b[i]*(s*(1-r[:,1:]))+c[i]*(s*r[:,1:])
def close(occ,r,t):
    D=nd.distance_transform_edt(~occ)*h;S=nd.binary_fill_holes(D<r);inn=nd.distance_transform_edt(S)*h;out=nd.distance_transform_edt(~S)*h
    return np.where(S,(r-t)-inn,(r-t)+out).astype('f4')
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def solve(p):
    q=pts(p);g=np.round((q-lo)/h).astype(int);pad=14;a=np.maximum(g.min(0)-pad,0);b=np.minimum(g.max(0)+pad+1,dim)
    occ=np.zeros(b-a,bool);k=g-a;ok=((k>=0)&(k<b-a)).all(1);k=k[ok];occ[k[:,0],k[:,1],k[:,2]]=1
    y=(np.arange(a[1],b[1])*h+lo[1])[None,:,None]
    if p==0:f=close(occ,.022,.0045)
    elif p in(1,2):w=sm(.09,.16,y);f=close(occ,.013,.0035)*w+close(occ,.007,.002)*(1-w)
    else:w=sm(.86,.93,y);f=close(occ,.011,.003)*w+close(occ,.0045,.0016)*(1-w)
    return p,a,b,nd.gaussian_filter(f,1.2)
t0=time.time()
F=np.full((5,)+tuple(dim),.05,'f4')
with ThreadPoolExecutor(5) as ex:
    for p,a,b,f in ex.map(solve,range(5)):F[p][tuple(slice(i,j) for i,j in zip(a,b))]=np.minimum(f,.05);print(p,a,b,round(time.time()-t0,1),flush=True)
X,Y,Z=[(np.arange(n)*h+o).astype('f4') for n,o in zip(dim,lo)];X=X[:,None,None];Y=Y[None,:,None];Z=Z[None,None,:]
def smin(a,b,k):t=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*t-k*t*(1-t)
def el(c,r):
    a=X/r[0];b=(Y-c[0])/r[1];d=(Z-c[1])/r[2];k=np.sqrt(a*a+b*b+d*d);g=np.sqrt((a/r[0])**2+(b/r[1])**2+(d/r[2])**2)+1e-6;return k*(k-1)/g
head=smin(el((1.627,-.001),(.0805,.094,.105)),el((1.571,.047),(.056,.077,.060)),.045)-.0015
A=smin(F[0],np.minimum(head,.05),.03)
# loose tee and shorts: parts smoothed like cloth, pushed outwards, wider towards the hems
G=lambda f,s:nd.gaussian_filter(f,s)
with ThreadPoolExecutor(5) as ex:g0,g1,g2,g3,g4=ex.map(lambda f:G(f,3.5),F)
leg=np.maximum(np.minimum(g1,g2),.0025-np.abs(X));body=smin(g0,leg,.004+.04*sm(.80,.90,Y))
tee=body-(.007+.009*sm(1.25,.95,Y))if 0 else body-(.007+.010*(1-sm(.95,1.22,Y)))
sl=np.minimum(g3,g4)-(.008+.007*(1-sm(1.22,1.36,Y)));tee=smin(tee,sl,.002+.035*sm(1.25,1.34,Y))
sho=body-(.006+.012*(1-sm(.62,.90,Y)));sho=np.where(Y<.80,np.maximum(sho,.0015-np.abs(X)),sho)
def save(n,f,a,b):
    a,b=[int(round((q-lo[1])/h)) for q in(a,b)];f=f[:,a:b].copy();f[:,0]=f[:,-1]=.01;np.savez('v8/'+n+'.npz',P=f.astype('f4'),y0=a);print(n,f.shape)
save('tee',tee,.925,1.50);save('shorts',sho,.60,1.00);print('done',round(time.time()-t0,1))
