import json,sys,numpy as np
sys.argv=['c1.py',sys.argv[1]]+sys.argv[2:];src=open('c1.py').read().split("if __name__")[0];exec(src)
for m,T,c in(('press',4.,2),):
    MO[m]=np.array(json.load(open('mov/%s.json'%m))['frames']);N=round(T*60);t=[];lead=300 if m=='press' else 100
    for k in range(lead):e=min(1,k/(lead-25));e=e*e*(3-2*e);t.append(mix(A0,at(m,0),e))
    for k in range(int(c*N)+1):t.append(at(m,k/N))
    np.savez('v9/track_%s.npz'%m,M=np.array([mats(*q) for q in t]));print(m,len(t),N)
