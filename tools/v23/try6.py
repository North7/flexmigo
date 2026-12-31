import sys,json;sys.path.insert(0,'v23');from hand3 import *
def flexW(P,G=-1.):
    y,z=P[:,1],P[:,2];t=np.clip((y-.868)/(.915-.868),0,1);a=G*.1125*(1-t*t*(3-2*t));s,k=np.sin(a),np.cos(a);dy,dz=y-.893,z-.045;return np.stack([P[:,0],.893+k*dy+s*dz,.045-s*dy+k*dz],1)
def floor(z0):return lambda P:z0-flexW(P)[:,2]
res={}
for name,(z0,spread,give) in dict(p1=(.06724,(0,4,0,-3,-6),.003),p2=(.06724,(0,9,0,-7,-13),.003)).items():
    A_=[]
    for side in(0,1):
        H=build(side);fl=floor(z0);out=[None]
        for k,d in enumerate(H[1:],1):
            b1,b2,b3=[(14,22,12),(18,25,14),(21,27,15),(24,28,16)][k-1];lim=([0,-b1-45,-b2-6,-b3-18],[0,20,20,20])
            x,c,g=fit(d,fl,spread[k],give=give,free=.01,ease=[0,-b1-10,-b2,-b3],lim=lim,pair=0,grid=6.,want=(.15,.4,1));out.append(x);print(name,side,'   ',d['f'],x.round(0),'pad gaps',(g*1e3).round(1),'cost %.1f'%c)
        d=H[0];d['low']=np.array([-30,-35,-25,-25.]);d['high']=np.array([30,25,30,30.])
        x,c,g,dpp=fit_thumb3(d,fl,fl,want=(.1,.5,1),give=give,ease=(0,-10,0,0),free=(.01,.01,.01,.01));out[0]=x;print(name,side,'    thumb',x.round(0),'pad gaps',g.round(1),'deepest %.1f'%dpp)
        A_.append([x.round(1).tolist() for x in out])
    res[name]=dict(a=A_)
json.dump(res,open(sys.argv[1],'w'))
