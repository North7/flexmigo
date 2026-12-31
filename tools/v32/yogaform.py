import sys;sys.path[:0]=['v32','v31'];from touch import *
a=lambda u,v:np.degrees(np.arccos(np.clip(u@v/np.linalg.norm(u)/np.linalg.norm(v),-1,1)))
for m,k in(('tree',60),('cobra',60),('cobra',0)):
    F=np.array(json.load(open(WK+m+'.json'))['frames']);R,P=full(F,k);j=lambda n:P[ix(n)];q=skinp(R,P,XM,C0,al);print('==',m,k)
    print('pelvis up tilt fwd %.0f side %.0f turn %.0f'%(np.degrees(np.arctan2(R[0][2,1],R[0][1,1])),np.degrees(np.arctan2(R[0][0,1],R[0][1,1])),np.degrees(np.arctan2(R[0][0,2],R[0][2,2]))),'| chest fwd %.0f side %.0f'%(np.degrees(np.arctan2(R[1][2,1],R[1][1,1])),np.degrees(np.arctan2(R[1][0,1],R[1][1,1]))),'| chest vs pelvis %.0f'%np.degrees(np.linalg.norm(Ro.from_matrix(R[0].T@R[1]).as_rotvec())),'| head vs chest %.0f'%np.degrees(np.linalg.norm(Ro.from_matrix(R[1].T@R[2]).as_rotvec())),'neck ext sign %.2f'%(R[1].T@R[2])[2,1])
    for s in'LR':
        t=j('shank'+s)-j('thigh'+s);sh=j('foot'+s)-j('shank'+s);print(s,'knee bend %.0f'%a(t,sh),'thigh from vertical %.0f'%a(t,V3(0,-1,0)),'thigh out %.0f (0 ahead 90 side)'%np.degrees(np.arctan2(abs(t[0]),t[2])),'elbow %.0f'%(a(j('ulna'+s)-j('hum'+s),j('hand'+s)-j('ulna'+s))-E0),'upper arm to trunk %.0f'%a(j('ulna'+s)-j('hum'+s),-R[1][:,1]),'hand',(j('hand'+s)-j('hum'+s)).round(2),'hum y %.2f'%j('hum'+s)[1],'foot',j('foot'+s).round(3))
    print('pubis/pelvis front lowest y mm %.0f'%(q[(W([0])>.8)&(XM[:,2]>.05)][:,1].min()*1e3),'nose fwd',R[2][:,2].round(2))
