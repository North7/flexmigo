# soft tissue. The posed skin (bones only) runs into itself by 2-4 cm in a deep hip, behind a bent knee, in a folded armpit. Here every node of the skin is held to its place on the bones by a spring as soft as
# the flesh there is thick, nodes of two parts of the body may not pass each other (with room for the clothes between them), and what is pressed in comes out round about.
# solve(Ms) -> u[frame, node, 3] in the rest frame of the skin; full(u) -> on all skin points.   python v35/flesh.py <move>...  -> v35/fl/<move>.npz
import sys;sys.path[:0]=['v11'];import numpy as np;from kp import posed,C;from scipy.spatial import cKDTree;from scipy.sparse import coo_matrix,diags
z=np.load('v11/body.npz');V,J,W,F=z['V'].astype(float),z['J'].astype(int),z['W'].astype(float),z['F'];N=len(V)
H=.008;_,I=np.unique(np.floor(V/H).astype(int)@np.array([1,4096,4096**2]),return_index=True);I=np.sort(I);n=len(I);R=V[I]
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);RN=np.zeros_like(V);[np.add.at(RN,F[:,k],fn) for k in range(3)];RN/=np.linalg.norm(RN,axis=1,keepdims=True)+1e-12
hand=(W*np.isin(J,[11,20])).sum(1);head=V[:,1]>1.42;foot=V[:,1]<.09
# how thick is the flesh: from the line between the joints, less what the bone and the tendons take
SEG=[(3,4),(4,5),(12,13),(13,14),(8,9),(9,11),(17,18),(18,20)]
def seg(p,a,b):
    t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-a-t[:,None]*(b-a),axis=1),t
th=np.full(N,.045)
own=J[np.arange(N),W.argmax(1)]
for a,b in SEG:
    m=(own==a)|((own==10)&(a==9))|((own==19)&(a==18));d,t=seg(V[m],C[a],C[b]);end=np.minimum(t,1-t);th[m]=np.clip(d-.016-.020*np.exp(-(end/.09)**2),.004,.06)
th[(own==4)|(own==13)]*=np.where(RN[(own==4)|(own==13)][:,2]>.3,.35,1.);th[foot]=.004;th[hand>.3]=.006;soft=th/.05   # shin: skin on bone
# graph of the nodes, close on the skin and not across a gap
d_,j_=cKDTree(R).query(R,k=13);ok=(d_<.020)&((RN[I][j_]*RN[I][:,None]).sum(2)>.2);ok[:,0]=0;rr=np.repeat(np.arange(n),13)[ok.ravel()];cc=j_.ravel()[ok.ravel()]
A=coo_matrix((np.ones(len(rr)),(rr,cc)),(n,n)).tocsr();A=((A+A.T)>0).astype(float);L=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
d_,j_=cKDTree(R).query(V,k=5);w_=np.exp(-(d_/.006)**2)*((RN[I][j_]*RN[:,None]).sum(2)>0);w_=w_+1e-9*(np.arange(5)==0);UP=coo_matrix(((w_/w_.sum(1,keepdims=True)).ravel(),(np.repeat(np.arange(N),5),j_.ravel())),(N,n)).tocsr()
full=lambda u:UP@u
wear=((R[:,1]>.50)&(R[:,1]<1.02)&(hand[I]<.05)).astype(float)*.003+((R[:,1]>.92)&(R[:,1]<1.42)&(hand[I]<.05)&((W[I]*np.isin(J[I],[9,10,18,19])).sum(1)<.3)).astype(float)*.003   # each layer of cloth takes 3 mm
free=(hand[I]>.3)|head[I]|foot[I];sf=soft[I]
VI,JI,WI,NI=V[I],J[I],W[I],RN[I]
part=np.linalg.norm
# skin is an elastic sheet: carried by the bones alone it is wrung into spikes in front of a raised shoulder. It is evened out over 4-5 cm and its own relief at rest is laid back on (Mancewicz et al. 2014, "delta mush"), round the shoulder only
SM=.35*diags(np.ones(n))+.65*L;KS=34
def even(x,k=KS):
    for _ in range(k):x=SM@x
    return x
_dj=np.minimum(np.linalg.norm(R-(C[8]+[-.012,-.03,0]),axis=1),np.linalg.norm(R-(C[17]+[.012,-.03,0]),axis=1));_t=np.clip((.165-_dj)/(.165-.085),0,1);SHO=_t*_t*(3-2*_t)*(~head[I])
RS=even(R);_k=np.where(_dj<.24)[0];_kd,_kj=cKDTree(R).query(R[_k],k=14);_kw=np.exp(-(_kd/.018)**2)*((NI[_kj]*NI[_k][:,None]).sum(2)>-.2);_q0=RS[_kj]-RS[_k][:,None];_dl=R[_k]-RS[_k]
def elastic(y,s,B):
    ys=even(y);q=ys[_kj]-ys[_k][:,None];G=np.einsum('vk,vki,vkj->vij',_kw,q,_q0)+1e-7*B[_k];a,_,b=np.linalg.svd(G);d=np.linalg.det(a@b);a[:,:,2]*=np.sign(d)[:,None];Q=a@b;m=SHO[_k][:,None]
    y=y.copy();s=s.copy();y[_k]=y[_k]*(1-m)+(ys[_k]+np.einsum('vij,vj->vi',Q,_dl))*m;t=np.einsum('vij,vj->vi',Q,NI[_k])*m+s[_k]*(1-m);s[_k]=t/(np.linalg.norm(t,axis=1,keepdims=True)+1e-9);return y,s
