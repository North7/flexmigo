import sys,json,os,numpy as np
A_=sys.argv[:];sys.argv=['x'];src=open('v14/c1.py').read().split('SET=dict')[0];exec(src);W_=A_[1]
r2=open('v13/c1r.py').read();i=r2.index('def full25');exec(r2[i:r2.index('for m in sys.argv')])
def folded(e):   # hands end up on the chest: they come down on it from the front, so the shirt stays under them
    Z=at('backext',0.);Q,P=Z[0].copy(),Z[1].copy();r=Q[1]@R.from_rotvec([-np.radians(38),0,0]).as_matrix()@Q[1].T
    for ch in((8,9,10,11),(17,18,19,20)):
        o=P[ch[0]].copy()
        for j in ch:P[j]=o+r@(P[j]-o);Q[j]=r@Q[j]
    sm=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)));V_=(Q,P)
    return mix(A0,V_,sm(e/.62)) if e<=.62 else mix(V_,Z,sm((e-.62)/.38))
for l in open('v19/moves.txt'):
    m,N,_,lead,*_r=l.split();N,lead=int(N),int(lead)
    if len(A_)>2 and m not in A_[2:]:continue
    MO[m]=full25(json.load(open(W_+'/%s.json'%m))['frames']);s0=.25 if m=='walk' else 0.;t=[]
    e0=20 if m in('walk','squat') else 25
    if m=='skull':   # lying down with the arms up: go by the dumbbell press first, or the sleeves turn inside out on the way
        MO['dbbench']=full25(json.load(open('v19/page/dbbench.json'))['frames']);V_=at('dbbench',0.);Z_=at(m,0.);sm_=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
        for k in range(lead):e=min(1,k/(lead-e0));t.append(mix(A0,V_,sm_(e/.7)) if e<=.7 else mix(V_,Z_,sm_((e-.7)/.3)))
    elif m=='frontsquat':   # into the rack by way of straight arms out in front: first the arms come up, then only the elbows fold. Going straight there drags the hands through the chest and knots the shirt
        Z_=at(m,0.);Q_,P_=Z_[0].copy(),Z_[1].copy()
        for ch in((8,9,10,11),(17,18,19,20)):
            d_=P_[ch[1]]-P_[ch[0]];f_=P_[ch[3]]-P_[ch[1]];ax=np.cross(f_,d_);an=np.arctan2(np.linalg.norm(ax),f_@d_);r_=R.from_rotvec(ax/np.linalg.norm(ax)*an).as_matrix();o=P_[ch[1]].copy()
            for j in ch[1:]:P_[j]=o+r_@(P_[j]-o);Q_[j]=r_@Q_[j]
        V_=(Q_,P_);sm_=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
        for k in range(lead):e=min(1,k/(lead-e0));t.append(mix(A0,V_,sm_(e/.55)) if e<=.55 else mix(V_,Z_,sm_((e-.55)/.45)))
    elif m=='kbswing':   # reach the top of the swing first (arms out in front), then swing down: the arms arrive between the legs in front of the shirt, not through it
        pre=N//2
        for k in range(lead-pre):e=min(1,k/(lead-pre-e0));e=e*e*(3-2*e);t.append(mix(A0,at(m,.5),e))
        for k in range(pre):t.append(at(m,.5+k/N))
    else:
        for k in range(lead):e=min(1,k/(lead-e0));e=e*e*(3-2*e);t.append(mix(A0,at(m,s0),e) if m!='backext' else folded(e))
    cyc=3 if m=='walk' else 2 if m=='squat' else 1.3
    for k in range(int(cyc*N)+1):t.append(at(m,s0+k/N))
    M=np.array([mats(*q) for q in t]);p='v11/sim/track_%s.npz'%m;p=p if os.path.exists(p) else 'v9/track_%s.npz'%m;O=np.load(p)['M'] if os.path.exists(p) else M;   # a new movement has no earlier track to compare with
    n=min(len(O),len(M));b=O.shape[1];c=np.array([C[:b]]);d=np.linalg.norm(np.einsum('fbij,bj->fbi',M[:n,:b,:,:3]-O[:n,:,:,:3],C[:b])+M[:n,:b,:,3]-O[:n,:,:,3],axis=2)*1000
    np.savez('v19/sim/track_%s.npz'%m,M=M);print(m,len(M),len(O),'differs mm: lead %.1f cycle %.1f'%(d[:lead].max(),d[lead:].max() if n>lead else -1))
