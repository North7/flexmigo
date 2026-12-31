import numpy as np,glob
C=np.array(__import__('json').load(open('v11/web/walk.json'))['c0'])
for f in sorted(glob.glob('v11/sim/track_*.npz')):
    M=np.load(f)['M'];J=np.einsum('fbij,bj->fbi',M[:,:,:,:3],C)+M[:,:,:,3];w=[]
    for a,b in((8,9),(9,10),(10,11),(22,8)):
        d=np.linalg.norm(J[:,a]-J[:,b],axis=1);w.append(round((d.max()-d.min())*1000,1))
    print(f[16:-4],'length change mm',w,'max step mm',round(np.linalg.norm(np.diff(J,axis=0),axis=2).max()*1000,1))
