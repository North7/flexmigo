# what is on top around a place, as in the page: python v13/who.py move t az
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
K,buf,P,ID,J,W,N,T,cn=load();nm=[x[0] if x else '' for x in K['names']];e=np.load('v13/cover.npz')['e'];ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));bias=.045*(1-ss(0,.06,e))
m,t,az=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);X=kp.posed(mats(K,frames(m),t),P,J,W,True);d=np.array([np.sin(az)*np.cos(.1),np.sin(.1),np.cos(az)*np.cos(.1)])
q,Z,O=view(X-bias[:,None]*d,T,d,2);tip=[i for i,x in enumerate(nm) if x=='Left scapula'][0];k=np.where(ID==tip)[0];k=k[P[k,1].argsort()[:30]];c=q[k,:2].mean(0).astype(int);w=O[max(c[1]-60,0):c[1]+30,max(c[0]-45,0):c[0]+45];w=w[w>=0]
i=ID[T[w,0]];
for a,n in sorted(zip(*np.unique(i,return_counts=True)),key=lambda x:-x[1])[:14]:f=w[i==a];print('%5.1f cm2 %-40s e %.3f'%(n*.04,nm[a] if a<len(nm) else a,np.median(e[T[f]].mean(1))))
