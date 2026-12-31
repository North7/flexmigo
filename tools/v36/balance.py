# where the weight of body and bar falls, against the foot (heel to toe tip), cm from the middle of the foot. balance.py <WK> <bar kg him> <her> move...
import sys,json,os,numpy as np;os.environ['WK']=sys.argv[1];sys.path.insert(0,'../ppf/t');from scipy.spatial.transform import Rotation as Ro;from fem_pose import her,fj
SEG=[(3,5,.1416,.41),(5,6,.0433,.44),(6,7,.0137,.5),(8,9,.0271,.58),(9,11,.0162,.46),(11,11,.0061,0)]
for mv in sys.argv[4:]:
    d=json.load(open(sys.argv[1]+'/'+mv+'.json'));F=np.array(d['frames'],float);bar=np.array(d['bar'],float);n=F.shape[1];L=fj['lift'].get(mv) or [0];up=fj['lift'].get(mv+'Up',0) or 0;gx=(fj.get('grip')or{}).get(mv,0)
    for who,m,bk in(('him',75,float(sys.argv[2])),('her',60,float(sys.argv[3]))):
        o=[]
        for k in range(0,n,n//8):
            R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:].copy();b=bar[k].copy()
            if who=='her':R,P,db=her(R,P,L[int(k/n*len(L))%len(L)]*1e-3,up,1,gx,mv in('deadlift','sumo'));b=b+db[1:]
            z=0;M=0
            for i,j,f,c in SEG:
                for q in(0,9):z+=f*m*(P[i+q]*(1-c)+P[j+q]*c)[2];M+=f*m
            hip=(P[3]+P[12])/2;sh=(P[8]+P[17])/2;z+=.4346*m*(hip*.55+sh*.45)[2]+.0694*m*(P[2]+R[2]@[0,.12,.01])[2];M+=.504*m;c0=(P[6][2]+P[15][2])/2;tow=(P[7][2]+P[16][2])/2;heel=c0-.05;tip=tow+.06;mid=(heel+tip)/2;o.append('%+.1f'%(((z+bk*b[1])/(M+bk)-mid)*100))
        print(mv,who,'foot half length %.0f cm; weight from the middle of the foot, cm:'%((tip-heel)*50),' '.join(o))
