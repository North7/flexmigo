# free cloth inside the trunk when the arms are up: is it the cloth, or does the skin fold over itself there?  python v32/root3.py <move> <t>
import sys;m,t=sys.argv[1],float(sys.argv[2]);sys.argv=['x'];sys.path[:0]=['v31','v11'];from seen import *
G=np.load('v19/hang.npz');GW=G['GW'];n0a=int(G['n0']);row=[l.split() for l in open('v19/moves.txt') if l.split()[0]==m][0];N,lead=int(row[1]),int(row[3]);arm=GW[:,[8,9,10,11,17,18,19,20]].sum(1)
X=np.memmap('v19/sim/%s.raw'%m,'<f4','r').reshape(-1,nA,3);M=np.load('v19/sim/track_%s.npz'%m)['M'];sh=np.arange(n0a,nA);trunk=np.where(saw<.5)[0]
k=lead+int(N*t);y=posed(M[k],SV,SJ,SW);sn=nrm(y);xx=np.array(X[k][sh],float);d,j=cKDTree(y[trunk]).query(xx);j=trunk[j];s=((xx-y[j])*sn[j]).sum(1);bad=np.where((d<.05)&(s<-.003)&(arm[sh]<.5))[0]
da,ja=cKDTree(y).query(xx[bad]);sa=((xx[bad]-y[ja])*sn[ja]).sum(1)
# winding number of the point: really inside the body or not
def wn(p):
    A,B,C=(y[SF[:,q]]-p for q in range(3));la,lb,lc=(np.linalg.norm(q,axis=1) for q in(A,B,C));return 2*np.arctan2((A*np.cross(B,C)).sum(1),la*lb*lc+(A*B).sum(1)*lc+(B*C).sum(1)*la+(C*A).sum(1)*lb).sum()/(4*np.pi)
sel=bad[::max(1,len(bad)//24)];w_=np.array([wn(xx[b]) for b in sel])
print('%s t=%.2f flagged %d | nearest skin of any kind says inside: %d | winding number %s'%(m,t,len(bad),(sa<-.003).sum(),w_.round(1)))
r=G['GR'][sh[bad]];print('   where:',{a:int(g.sum()) for a,g in {'armpit L':r[:,0]>.09,'armpit R':r[:,0]<-.09,'front mid':(abs(r[:,0])<.09)&(r[:,2]>0),'back mid':(abs(r[:,0])<.09)&(r[:,2]<=0)}.items()},'shoulder height',r[:,1].mean().round(2))
