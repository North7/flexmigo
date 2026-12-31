import json,sys,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
P=json.load(open(sys.argv[1]));fig,ax=plt.subplots(1,2,figsize=(15,7))
def pts(p,e,n=24):
    a,b=[np.array(p['vertices'][k],float) for k in e['endpoints']];t=np.linspace(0,1,n)[:,None];c=e.get('curvature')
    if not c:return a+(b-a)*t
    ty=c['type'] if isinstance(c,dict) else 'quadratic';pr=c['params'] if isinstance(c,dict) else [c];d=b-a;pe=np.array([-d[1],d[0]]);Q=[a+d*q[0]+pe*q[1] for q in pr] if ty in('quadratic','cubic') else None
    if ty=='quadratic':return (1-t)**2*a+2*t*(1-t)*Q[0]+t*t*b
    if ty=='cubic':return (1-t)**3*a+3*t*(1-t)**2*Q[0]+3*t*t*(1-t)*Q[1]+t**3*b
    print('type',ty,pr);return a+(b-a)*t
for i,(g,q) in enumerate(P.items()):
    x0=0
    for n,p in q['panels'].items():
        E=[pts(p,e) for e in p['edges']];A=np.concatenate(E);o=np.array([x0-A[:,0].min(),0]);x0+=np.ptp(A[:,0])+4
        for k,e in enumerate(E):
            ax[i].plot(*(e+o).T,lw=1.5);m=(e+o)[12];ax[i].text(*m,'%d:%.0f'%(k,np.linalg.norm(np.diff(e,axis=0),axis=1).sum()),fontsize=8)
        ax[i].text(*(A.mean(0)+o),n,ha='center',fontsize=8);print(g,n,'tr',np.round(p['translation'],1),'rot',np.round(p['rotation'],1),'size',np.ptp(A,axis=0).round(1))
    ax[i].set_aspect('equal');ax[i].set_title(g)
    print(g,[[(s['panel'],s['edge']) for s in st[:2]] for st in q['stitches']])
plt.tight_layout();plt.savefig(sys.argv[2],dpi=75)
