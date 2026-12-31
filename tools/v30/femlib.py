# her body as the page builds it: every bone scaled about its joint, plus a shift per point (fem.bin). Here: the scaled part, so the shift can be looked at on its own
import json,numpy as np,meshoptimizer as mo
def load(D):
    K=json.load(open(D+'walk.json'));buf=open(D+'body.bin','rb').read();FJ=json.load(open(D+'fem.json'));FR=np.frombuffer(open(D+'fem.bin','rb').read(),'<i2').reshape(-1,3).copy();fo=np.r_[0,np.cumsum(FJ['n'])]
    def rd(b,L,k):o,l,st=L[k];n=L['count'];return np.frombuffer(np.ascontiguousarray(mo.decode_vertex_buffer(n,st,b[o:o+l])).tobytes(),'u1')[:n*st].reshape(n,st).copy()
    Ls=[]
    for L in K['layers']:
        p=rd(buf,L,'p').view('<i2').reshape(-1,4);Ls.append(dict(P=p[:,:3]*1e-4,ID=p[:,3].astype(int),J=rd(buf,L,'j').astype(int),W=rd(buf,L,'w')/255.))
    sb=open(D+'skin.bin','rb').read();SL={"count":66125,"p":[0,290849,8],"j":[501424,43712,4],"w":[545136,92619,4]};Sk=dict(P=rd(sb,SL,'p').view('<i2').reshape(-1,4)[:,:3]*1e-4,J=rd(sb,SL,'j').astype(int),W=rd(sb,SL,'w')/255.)
    return K,FJ,FR,fo,Ls,Sk
def base(X,FJ,K):   # scaled bones only
    C0=np.array(K['c0']);C1=np.array(FJ['c1']);S=np.array(FJ['s']);w=X['W']/X['W'].sum(1,keepdims=True);return np.einsum('vk,vkc->vc',w,C1[X['J']]+S[X['J']][:,:,None]*(X['P'][:,None,:]-C0[X['J']]))
