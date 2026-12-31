# sit-up and twist: the seat used to be measured on the skin, but the sit bones reach lower once the hip is bent: raise the seat 1 cm as the trunk comes up
import sys;sys.path[:0]=['v14','v13','v11'];import json,numpy as np,up14 as u
_l=u.low
def low(b,*a):
    t=np.clip(b.f['pelvis'][0][1,1]/.7,0,1);return _l(b,*a)-.011*t*t*(3-2*t)
u.low=low
W=sys.argv[1]
for m in('situp','twist'):
    d,_=getattr(u,m)();o=json.load(open('v15/before_'+m+'.json'));a=np.array(o['frames']);n=np.array(d['frames']);print(m,a.shape,n.shape,'pelvis moved mm',np.abs(a[0,:,4:]-n[0,:,4:]).max(0)*1e3,'feet',np.abs(a[5,:,4:]-n[5,:,4:]).max()*1e3)
    o['frames']=d['frames'];json.dump(o,open(W+'/'+m+'.json','w'),ensure_ascii=False,separators=(',',':'))
