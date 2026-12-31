import sys;sys.argv=['x'];sys.path.insert(0,'v15')
import mech as m,json,numpy as np
Q=m.full(json.load(open('v15/before/squat.json'))['frames']);A,I=m.solve(Q,3.6,n=2,tab=m.knee_tab(Q));r=I['rows'];k=1
for j,l in(('humL',0),('humL',1),('humL',2),('scapL',0),('scapL',1),('scapL',2)):
    i=r.index(j)+l;t=I['arm'][k,i]*I['cap'][k]*A[k];o=np.argsort(-abs(t));print(j,'xyz'[l],'need',round(I['need'][k,i],1),'slack',round(I['slack'][k,i],1),[(m.ST[q]['name'].replace(' of ','')[:20]+str(m.ST[q]['c']),round(I['arm'][k,i,q]*100,1),round(t[q],1)) for q in o[:7]])
