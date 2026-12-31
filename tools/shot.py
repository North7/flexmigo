import numpy as np,sys
from PIL import Image
def shade(P,Q,view,box,h=900):
    T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]) if Q.shape[1]==4 else Q
    a,b=np.radians(view);R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);X=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]);p=P@(X@R).T
    x0,x1,y0,y1=box;k=h/(y1-y0);w=int((x1-x0)*k);rng=np.random.default_rng(0)
    n=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]);ar=np.linalg.norm(n,axis=1)/2;vn=np.zeros_like(p)
    for i in range(3):np.add.at(vn,T[:,i],n)
    vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
    c=np.minimum(np.ceil(ar*k*k*3).astype(int)+1,4000);i=np.repeat(np.arange(len(T)),c);r=rng.random((len(i),2));s=np.sqrt(r[:,:1]);B=np.c_[1-s,s*(1-r[:,1:]),s*r[:,1:]]
    q=(p[T[i]]*B[:,:,None]).sum(1);m=(vn[T[i]]*B[:,:,None]).sum(1);u=((q[:,0]-x0)*k).astype(int);v=((y1-q[:,1])*k).astype(int);ok=(u>=0)&(u<w)&(v>=0)&(v<h);o=np.argsort(q[ok,2]);l=np.clip(m@[.4,.6,.69],0,1)*.75+.25
    im=np.full((h,w),.93);im[v[ok][o],u[ok][o]]=l[ok][o];return Image.fromarray((im*255).astype('u1'))
if __name__=='__main__':
    z=np.load('v8/mhfull.npz');P,Q=z['P'],z['Q'];ims=[shade(P,Q,v,(-.42,.42,-.02,1.75)) for v in((0,0),(-40,0),(-90,0),(180,0))]
    W=sum(i.width for i in ims);o=Image.new('L',(W,900));x=0
    for i in ims:o.paste(i,(x,0));x+=i.width
    o.save('v8/mh.png')