def nodes(M):
    B=np.einsum('vk,vkij->vij',WI,M[JI])[:,:,:3];s=np.einsum('vij,vj->vi',B,NI);s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-12;y0=posed(M,VI,JI,WI);return y0,s,B,y0
dot=lambda a,b:(a*b).sum(-1)
def bulge(u,s):   # flesh does not vanish: what went in comes up in the free skin around
    inn=np.maximum(-dot(u,s),0);b=inn.copy()
    for _ in range(14):b=L@b
    b=np.minimum(b*(1-np.clip(inn/.003,0,1))*.55*np.clip(sf*1.3,0,1),.007)
    for _ in range(3):b=.5*b+.5*(L@b)
    return b
CAP=(.8*th[I]+.004)
def solve(Ms,keep=None,it=4,G=None):
    """Ms: the whole run from standing, small steps. Skin that meets skin is stopped there. keep: which steps to return"""
    keep=range(len(Ms)) if keep is None else keep;keep=set(keep);U=[];S=[];u=np.zeros((n,3))   # u in the rest frame
    for t,M in enumerate(Ms):
        y,s,B,y0=nodes(M);v=np.einsum('vij,vj->vi',B,u);p=y+v
        d,j=cKDTree(p).query(p,k=26,distance_upper_bound=.019);ok=np.isfinite(d);j=np.where(ok,j,0);ok&=(np.linalg.norm(R[j]-R[:,None],axis=2)>.055)&(dot(s[j],s[:,None])<.1)&~free[j]&~free[:,None]
        a=np.where(ok.any(1))[0];pm=np.zeros(1);con=np.zeros(n)
        if len(a):
            jj,oo=j[a],ok[a];nn=s[jj]-s[a][:,None];nn/=np.linalg.norm(nn,axis=2,keepdims=True)+1e-9;g=wear[a][:,None]+wear[jj]+.001;sh=(sf[a][:,None]/(sf[a][:,None]+sf[jj]))
        for k in range(it):
            if len(a):
                q=p[a][:,None]-p[jj];h=dot(q,nn);lat=np.linalg.norm(q-h[...,None]*nn,axis=2);w=oo*np.clip(1-lat/.012,0,1);pen=np.clip(g-h,0,.012)*(w>0);c=(w*(pen>0)).sum(1)+1e-9
                P=((w*pen*sh)[...,None]*nn).sum(1)/c[:,None];pm=(w*pen).max(1);p[a]+=P;con[a]=np.maximum(con[a],np.clip(pen.max(1)/.002,0,1))
            v=p-y;f=np.where(con>.1,.15,.45)[:,None];v=v*(1-f)+f*(L@v);v*=np.where(con>.1,.995,.955)[:,None]   # one skin; back to the bones where nothing presses
            m=np.linalg.norm(v,axis=1);v*=np.minimum(1,CAP/np.maximum(m,1e-9))[:,None];p=y+v
        u=np.einsum('vij,vj->vi',np.linalg.inv(B),v)
        if t in keep:U.append(np.einsum('vij,vj->vi',np.linalg.inv(B),y+v+s*bulge(v,s)[:,None]-y0));S.append(left(p,s))
    return np.array(U),np.array(S)
def left(p,s):   # how deep the parts still stand in each other
    d,j=cKDTree(p).query(p,k=30,distance_upper_bound=.045);ok=np.isfinite(d);j=np.where(ok,j,0);ok&=(np.linalg.norm(R[j]-R[:,None],axis=2)>.09)&(dot(s[j],s[:,None])<-.2)&~free[j]&~free[:,None]
    h=dot(p[:,None]-p[j],s[j]);D=np.where(ok,d,9);i=D.argmin(1);r=np.arange(n);h=np.where(D[r,i]<9,-h[r,i],-1);return (h>.002).sum(),max(h.max(),0)
if __name__=='__main__':
    import os,time;os.makedirs('v35/fl',exist_ok=True)
    for mv in sys.argv[1:]:
        t=time.time();row=[l.split() for l in open('v19/moves.txt') if l.split()[:1]==[mv]][0];N_,NF,lead=map(int,row[1:4]);Mt=np.load('v19/sim/track_%s.npz'%mv)['M'];kp_=list(range(lead,min(lead+N_,len(Mt)),max(N_//40,1)))
        b=np.array([left(*nodes(Mt[k])[:2]) for k in kp_[::4]]);U,S=solve(Mt[:kp_[-1]+1],kp_);np.savez_compressed('v35/fl/%s.npz'%mv,U=U.astype('f4'),k=kp_,M=Mt[kp_]);D=np.linalg.norm(U,axis=2);dt=np.linalg.norm(np.diff(U,axis=0),axis=2)
        print(mv,'steps',kp_[-1]+1,'| overlapping nodes %d deepest %.0f mm -> %d, %.0f mm'%(b[:,0].max(),b[:,1].max()*1e3,S[:,0].max(),S[:,1].max()*1e3),'| pressed deepest %.0f mm, nodes moved >2 mm: %d'%(D.max()*1e3,(D.max(0)>.002).sum()),'| largest step between frames %.1f mm'%(dt.max()*1e3),'%.0f s'%(time.time()-t),flush=True)
