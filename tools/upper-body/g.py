import numpy as np,struct,zlib,sys
z=np.load('v11/body.npz');V,F=z['V'],z['F'];ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
def f4(x,v):return mix(mix(mix(v[0],v[1],np.clip((x-.228)/.02,0,1)),v[2],np.clip((x-.248)/.02,0,1)),v[3],np.clip((x-.268)/.0265,0,1))
def fl(p,cy,cz,a):
    s,k=np.sin(a),np.cos(a);y=p[:,1]-cy;w=p[:,2]-cz;q=p.copy();q[:,1]=cy+k*y+s*w;q[:,2]=cz-s*y+k*w;return q   # glsl mat2 columns (k,-s),(s,k)
def grip(p,g,own=0,A=(1.45,1.36,1.24,1.31),B=(.35,.14,0,0),Cc=.35):
    p=p.copy();x=np.abs(p[:,0]);m=(x>.2)&(p[:,1]<.885)&(p[:,1]>.72);th=m&(x>.285)&(p[:,1]>.792)&(p[:,2]>.072-.35*(p[:,1]-.8));o=p.copy()
    f=m&~th;q=p[f];x=x[f];d=lambda c,e,n:(q[:,1]-c)*n[0]+(q[:,2]-e)*n[1]
    a=(f4(x,(.811,.805,.8,.799)),f4(x,(.06,.058,.056,.056)));b=(f4(x,(.7915,.778,.77,.7713)),f4(x,(.087,.0895,.091,.0827)));c=(f4(x,(.794,.781,.769,.769)),f4(x,(.106,.115,.118,.1055)))
    w1=ss(-.007,.007,d(*a,(-.65,.76)));w2=ss(-.006,.006,d(*b,(-.34,.94)));w3=ss(-.005,.005,d(*c,(.34,.94)))
    r=fl(q,*c,-g*w3*Cc);r=fl(r,*b,g*w2*f4(x,A));r=fl(r,*a,-g*w1*f4(x,B));o[f]=r
    if th.any():
        q=p[th];a=(.843,.0695);b=(.8182,.0846);w1=ss(-.006,.008,(q[:,1]-a[0])*-.85+(q[:,2]-a[1])*.52);w2=ss(-.007,.007,(q[:,1]-b[0])*-.8+(q[:,2]-b[1])*.6);r=fl(q,*b,-g*w2*1.17);r=fl(r,*a,g*w1*.59);o[th]=r
    return o
if __name__=='__main__':
    for lo,hi in((.21,.235),(.235,.255),(.255,.278),(.278,.3)):
        k=(V[:,0]>lo)&(V[:,0]<hi)&(V[:,1]<.86)&(V[:,1]>.72);P=V[k]
        for g in(0,1):
            Q=grip(P,g);r=np.hypot(Q[:,1]-.812,Q[:,2]-.0805);print(lo,g,'closest to bar axis mm',round(r.min()*1000,1),'tip',Q[np.argmax(P[:,2])].round(3),'lowest',Q[:,1].min().round(3))
