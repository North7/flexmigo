# lift and own-axis turn of the upper arm against the trunk, from the pose file. args: json files
import json,sys,numpy as np
B=json.load(open('v13/before/walk.json'))['bones'];it,ih=B.index('thorax'),B.index('humL')
def q2m(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
for fn in sys.argv[1:]:
    F=np.array(json.load(open(fn))['frames']).transpose(1,0,2);o=[]
    for f in(0,len(F)//4,len(F)//2):
        R=q2m(F[f][it][:4]).T@q2m(F[f][ih][:4]);d=R@np.array([0,-1.,0]);a=np.array([0,-1.,0]);v=np.cross(a,d);c=a@d;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);t=(np.eye(3)+K+K@K/(1+c)).T@R
        o.append('%.0f/%.0f'%(np.degrees(np.arccos(np.clip(-d[1],-1,1))),np.degrees(np.arctan2(t[2,0]-t[0,2],t[0,0]+t[2,2]))))
    print(fn,'lift/twist',o)
