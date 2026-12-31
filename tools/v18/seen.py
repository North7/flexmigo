# muscle / bone really visible in front of the see-through shell, cm2, all movements, from 14 directions. python v18/seen.py [shell.npz]
import sys;sys.path[:0]=["v17","v13","v11"];SH=sys.argv[1] if len(sys.argv)>1 else "v17/shell.npz";from gap3 import *;from lib import _l
D=[(np.sin(a)*c,s,np.cos(a)*c) for a in np.arange(0,2*np.pi,np.pi/3) for s,c in((.25,.97),(-.5,.866))]+[(0,1,.02),(0,-1,.02)];mm=.003
tri=T[(P[T][:,:,1]<1.45).all(1)].astype('i4');sv,sj,sw,sf=sh(SH);sf=sf.astype('i4');st=np.array([j for j in range(1)])
def ras(X,Tk,lo,w,h):
    Z=np.empty(w*h,'f4');O=np.empty(w*h,'i4');q=np.ascontiguousarray(((X-lo)/np.array([mm,mm,1])).astype('f4'));_l.ras(q,Tk,len(Tk),w,h,Z,O);return Z,O
def run(m):
    F=frames(m);hh=MV.index(m)>=12;out=[];who={}
    for t in(0,.25,.5):
        M=mats(K,F,t);X=kp.posed(M,P,J,W,hh);Y=kp.posed(M,sv,sj,sw,hh);tot=0
        for d in D:
            B=basis(d);x,y=X@B.T,Y@B.T;lo=np.minimum(x[tri.ravel()].min(0),y.min(0))-np.array([.02,.02,0]);hi=np.maximum(x[tri.ravel()].max(0),y.max(0))+.02;w,h=((hi-lo)[:2]/mm).astype(int)
            Zm,Om=ras(x,np.ascontiguousarray(tri),lo,int(w),int(h));Zs,Os=ras(y,np.ascontiguousarray(sf),lo,int(w),int(h));b=(Om>=0)&((Os<0)|(Zm>Zs+.0015));tot+=b.sum()*mm*mm*1e4
            for k,c in zip(*np.unique(ID[tri[Om[b]][:,0]],return_counts=True)):
                s=ID[tri[Om[b]][:,0]]==k;c0=P[tri[Om[b]][s][:,0]].mean(0).round(2).tolist();o_=who.get(k,(0,));who[k]=(o_[0]+c*mm*mm*1e4/len(D),c0)
        out.append(tot/len(D))
    return m,out,sorted(((round(float(v[0]),2),nm[k][:24],v[1]) for k,v in who.items()),reverse=True)[:3]
if __name__=='__main__':
    A={}
    with ProcessPoolExecutor(6) as ex:
        for m,o,w in ex.map(run,MV):A[m]=(max(o),o,w)
    for m in sorted(A,key=lambda k:-A[k][0]):
        if A[m][0]>.6:print('%-10s'%m,np.round(A[m][1],2),A[m][2])
    print('mean of worst',round(np.mean([a[0] for a in A.values()]),2),'n',len(A))
