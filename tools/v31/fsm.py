import sys;sys.path[:0]=['v25'];import json,numpy as np,armang as A
for p in sys.argv[1:]:
    F=np.array(json.load(open(p))['frames']);
    for k in(0,58):
        a=A.angles(F,k);T=A.Ro.from_quat(F[1,k,:4]).as_matrix();g=lambda n:(T.T@(F[A.ix(n),k,4:]-F[1,k,4:])+A.C[1]).round(3).tolist()
        print(p.split('/')[-1],k,{q:round(float(v),2 if q=='down' else 0) for q,v in a.items()},'sh',g('humL'),'el',g('ulnaL'),'wr',g('handL'),'bar',(T.T@(np.r_[0,json.load(open(p))['bar'][k]]-F[1,k,4:])+A.C[1]).round(3).tolist())
