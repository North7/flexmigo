# the pose against the teaching points, before anything is computed. posecheck.py <WK> move...
import sys,json,os,numpy as np;os.environ['WK']=sys.argv[1];sys.path.insert(0,'../ppf/t');from scipy.spatial.transform import Rotation as Ro;from fem_pose import her,fj
un=lambda v:v/np.linalg.norm(v);ang=lambda a,b:np.degrees(np.arccos(np.clip(un(a)@un(b),-1,1)))
for mv in sys.argv[2:]:
    d=json.load(open(sys.argv[1]+'/'+mv+'.json'));F=np.array(d['frames'],float);bar=np.array(d['bar'],float);n=F.shape[1];L=fj['lift'].get(mv) or [0];up=fj['lift'].get(mv+'Up',0) or 0;gx=(fj.get('grip')or{}).get(mv,0)
    for who in('him','her'):
        print('==',mv,who);bz=[]
        for k in range(n):
            R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy();b=bar[k].copy()
            if who=='her':R,P,db=her(R,P,L[int(k/n*len(L))%len(L)]*1e-3,up,1,gx,mv in('deadlift','sumo'));b=b+db[1:]
            bz.append(b)
            if k not in(0,n//4,n//2,3*n//4):continue
            v=R[1]@[0,1.,0];w=R[0]@[0,1.,0];hip=(P[3]+P[12])/2;kn=(P[5]+P[14])/2;an=(P[6]+P[15])/2;sh=(P[8]+P[17])/2;toe=(P[7]+P[16])/2;mid=an*.4+toe*.6;kv=P[5]-P[3];sv=P[6]-P[5];ft=P[7]-P[6]
            fa=P[11]-P[9];print(' %3d'%k,'前臂離鉛直 側看%.0f 正看%.0f'%(np.degrees(np.arctan2(fa[2],abs(fa[1]))),np.degrees(np.arctan2(fa[0],abs(fa[1])))),'胸前傾 %.0f 骨盆前傾 %.0f(背彎差 %.0f)'%(np.degrees(np.arctan2(v[2],v[1])),np.degrees(np.arctan2(w[2],w[1])),np.degrees(np.arctan2(v[2],v[1]))-np.degrees(np.arctan2(w[2],w[1]))),'膝彎 %.0f 小腿前傾 %.0f 腳尖外 %.0f 膝朝外 %.0f'%(ang(kv,sv),np.degrees(np.arctan2(-sv[2],-sv[1])),np.degrees(np.arctan2(ft[0],ft[2])),np.degrees(np.arctan2(kv[0],kv[2])) if abs(kv[2])>.08 else 0),'高 髖%.2f 膝%.2f 肩%.2f 肘%.2f 腕%.2f 槓%.2f'%(hip[1],kn[1],sh[1],P[9][1],P[11][1],b[0]),'前後cm(對腳中) 槓%+.1f 肩%+.1f 髖%+.1f 膝%+.1f'%tuple((q-mid[2])*100 for q in(b[1],sh[2],hip[2],kn[2])),'半寬cm 踝%.0f 膝%.0f 肩%.0f 肘%.0f 腕%.0f'%tuple(P[i][0]*100 for i in(6,5,8,9,11)),'肘彎 %.0f'%ang(P[9]-P[8],P[11]-P[9]))
        bz=np.array(bz);print('  槓前後移動 %.0f mm，離腳中 %.0f~%.0f mm'%(np.ptp(bz[:,1])*1e3,(bz[:,1].min()-mid[2])*1e3,(bz[:,1].max()-mid[2])*1e3))
