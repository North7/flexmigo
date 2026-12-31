# are the sleeves still on the arms? for each sleeve hem: how far round the upper arm it reaches (deg) and its middle along the arm. python v34/slv.py move...
import sys,numpy as np,os,json;mvs=sys.argv[1:]
h=np.load('v19/hang.npz');X0=h['X'];T=h['T'];n0=int(h['n0']);C=np.array(json.load(open('v11/web/walk.json'))['c0'])
e=np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1);u,c=np.unique(e,axis=0,return_counts=True);bd=np.unique(u[c==1]);bd=bd[bd>=n0];
for m in mvs:
    Q=np.memmap('v19/sim/%s.out'%m,'<f4','r').reshape(-1,len(X0),3);M=np.load('v19/sim/track_%s.npz'%m)['M'];r=[]
    for f in range(0,len(Q),max(1,len(Q)//8)):
        o=''
        for s,a,b in((1,8,9),(-1,17,18)):
            i=bd[(X0[bd,0]*s>.17)&(X0[bd,1]>1.1)];A=M[f][a][:,:3]@C[a]+M[f][a][:,3];B=M[f][b][:,:3]@C[b]+M[f][b][:,3];d=B-A;L=np.linalg.norm(d);d/=L;q=Q[f][i]-A;t=q@d;p=q-t[:,None]*d
            v=np.linalg.svd(d[None])[2][1:];an=np.sort(np.arctan2(p@v[0],p@v[1]));g=np.degrees(np.diff(np.r_[an,an[0]+2*np.pi]).max());o+='%3d/%.2f '%(360-g,np.median(t)/L)
        r.append(o)
    print(m,'round the arm deg / along it, L R:',' | '.join(r))
