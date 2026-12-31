import json,sys,numpy as np
which=sys.argv[2:];sys.argv=['c1.py',sys.argv[1]];src=open('c1.py').read().split("if __name__")[0];exec(src)
SET=dict(bsquat=(4.4,100),thrust=(3.8,200),calf=(3.,100),legext=(3.8,200),legcurl=(3.8,240),hipabd=(3.8,200),hipadd=(3.8,200))
for m in which:
    T,lead=SET[m];MO[m]=np.array(json.load(open('mov/%s.json'%m))['frames']);N=round(T*60);t=[]
    for k in range(lead):e=min(1,k/(lead-25));e=e*e*(3-2*e);t.append(mix(A0,at(m,0),e))
    for k in range(int(1.3*N)+1):t.append(at(m,k/N))
    np.savez('v9/track_%s.npz'%m,M=np.array([mats(*q) for q in t]));print(m,len(t),N,lead)
