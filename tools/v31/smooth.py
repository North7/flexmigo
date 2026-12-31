# is a movement smooth? biggest jump of joint speed from one frame to the next, and how the elbows and knees run.  python v31/smooth.py folder move...
import sys,json,numpy as np
D=sys.argv[1];K=json.load(open(D+'/walk.json'));B=K['bones'];ix=B.index
for m in sys.argv[2:]:
    F=np.array(json.load(open(D+'/%s.json'%m))['frames']);P=F[:,:,4:];n=P.shape[1];V=np.roll(P,-1,1)-P;A=np.linalg.norm(np.roll(V,-1,1)-V,axis=2)*1e3;q=F[:,:,:4];dq=np.degrees(2*np.arccos(np.clip(np.abs((q*np.roll(q,-1,1)).sum(2)),0,1)));dd=np.abs(np.roll(dq,-1,1)-dq)
    a=np.unravel_index(A.argmax(),A.shape);c=np.unravel_index(dd.argmax(),dd.shape);k=np.unravel_index(dq.argmax(),dq.shape);print('%-11s jump in speed %.1f mm (%s, frame %d) | turn per frame most %.1f deg (%s, %d), its jump %.1f deg (%s, %d)'%(m,A.max(),B[a[0]],a[1],dq.max(),B[k[0]],k[1],dd.max(),B[c[0]],c[1]))
