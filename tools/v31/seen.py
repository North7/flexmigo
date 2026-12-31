# which skin really shows: rays from every skin point under the shirt, out and in, against the cloth of the shipped frames.
# skin with cloth just behind it and none in front has come through -> hidden. hidden skin with no cloth in front, that is looked at through an opening -> drawn again.
# python v31/seen.py <move>... [apply]   (xs.npz from dec.py must be current; writes v19/mov/<move>.bin)
import sys,json,numpy as np;sys.path.insert(0,'v11');from kp import posed;from scipy.spatial import cKDTree
q=np.load('v19/hang.npz');T=q['T'];nA=len(q['X']);US=np.unique(T);mp=-np.ones(nA,int);mp[US]=np.arange(len(US));T=mp[T];n=len(US);n0=int((US<int(q['n0'])).sum());nt0=int(q['nt0']);rim=q['rim'][US];GRc=q['GR'][US]
z=np.load('v11/body.npz');SV,SJ,SW,SF=z['V'],z['J'].astype(int),z['W'],z['F'];saw=(SW*np.isin(SJ,[8,9,10,11,17,18,19,20])).sum(1);TS=T[nt0:]
_d,_i=cKDTree(GRc[n0:]).query(SV);RR=rim[n0:][_i];cand=np.where((_d<.06)&(SV[:,1]>1.0))[0]
G0=np.arange(3);BC=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3,1/3,1/3]])
def nrm(s):
    c=np.cross(s[SF[:,1]]-s[SF[:,0]],s[SF[:,2]]-s[SF[:,0]]);v=np.zeros_like(s);[np.add.at(v,SF[:,k],c) for k in range(3)];return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-12)
import os
HEM=float(os.environ.get('HEM','.03'));ARM=float(os.environ.get('ARM','.6'))
_e=np.sort(np.r_[TS[:,:2],TS[:,1:],TS[:,[0,2]]],1);_u,_c=np.unique(_e,axis=0,return_counts=True);_b=np.unique(_u[_c==1]);SLH=_b[(np.abs(GRc[_b,0])>.17)&(GRc[_b,1]>1.05)]
def HEMD(X,Ms):
    m=np.full(len(SV),9.);c=np.where(saw>.2)[0]
    for k in range(0,len(X),2):m[c]=np.minimum(m[c],cKDTree(X[k][SLH]).query(posed(Ms[k],SV,SJ,SW)[c])[0])
    return m
def run(mv,ap):
    a=np.load('v19/sim/%s.xs.npz'%mv);X,Ms=a['X'],a['M'];S=json.load(open('v19/page/%s.json'%mv))['cloth'];b=bytearray(open('v19/page/%s.bin'%mv,'rb').read());o,l=S['hid'];hid=np.unpackbits(np.frombuffer(bytes(b[o:o+l]),'u1'))[:len(SV)].astype(bool)
    out=np.zeros(len(SV),int);opn=np.zeros(len(SV),int);cov=np.zeros(len(SV),int);fr=range(0,len(X),3)
    for k in fr:
        x=X[k].astype(float);P=np.einsum('bk,tkd->tbd',BC,x[TS]).reshape(-1,3);tr=cKDTree(P);y=posed(Ms[k],SV,SJ,SW);sn=nrm(y);c=cand
        hit=lambda ts:np.min([tr.query(y[c]+sn[c]*t,distance_upper_bound=.03)[0] for t in ts],0)<.0042
        f=hit(np.arange(.001,.045,.004));i=hit(-np.arange(.001,.026,.004))
        fn=np.cross(x[TS[:,1]]-x[TS[:,0]],x[TS[:,2]]-x[TS[:,0]]);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12;fn=np.repeat(fn,len(BC),0)   # cloth sunk deeper than that is still cloth under this skin, if it faces the same way; the far side of a sleeve faces the other way
        o_=np.where(~f&~i)[0];deep=np.zeros(len(o_),bool)
        for t in -np.arange(.026,.071,.004):
            d_,j_=tr.query(y[c][o_]+sn[c][o_]*t,distance_upper_bound=.0042);k_=np.isfinite(d_);deep[k_]|=(fn[j_[k_]]*sn[c][o_[k_]]).sum(1)>.3
        i[o_[deep]]=True;out[c]+=~f&i;opn[c]+=~f&~i;cov[c]+=f
    N=len(list(fr));vis=~hid
    A=vis&(out>=1)&(opn*2<=out)&(RR>.018)                      # comes through and is never simply bare
    B=hid&(opn>=max(2,N*.15))&(out==0)                                 # bare for a good while and yet left out
    print(mv,'through, shown %d (arm %d) -> hidden | bare but left out %d (arm %d) -> drawn | undecided %d'%(A.sum(),(A&(saw>.5)).sum(),B.sum(),(B&(saw>.5)).sum(),(hid&(opn>=2)&(out>0)).sum()))
    # the sleeve is kept outside the upper arm (c7n.py off), so arm skin that comes near its hem at any moment never has to be hidden: hidden, it leaves holes that look like a torn hem. Judged by where the hem is in the movement, not at rest: a raised arm draws the sleeve up
    N_=hid&~A&~B&(out==0)&(saw>ARM)&(HEMD(X,Ms)<HEM);print('   arm beside the hem drawn again',int(N_.sum()))
    # round the shoulder, more than 7 cm of cloth away from every opening and never within 5 cm of the sleeve hem: nothing but a gap in a crease can bare it (arm across the chest), so it is never drawn
    F_=vis&(RR>.07)&(SV[:,1]>1.15)&(np.abs(SV[:,0])>.08)&(opn>0);F_[F_]=(HEMD(X,Ms)[F_]>.05)|(saw[F_]<=.2);print('   deep under the shirt, bare only in a crease',int(F_.sum()));B&=~((RR>.07)&(SV[:,1]>1.15)&(np.abs(SV[:,0])>.08)&((HEMD(X,Ms)>.05)|(saw<=.2)))
    if ap:
        hid=(hid|A|F_)&~B&~N_;b[o:o+l]=np.packbits(hid).tobytes();open('v19/mov/%s.bin'%mv,'wb').write(b);json.dump(S,open('v19/mov/%s.cloth.json'%mv,'w'),separators=(',',':'))
    return hid,A,B,out,opn,cov
if __name__=='__main__':
    ap='apply' in sys.argv
    for m in sys.argv[1:]:
        if m!='apply':run(m,ap)
