# bones of the closing hand and the bar that comes in: -> out/hand.npz
import sys,json;sys.path[:0]=['v23','v11'];import numpy as np,hand3 as H,specs;from scipy.spatial import cKDTree
P,m=sys.argv[1:3];tight=float(sys.argv[3]) if len(sys.argv)>3 else 1.06;g=np.load(P+'/b/hand_geo.npz');t=np.load(P+'/dl/root/out/hand_tet.npz');z=H.V;sol=json.load(open('v23/sol_skin.json'));a=sol[json.dumps([0,specs.spec(m,0)])]['a'];o={}
sm=lambda q:(lambda c:c*c*(3-2*c))(np.clip(q,0,1));K=np.arange(23);close=np.where(K<=8,.65*sm(K/8),np.where(K<=12,.65,.65+(tight-.65)*sm((K-12)/9)));slide=1-sm((K-8)/4);RB=float(sys.argv[4]) if len(sys.argv)>4 else .014;rad=.002+(RB-.002)*sm((K-12)/9)
for s in(0,1):
    sg=1-2*s;hs=H.build(s);X=t['X%d'%s];S=t['S%d'%s];V=g['V%d'%s];own=np.full(len(z),-1);ww=np.zeros((len(z),3))
    for i,d in enumerate(hs):own[d['vi']]=i;ww[d['vi']]=d['w']
    dz,j=cKDTree(z).query(X,k=8);wt=1/(dz+.001)**2;wt/=wt.sum(1,keepdims=True);O=own[j];fi=np.array([np.bincount(o_+1,w_,6).argmax()-1 for o_,w_ in zip(O,wt)]);W=np.zeros((len(X),3))
    for k in range(8):W+=(wt[:,k]*(O[:,k]==fi))[:,None]*ww[j[:,k]]
    W/=np.maximum(np.array([(w_*(o_==f_)).sum() for w_,o_,f_ in zip(wt,O,fi)])[:,None],1e-9);sf=np.zeros(len(X),bool);sf[np.unique(S)]=1;ds=cKDTree(X[sf]).query(X)[0]
    pin=(fi<0)&(ds>.0075)|(X[:,1]>.915)
    for i,d in enumerate(hs):
        k=np.where((fi==i)&~sf)[0];p=np.array(d['p']);b=np.full(len(k),9.)
        for q in range(3):
            e=p[q+1]-p[q];u=np.clip((X[k]-p[q])@e/(e@e),0,.93 if q==2 else 1);b=np.minimum(b,np.linalg.norm(X[k]-p[q]-u[:,None]*e,axis=1))
        pin[k[b<.0033]]=1
        print('hand',s,'finger',d['f'],'bone points',(b<.0033).sum(),'of inner',len(k))
    ip=np.where(pin)[0];Y=[]
    for c in close:
        y=X.copy()
        for i,d in enumerate(hs):
            k=np.where(fi==i)[0];y[k]=H.bend(d,np.array(a[i])*c,X[k],W[k])
        Y.append(y[ip])
    # bar
    ax=g['ax%d'%s]*sg;c0=g['c%d'%s];L=.085;n=28;xs=np.linspace(-L,L,57);u=np.cross(ax,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(ax,u);th=np.arange(n)*2*np.pi/n;ring=np.cos(th)[:,None]*u+np.sin(th)[:,None]*v;F=[]
    for i in range(len(xs)-1):
        for k in range(n):p,q,r_,w=i*n+k,i*n+(k+1)%n,(i+1)*n+k,(i+1)*n+(k+1)%n;F+=[[p,q,r_],[q,w,r_]]
    e=len(xs)*n;l=(len(xs)-1)*n
    for k in range(n):F+=[[e,(k+1)%n,k],[e+1,l+k,l+(k+1)%n]]
    Bv=[]
    for r,sl in zip(rad,slide):cc=c0+ax*sg*.0+ax*sl*.24;Bv.append(np.vstack([(cc+ax*x+r*ring) for x in xs]+[(cc-ax*L)[None],(cc+ax*L)[None]]))
    F=np.array(F);v_=Bv[-1][F]-c0;F=F if np.einsum('ij,ij->i',v_[:,0],np.cross(v_[:,1],v_[:,2])).sum()>0 else F[:,::-1]
    for r,sl,b_,y in list(zip(rad,slide,Bv,Y))[8:]:
        q=y-c0-0*ax;dd=np.linalg.norm(np.cross(q,ax),axis=1).min();
        if dd<r+.001 and sl<.6:print('   bone inside the bar: %.1f mm from the axis, radius %.1f'%(dd*1e3,r*1e3))
    o.update({'ip%d'%s:ip,'Y%d'%s:np.array(Y),'B%d'%s:np.array(Bv),'BF%d'%s:F,'X%d'%s:X,'S%d'%s:S,'T%d'%s:t['T%d'%s],'fi%d'%s:fi});print('pinned',len(ip),'of',len(X))
np.savez(P+'/dl/root/out/hand.npz',**o)
