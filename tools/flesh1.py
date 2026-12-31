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
    a=(X-c[2])/r[0];b=(Y-c[0])/r[1];d=(Z-c[1])/r[2];k=np.sqrt(a*a+b*b+d*d);g=np.sqrt((a/r[0])**2+(b/r[1])**2+(d/r[2])**2)+1e-6;return k*(k-1)/g
# head: the same plain featureless head the muscle view uses is drawn by the page itself; the skin stops at the neck
head=smin(el((1.627,-.001,0),(.0805,.094,.105)),el((1.571,.047,0),(.056,.077,.060)),.045)
# flesh: a soft layer over the muscles. Smoothing fills the grooves, the offset adds padding where people carry it.
G=nd.gaussian_filter
bump=lambda c,w:np.exp(-((Y-c)/w)**2)
def flesh(p):
    f=F[p]
    if p==0:return G(f,6)-(.0060+.0050*bump(1.02,.09)+.0065*bump(.88,.08))
    if p in(1,2):
        w=sm(.07,.15,Y);k=1-.65*bump(.475,.06);return G(f,1.2)*(1-w)+(G(f,4.5)*k+G(f,2)*(1-k)-(.0040+.0085*sm(.50,.70,Y)+.0035*bump(.33,.10))*np.clip(np.abs(X)/.07,.15,1))*w
    w=sm(.88,.96,Y);k=1-.6*bump(1.12,.05);sh_=sm(1.22,1.30,Y);return G(f,1)*(1-w)+((G(f,4)*(1-sh_)+G(f,9)*sh_)*k+G(f,2)*(1-k)-(.0032+.0045*sm(1.10,1.20,Y)*(1-sm(1.22,1.32,Y))-.0020*sm(1.26,1.34,Y)))*w
with ThreadPoolExecutor(5) as ex:FF=list(ex.map(flesh,range(5)))
print('flesh',round(time.time()-t0,1))
# the neck runs on straight up into the head and ends unseen inside it
nc=-.017+.10*np.clip(Y-1.48,0,.12);na=X/.0555;nb=(Z-nc)/.0585;nr=np.sqrt(na*na+nb*nb);nk=nr*(nr-1)/(np.sqrt((na/.0555)**2+(nb/.0585)**2)+1e-6)
nk=np.maximum(nk,Y-1.592);tn=sm(1.462,1.512,Y);FF[0]=np.minimum(FF[0]*(1-tn)+nk*tn,.05).astype('f4');print('neck outside head above 1.565:',int(((nk<0)&(head>0)&(Y>1.565)).sum()))
A=FF[0]
legs=np.minimum(FF[1],FF[2]);legs=np.where(Y<.79,np.maximum(legs,.0012-np.abs(X)),legs)
A=smin(A,legs,.002+.034*sm(.76,.87,Y))
A=smin(A,np.minimum(FF[3],FF[4]),.002+.075*sm(1.24,1.34,Y))
hand=((Y<.95)&(np.abs(X)>.195))|(Y<.10);B=G(A,2.5);np.copyto(B,A,where=np.broadcast_to(hand,A.shape))
# the legs are parted last, after every smoothing pass, so they can never grow together below the crotch
gap=.0034+.004*sm(.74,.55,Y) if 0 else .0034+.004*(1-sm(.55,.74,Y));B=np.where(Y<.808,np.maximum(B,gap-np.abs(X)),B).astype('f4')
from scipy import ndimage as _n
L_=B[:,int((.50+.02)/h):int((.80+.02)/h)]<0;lb,k_=_n.label(L_);side=[set(np.unique(lb[:180]))-{0},set(np.unique(lb[181:]))-{0}];print('legs joined below crotch:',bool(side[0]&side[1]))
np.save('v8/part.npy',np.argmin(F,0).astype('u1'));np.save('v8/phi.npy',B);np.save('v8/phi_ao.npy',np.minimum(B,np.minimum(head,.05)).astype('f4'))
print('done',round(time.time()-t0,1))
