# Her bust under clothes .
# First principles: a bra only reshapes the fat (the scans give +69 cm3 with its own pads): round, carried higher, the two sides a little nearer and facing forward; the cloth then spans the hollow between them and leaves the lower curve softly.
# Numbers: 45 women scanned without and with a bra (JTATM 12(1), 2021): bust point +20.1 mm up, distance between the points -23.9 mm (push-up types; an earlier study it cites: -9.2 mm). Here +10 (she is young and firm, the lift grows with a hanging breast) and -24.
# Only the top (ftee) uses it. Skin, shell and muscles are untouched.   python v32/bra.py <walker> <out npz> [up mm] [span mm]
import sys,json,numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter as gf
D=sys.argv[1].rstrip('/')+'/';out=sys.argv[2];UP=float(sys.argv[3])*1e-3 if len(sys.argv)>3 else .010;SP=float(sys.argv[4])*1e-3 if len(sys.argv)>4 else .024
J=json.load(open(D+'fem.json'));n=J['n'][0];up=J['up'];rd=lambda p:np.frombuffer(open(p,'rb').read(),'<i2')[:n*3].reshape(-1,3)*1e-4
X=rd(D+'fem.bin');X0=rd('v30/femsrc/fem.bin');A=np.load('v24/fem2_full.npz')['PA']*up;F=np.load('v24/femflat_full.npz')['PA']*up
m=(X0[:,1]>1.08)&(X0[:,1]<1.46)&(X0[:,2]>-.03)&(np.abs(X0[:,0])<.19);T=cKDTree(A);d,j=T.query(X0[m],k=6);w=1/(d+1e-5)**2;w*=np.clip((.02-d[:,:1])/.01,0,1);s=(w[:,:,None]*(A-F)[j]).sum(1)/np.maximum(w.sum(1),1e-9)[:,None]
XF=X.copy();XF[m]=X0[m]-s
if __name__=='__main__':
    print('n',n,'up',up)
    tr=m&(np.linalg.norm(X-XF,axis=1)>.001);print('points in the breast',tr.sum())
    for nm,Y in(('flat',XF),('old',X0),('now',X)):
        q=m&(X0[:,0]>.03)&(X0[:,0]<.15)&(X0[:,1]>1.16)&(X0[:,1]<1.36);i=np.where(q)[0][Y[q][:,2].argmax()];print(nm,'bust point',Y[i].round(4))
    # vertical profile at the bust point and horizontal one
    q=(X[:,2]>0)&(X[:,1]>1.1)&(X[:,1]<1.45)&(np.abs(X[:,0])<.18)
    g=lambda Y,a,b:griddata(Y[q][:,:2],Y[q][:,2],(a,b))
    ys=np.arange(1.12,1.42,.02);i=np.where(q&(X[:,0]>0))[0];i=i[X[i,2].argmax()];bx,by=X[i,:2]
    print('y   ',ys.round(2));print('now ',(1e3*g(X,np.full(len(ys),bx),ys)).round());print('flat',(1e3*g(XF,np.full(len(ys),bx),ys)).round())
    xs=np.arange(0,.17,.01);print('x   ',xs.round(2));print('now ',(1e3*g(X,xs,np.full(len(xs),by))).round());print('flat',(1e3*g(XF,xs,np.full(len(xs),by))).round())

    # ---- the new shape
    ax=lambda P:np.abs(P[:,0]);bx0=.1105;cx=bx0-SP/2;cy=1.271+UP
    RI,RO,RD,RU=.080,.060,.084,.095;TILT=np.radians(8)
    reg=(X0[:,1]>1.10)&(X0[:,1]<1.44)&(X0[:,2]>-.03)&(ax(X0)<.19);ad=np.zeros(n)
    B=X-XF;vol=lambda H:0
    xg=np.arange(-.17,.1701,.0025);yg=np.arange(1.08,1.4601,.0025);GX,GY=np.meshgrid(xg,yg)
    front=reg&(X0[:,2]>0);grid=lambda Y:np.nan_to_num(griddata(Y[front][:,:2],Y[front][:,2],(GX,GY)),nan=0.)
    def shape(H):
        Y=XF.copy();i=np.where(reg)[0];P=XF[i];sg=np.sign(P[:,0]);dx=np.abs(P[:,0])-(cx-.004);dy=P[:,1]-(cy-.010)
        r=np.sqrt((dx/np.where(dx<0,RI,RO))**2+(dy/np.where(dy<0,RD,RU))**2);r=np.clip(r,0,1);e=np.where(dy<0,.85,1.05);k=np.clip(dy/.03+.5,0,1);e=.85+.22*k*k*(3-2*k)
        h=H*(1-r**2.1)**e;Y[i]+=h[:,None]*np.c_[sg*np.sin(TILT),np.full(len(i),.05),np.full(len(i),np.cos(TILT))];return Y
    # same amount of fat: the closed volume between chest wall and surface (prisms over the triangles are not needed: both are read on one grid seen from 25 degrees outside, where neither surface overhangs)
    c,sn=np.cos(np.radians(25)),np.sin(np.radians(25))
    def V(Y):
        q=reg&(X0[:,0]>.004);u=Y[q,0]*c-Y[q,2]*sn;f=Y[q,0]*sn+Y[q,2]*c;ug,vg=np.meshgrid(np.arange(-.09,.16,.003),np.arange(1.12,1.42,.003));return griddata(np.c_[u,Y[q,1]],f,(ug,vg))
    tx,ty=cx,cy
    base=V(XF);vl=lambda Y:np.nansum(np.clip(V(Y)-base,0,None))*9e-6*1e6;v0=vl(X);lo,hi=.02,.09
    top=lambda Y:(lambda q:Y[q[np.argsort(-Y[q,2])[:25]]].mean(0))(np.where(reg&(Y[:,0]>.02))[0]);tz=top(X)[2]-.001;H=.045;c0=(cx,cy)
    for it in range(25):   # the mound is moved until its highest point sits where the scans put it; it stands out as far as before (scans: chest girth grows by 24 mm, it does not shrink), so the sides get fuller
        Y=shape(H);px,py,pz=top(Y);cx=np.clip(cx+.6*(tx-px),c0[0]-.018,c0[0]+.018);cy=np.clip(cy+.6*(ty-py),c0[1]-.018,c0[1]+.018);H+=.7*(tz-pz)
    print('mound centre',round(cx,4),round(cy,4))
    Y=shape(H);print('fat on one side %.0f cm3 before, %.0f after; height off the chest %.0f mm'%(v0,vl(Y),H*1e3))
    # cloth: spans the hollow between the two sides, and leaves the lower curve softly on its way to the hem
    Z=grid(Y)
    def env(z,t):
        ok=np.where(z>0)[0];h=[]
        for i in ok:
            while len(h)>1 and (z[h[-1]]-z[h[-2]])*(t[i]-t[h[-2]])<=(z[i]-z[h[-2]])*(t[h[-1]]-t[h[-2]]):h.pop()
            h.append(i)
        return np.maximum(np.interp(t,t[h],z[h]),z) if len(h)>1 else z
    a=np.array([env(r,xg) for r in Z])-Z;a*=(np.abs(GX)<tx+.01);a*=np.clip((1.40-GY)/.05,0,1)
    Z1=Z+.34*a;b=np.array([env(r,yg) for r in Z1.T]).T-Z1;b*=np.clip((ty-GY)/.02,0,1)*np.clip((GY-1.085)/.03,0,1)
    dz=gf(.34*a+.22*b,2.2)
    from scipy.interpolate import RegularGridInterpolator as RG
    i=np.where(front)[0];ex=RG((yg,xg),dz,bounds_error=False,fill_value=0)(Y[i][:,[1,0]]);nz=np.clip((X0[i,2]-.0)/.04,0,1);Y[i,2]+=ex*nz
    sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));fade=sm((.150-ax(X))/.040)*sm((1.362-X[:,1])/.06)*sm((X[:,1]-1.09)/.03);Y=X+(Y-X)*fade[:,None]   # nothing changes at the armpit, the collar and the hem
    dl=Y-X;t=np.linalg.norm(dl,axis=1);use=np.where(t>2e-4)[0];print('points',len(use),'most mm',t.max()*1e3)
    j=np.where(reg&(Y[:,0]>.02))[0];j=j[Y[j,2].argmax()];print('bust point now',Y[j].round(4),'was',X[np.where(reg&(X[:,0]>.02))[0]][:,2].max())
    np.savez(out,ix=use,d=dl[use])
    g=lambda Y,a,b:griddata(Y[q0][:,:2],Y[q0][:,2],(a,b));q0=front
    print('y   ',ys.round(2));print('new ',(1e3*g(Y,np.full(len(ys),tx),ys)).round());print('new ',(1e3*g(Y,xs,np.full(len(xs),ty))).round())
