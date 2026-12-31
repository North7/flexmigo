import numpy as np,sys
for m in sys.argv[1:]:
    M=np.load('v11/sim/track_%s.npz'%m)['M'];R0=M[0]
    f=lambda b:[-np.degrees(np.arctan2(-(R0[0][:3,:3].T@M[k][0][:3,:3]).T@np.eye(3)@(R0[0][:3,:3].T@M[k][b][:3,:3])[1,2] if 0 else -(M[k][0][:3,:3].T@M[k][b][:3,:3])[1,2],(M[k][0][:3,:3].T@M[k][b][:3,:3])[1,1])) for k in range(len(M))]
    print(m,'max hip bend',round(max(f(3))),round(max(f(12))))
