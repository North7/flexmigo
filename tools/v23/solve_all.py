# every case of v23/specs.py solved for one kind of hand: python v23/solve_all.py skin|anat [workers]
import sys,json,os,numpy as np;sys.path.insert(0,'v23')
KIND=sys.argv[1];NW=int(sys.argv[2]) if len(sys.argv)>2 else 2
import specs
if KIND=='skin':import hand3 as HM
else:import hand5 as HM
from hand3 import rod,plane,both,caps,fit,fit_thumb3,together,beside,joints,gaps,unit
OUT='v23/sol_%s.json'%KIND
BASE=[(4,10,14),(14,22,12),(18,25,14),(21,27,15),(24,28,16)]
def flexW(P,G=-1.):
    y,z=P[:,1],P[:,2];t=np.clip((y-.868)/(.915-.868),0,1);a=G*.1125*(1-t*t*(3-2*t));s,k=np.sin(a),np.cos(a);dy,dz=y-.893,z-.045;return np.stack([P[:,0],.893+k*dy+s*dz,.045-s*dy+k*dz],1)
def solve(job):
    side,sp=job;sg=1-2*side;H=HM.build(side);kind=sp[0];log=[];B=BASE if KIND=='skin' else [BASE[0]]+[tuple(d['rest']) for d in H[1:]]
    if kind=='rest':return job,dict(a=[[0,0,0,0]]*5),''
    if kind=='rack':return job,dict(a=np.round([[0,-10,0,0]]+[[(0,2,0,-2,-4)[k],-B[k][0]-28,-B[k][1]+22,-B[k][2]+14] for k in range(1,5)],1).tolist()),''
    if kind in('open','straight'):
        ab=together(H) if kind=='straight' else [0,2,0,-2,-4];e=(0,0,0) if kind=='straight' else (5,7,5)
        A=[[0,0,0,0] if kind=='open' else [0,8,0,0]]+[[ab[k],-B[k][0]+e[0],-B[k][1]+e[1],-B[k][2]+e[2]] for k in range(1,5)];return job,dict(a=np.round(A,1).tolist()),''
    if kind=='rod':
        r=sp[1]/1000;a=np.array(sp[2],float)*[1,sg,sg];a=unit(a);stop=sp[3]
        if KIND=='skin':s=np.array([0,.004,-.011-(r-.0145)]);c=np.array([.26*sg,.812,.0805])-s
        else:s=None;c=np.array([.26*sg,.812,.0805])
        bar=rod(c,a,r+(0 if KIND=='skin' else .005));   # bones and tendons carry about 5 mm of flesh that the anatomical layers do not draw
        ab=together(H);last=None;out=[None]
        for k,d in enumerate(H[1:],1):
            x,cst,g=fit(d,bar,ab[k],ease=last,free=(.004 if KIND=='skin' else .02) if last is not None else 0);last=x;out.append(x);log.append('%d %s gaps %s'%(d['f'],x.round(0),(g*1e3).round(1)))
        things=[bar]+[caps(d,x) for d,x in zip(H[1:],out[1:])]
        if stop is not None:things.append(plane([-sg,0,0],[(.26+stop/1000)*sg,0,0]))
        if stop is None:
            # a long bar: the thumb comes over the tips of the index and middle fingers and locks them, as a closed grip does
            q1,q2=joints(H[1],out[1]),joints(H[2],out[2]);m=((q1[2]+q1[3])+(q2[2]+q2[3]))/4;v=m-c;v=v-a*(v@a);tgt=m+unit(v)*.016;wall=both(*things)
            def over(j):e=np.linalg.norm((j[2]+j[3])/2-tgt)*1000;return .3*e*e
            x,cst,g,dp=fit_thumb3(H[0],wall,wall,across=over,ease=(10,30,25,30),want=(0,.3,1))
            j=joints(H[0],x);off=np.linalg.norm((j[2]+j[3])/2-tgt)*1000;log.append('thumb over the fingers, %.0f mm short'%off)
            if off>28:x,cst,g,dp=fit_thumb3(H[0],bar,wall);log.append('too far: thumb laid on the bar instead')
        else:x,cst,g,dp=fit_thumb3(H[0],bar,both(*things))
        out[0]=x;log.append('thumb %s gaps %s deepest %.1f'%(x.round(0),g.round(1),dp))
        res=dict(a=[x.round(1).tolist() for x in out])
        if s is not None:res['s']=s.round(4).tolist()
        return job,res,' | '.join(log)
    if kind=='plane':
        z0=sp[1]/1000-(0 if KIND=='skin' else .007);n=unit(np.array(sp[2],float)*[sg,1,1]);Hp=np.array([.26*sg,.80,z0]);fl=lambda P:(flexW(P)-Hp)@n;out=[None];spread=together(H) if len(sp)>3 else (0,4,0,-3,-6);gv=.0015 if len(sp)>3 else .003
        for k,d in enumerate(H[1:],1):
            b1,b2,b3=B[k];lim=([0,-b1-45,-b2-6,-b3-18],[0,20,20,20])
            x,cst,g=fit(d,fl,spread[k],give=gv,free=.01,ease=[0,-b1-10,-b2,-b3],lim=lim,pair=0,grid=6.,want=(.15,.4,1));out.append(x);log.append('%d %s gaps %s'%(d['f'],x.round(0),(g*1e3).round(1)))
        if len(sp)>3:
            # palms together: once the fingers lie flat, turn each sideways until it runs along the middle one, and settle them again
            spread=beside(H,[np.zeros(4)]+out[1:]);log.append('beside %s'%np.round(spread,1))
            for k,d in enumerate(H[1:],1):
                b1,b2,b3=B[k];lim=([0,-b1-45,-b2-6,-b3-18],[0,20,20,20]);x,cst,g=fit(d,fl,spread[k],give=gv,free=.01,ease=out[k],lim=lim,pair=0,grid=6.,want=(.15,.4,1));out[k]=x;log.append('%d %s gaps %s'%(d['f'],x.round(0),(g*1e3).round(1)))
        d=H[0];d['low']=np.array([-30,-35,-25,-25.]);d['high']=np.array([30,25,30,30.])
        x,cst,g,dp=fit_thumb3(d,fl,fl,want=(.1,.5,1),give=gv,ease=(0,-10,0,0) if len(sp)<4 else (0,10,0,0),free=(.01,.01,.01,.01));out[0]=x;log.append('thumb %s gaps %s deepest %.1f'%(x.round(0),g.round(1),dp))
        return job,dict(a=[x.round(1).tolist() for x in out]),' | '.join(log)
if __name__=='__main__':
    from multiprocessing import Pool
    need=set()
    for m in specs.SV:
        for i in(0,1):need.add((i,specs.spec(m,i)))
    done=json.load(open(OUT)) if os.path.exists(OUT) else {}
    jobs=[j for j in sorted(need,key=str) if json.dumps(j) not in done];print(len(need),'cases with sides,',len(jobs),'to solve',flush=True)
    with Pool(NW) as p:
        for job,res,log in p.imap_unordered(solve,jobs):
            done[json.dumps(job)]=res;json.dump(done,open(OUT,'w'));print(job,log,flush=True)
    print('done',len(done))
