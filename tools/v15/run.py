# python v15/run.py out.npz pw cone frames ; body loads -> 60 point curves for every page group
import sys;out,pw,cone,n=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]);sys.argv=['x'];sys.path.insert(0,'v15')
import mech as m,json,numpy as np
Q=m.full(json.load(open('v15/before/squat.json'))['frames']);A,I=m.solve(Q,3.6,n=n,pw=pw,cone=cone,tab=m.knee_tab(Q));o={}
for g in dict.fromkeys(r['g'] for r in m.ST):
    i=[k for k,r in enumerate(m.ST) if r['g']==g];v=(A[:,i]*m.FM[i]).sum(1)/m.FM[i].sum();v=np.interp(np.arange(60)/60*n,np.arange(n+1),np.r_[v,v[0]]);F=np.fft.rfft(v);F[7:]=0;o[g]=np.fft.irfft(F,60)
np.savez(out,slack=I['slack'],need=I['need'],**{'g_'+k:v for k,v in o.items()})
print(out,'worst miss',max(m.BAD).round(2),'slack',abs(I['slack']).max(0).round(0)[:22])
