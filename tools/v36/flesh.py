# how low the bar can come onto the free flesh of her shoulder (nothing pressed yet), from solved frames
import sys;sys.path[:0]=['v11'];import numpy as np
from kp import C as JC
G='../../ppf/dl/root/local/share/ppf-cts/git-main/fm_QF/session/output/';d=np.load('../../ppfF/dl/root/out/frontsquat_drive.npz');MM=np.load('v19/sim/track_frontsquat.npz')['M'];B=np.load('../../ppfF/dl/root/out/frontsquat_bar.npz')['Y'];X=d['X']
for i in (24,27,29,30,31):
    v=np.fromfile(G+'vert_%d.bin'%i,'<f4').reshape(-1,3);f=d['fr'][i];M=MM[f];s=M[8][:,:3]@JC[8]+M[8][:,3];e=M[8][:,:3]@JC[9]+M[8][:,3];u=(e-s)[1:];u/=np.linalg.norm(u);ax=B[i][:,1:].mean(0);q=v[(abs(v[:,0])>.07)&(abs(v[:,0])<.15)][:,1:]
    o=[]
    for al in (.0,.01,.02,.03,.05):
        c=s[1:]+al*u;n=np.array([-u[1],u[0]]);n*=np.sign(n[0]);t=np.linspace(.02,.12,201);ok=[(np.hypot(*(q-(c+h*n)).T)<.014).any() for h in t];h=t[np.where(ok)[0].max()] if any(ok) else 0;p=c+h*n;o.append('%d mm along: axis %.0f mm off bone, yz %s'%(al*1e3,h*1e3,p.round(3)))
    print('frame',i,f,'shoulder',s.round(3),'arm down deg %.0f'%np.degrees(np.arctan2(-u[0],u[1])),'bar now',ax.round(3));print('   '+'\n   '.join(o))
