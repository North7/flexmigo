import numpy as np
z=np.load('v8/skin2.npz');V,N,F,D=z['V'],z['N'],z['F'],z['D'];T=V[F]
def ray(o,d,far=.09):
    o=np.array(o,float);d=np.array(d,float);d/=np.linalg.norm(d);s=o+d*far;d=-d;a,b,c=T[:,0],T[:,1],T[:,2];e1,e2=b-a,c-a;h=np.cross(d,e2);k=(e1*h).sum(1);k[abs(k)<1e-14]=1e-14;t=s-a;u=(t*h).sum(1)/k;q=np.cross(t,e1);v=q@d/k;w=(e2*q).sum(1)/k;ok=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(w>0);return s+d*w[ok].min() if ok.any() else np.zeros(3)
r=lambda p:'%.4f,%.4f,%.4f'%tuple(p)
P={'patella':((.078,.490,0),(0,0,1)),'tuber':((.080,.425,0),(0,0,1)),'lig':((.079,.455,0),(0,0,1)),'vmo':((.072,.525,0),(-.8,0,.75)),'latmal':((.08,.066,-.012),(1,0,0)),'medmal':((.08,.080,.000),(-1,0,0)),'lathol':((.08,.078,-.02),(.6,0,-.7)),'medhol':((.077,.082,-.02),(-.6,0,-.7)),'ach_hi':((.077,.14,-.0),(0,0,-1)),'ach_lo':((.076,.06,0),(0,0,-1)),
 'olec':((.205,1.124,0),(0,0,-1)),'medepi':((.205,1.130,-.006),(-1,0,-.1)),'latepi':((.205,1.132,-.0),(1,0,-.0)),'latdim':((.205,1.120,0),(.8,0,-.75)),'cub':((.209,1.118,0),(0,0,1)),'ulsty':((.258,.904,.035),(.75,0,-.65)),'radsty':((.255,.895,.045),(0,0,1)),'pal1':((.25,.915,.040),(-1,0,0))}
for k,(o,d) in P.items():print(k,r(ray(o,d)))
for x,zz in((.062,.115),(.083,.122),(.100,.115),(.115,.105),(.128,.092),(.080,.045),(.092,.040),(.066,.140),(.088,.152),(.104,.146),(.117,.135),(.130,.120)):print('foot top',x,zz,r(ray((x,.0,zz),(0,1,0))))
H=(V[:,0]>.2)&(V[:,1]<.9)&(D>.02);q=V[H];d=D[H]
from scipy.cluster.hierarchy import fcluster,linkage
def cl(k,w=.08):
    p=q[abs(d-k)<w];c=fcluster(linkage(p,'single'),.0045,'distance');return [p[c==i].mean(0) for i in range(1,c.max()+1) if (c==i).sum()>6]
for k in(.35,.5,.65,1,1.5,2,2.6):print(k,[r(x) for x in cl(k)])
