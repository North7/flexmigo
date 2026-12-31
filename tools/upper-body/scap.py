# give the rig collar bones and shoulder blades. Every old movement stays exactly as it was: only the share a point had on the chest is divided, in whole 1/255 steps
import json,re,sys,numpy as np,meshoptimizer as mo
from scipy.spatial import cKDTree
B='v11/before/';O='v11/web/';K=json.load(open(B+'walk.json'));nm=[x[0] if x else '' for x in K['names']];C0=np.array(K['c0'])
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rd(buf,L,k):
    o,l,st=L[k];n=L['count'];return np.frombuffer(np.ascontiguousarray(mo.decode_vertex_buffer(n,st,buf[o:o+l])).tobytes(),'u1')[:n*st].reshape(n,st)
def full(j,w):
    a=np.zeros((len(j),25),int);[np.add.at(a,(np.arange(len(j)),j[:,k].astype(int)),w[:,k].astype(int)) for k in range(4)];return a
CL,SC=[21,23],[22,24]
def split(j,w,c,s,side):   # c,s = parts of the chest share that go to collar bone and blade
    a=full(j,w);t=a[:,1].copy();r=np.arange(len(a));x=np.round(t*c).astype(int);y=np.minimum(np.round(t*s).astype(int),t-x)
    x[x<4]=0;y[y<4]=0;rest=t-x-y;m=(rest>0)&(rest<5);y[m&(y>0)]+=rest[m&(y>0)];x[m&(y==0)&(x>0)]+=rest[m&(y==0)&(x>0)];rest=t-x-y
    other=(a[:,[0]+list(range(2,21))]>0).sum(1)
    for _ in range(3):   # never more than four bones: fold the smallest new share into the largest
        n=other+(x>0)+(y>0)+(rest>0);bad=np.where(n>4)[0]
        if not len(bad):break
        q=np.stack([x,y,rest],1)[bad].astype(float);q[q==0]=1e9;lo=q.argmin(1);q[q>1e8]=-1;hi=q.argmax(1);z=np.stack([x,y,rest],1);z[bad,hi]+=z[bad,lo];z[bad,lo]=0;x,y,rest=z.T
    a[r,1]=rest;a[r,np.array(CL)[side]]+=x;a[r,np.array(SC)[side]]+=y;o=np.argsort(-a,1,kind='stable')[:,:4];q=np.take_along_axis(a,o,1);assert (q.sum(1)==255).all(),(q.sum(1).min());return o.astype('u1'),q.astype('u1')
# ---- body
buf=open(B+'body.bin','rb').read();LY=K['layers'];P=[];ID=[];J=[];W=[]
for L in LY:q=rd(buf,L,'p').copy().view('<i2').reshape(-1,4);P.append(q[:,:3]*1e-4);ID.append(q[:,3].astype(int));J.append(rd(buf,L,'j').copy());W.append(rd(buf,L,'w').copy())
cn=np.cumsum([0]+[len(p) for p in P]);P=np.concatenate(P);ID=np.concatenate(ID);J=np.concatenate(J);W=np.concatenate(W);N_=np.array(nm)[ID];low=np.array([x.lower() for x in nm])[ID]
has=lambda p,l=low:np.array([bool(re.search(p,x)) for x in nm_l])[ID]
nm_l=[x.lower() for x in nm]
side=np.where(np.array(['right' in x.split() for x in nm_l])[ID],1,0)
clv=has('clavicle$');sca=has('scapula$')&~has('levator');axb=has(r'rib\b|sternum|manubrium|vertebra|atlas|axis|occipital|costal cart|xiphoid')&(ID<800);print('bones',clv.sum(),sca.sum(),axb.sum())
lat=P[clv&(side==0)];SCj=lat[lat[:,0]<np.quantile(lat[:,0],.06)].mean(0);ACj=lat[lat[:,0]>np.quantile(lat[:,0],.95)].mean(0);print('SC',SCj.round(3),'AC',ACj.round(3))
T={}
for s in(0,1):T['c',s]=cKDTree(P[clv&(side==s)]);T['s',s]=cKDTree(P[sca&(side==s)])
T['a']=cKDTree(P[axb]);T['v']=cKDTree(P[has(r'vertebra|atlas|axis|occipital')&(np.arange(len(P))<cn[1])])
c=np.zeros(len(P));s=np.zeros(len(P));c[clv]=1;s[sca]=1
def dist(k,i):return T[k].query(P[i],workers=-1)[0]+.002
def gird(i,sd,to,fr,p=2.2):  # share for the girdle against what the muscle holds on to on the trunk; and collar bone against blade
    dc=dist(('c',sd),i) if 'c' in to else np.full(len(i),9.);ds=dist(('s',sd),i) if 's' in to else np.full(len(i),9.);g=np.minimum(dc,ds);h=1. if fr is None else (lambda da:da**p/(da**p+g**p))(dist(fr,i));u=ds**3/(ds**3+dc**3);return h*u,h*(1-u)
RU=[(r'deltoid','cs',None),(r'supraspinatus|infraspinatus|teres (major|minor)|subscapularis|coracobrachialis|biceps brachii|long head of \w+ triceps','s',None),(r'part of \w+ trapezius','cs','v'),(r'rhomboid|levator scap','s','v'),(r'serratus anterior|pectoralis minor','s','a'),(r'subclavius','c','a'),(r'clavicular part of \w+ pectoralis','c','a')]
for rx,to,fr in RU:
    m=has(rx)
    for sd in(0,1):
        i=np.where(m&(side==sd)&(np.arange(len(P))>=cn[1]))[0]
        if not len(i):print('none',rx);continue
        x,y=gird(i,sd,to,fr)
        for q in set(ID[i]):   # even it out along each muscle
            k=np.where(ID[i]==q)[0];d,n=cKDTree(P[i[k]]).query(P[i[k]],k=min(60,len(k)));w=np.exp(-.5*(d/.012)**2);w/=w.sum(1,keepdims=True)
            for _ in range(2):x[k]=(x[k][n]*w).sum(1);y[k]=(y[k][n]*w).sum(1)
        c[i]=x;s[i]=y
i=np.where(has('latissimus'))[0]
for sd in(0,1):
    k=i[side[i]==sd];ds=dist(('s',sd),k);s[k]=.75*np.exp(-(ds/.030)**2)*ss(1.17,1.25,P[k][:,1])
# muscles that run from the trunk to the upper arm: the arm's share falls off evenly with the distance along the muscle from where it holds the bone, so a raised arm stretches them like a sheet instead of tearing off flakes
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra,connected_components
TR=[]
for q,L in enumerate(LY):
    o,l,k=L['i'];TR.append(np.asarray(mo.decode_index_buffer(k,4,buf[o:o+l])).reshape(-1).view('<u4').reshape(-1,3).astype(int)+cn[q])
TR=np.concatenate(TR);HUM=[8,17];F_=full(J,W)
T['h0']=cKDTree(P[has('humerus$')&(side==0)]);T['h1']=cKDTree(P[has('humerus$')&(side==1)])
for rx,L_,near in ((r'part of \w+ pectoralis major',.185,.012),(r'latissimus dorsi',.21,.012),(r'teres major',.12,.010)):
    for q in np.where([bool(re.search(rx,x)) for x in nm_l])[0]:
        v=np.where(ID==q)[0]
        if not len(v):continue
        sd=side[v[0]];_,wi=np.unique(np.round(P[v]*5e3).astype(int),axis=0,return_inverse=True);wi=wi.ravel();nw=wi.max()+1;pw=np.zeros((nw,3));pw[wi]=P[v];mp=np.full(len(P),-1);mp[v]=wi;t=mp[TR[(ID[TR]==q).all(1)]]
        e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);d,nb=cKDTree(pw).query(pw,k=7);far=d[:,1:]<.006;e=np.r_[e,np.c_[np.repeat(np.arange(nw),6),nb[:,1:].ravel()][far.ravel()]];w=np.linalg.norm(pw[e[:,0]]-pw[e[:,1]],axis=1)+1e-6
        G_=coo_matrix((w,(e[:,0],e[:,1])),(nw,nw)).tocsr();dh=T['h%d'%sd].query(pw)[0];st=np.where(dh<max(near,np.quantile(dh,.01)))[0];g=dijkstra(G_,False,st,min_only=True);bad=~np.isfinite(g)
        if bad.any():g[bad]=g[~bad][cKDTree(pw[~bad]).query(pw[bad])[1]]
        a_=np.clip(1-g/L_,0,1);a_=a_*a_*(1.6-.6*a_)
        if 'teres' in rx:a_=np.clip(1-g/L_,0,1)
        d,n=cKDTree(pw).query(pw,k=min(50,nw));k_=np.exp(-.5*(d/.010)**2);k_/=k_.sum(1,keepdims=True)
        for _ in range(3):a_=(a_[n]*k_).sum(1)
        a_=a_[wi];old=F_[v].astype(float);h=old[:,HUM[sd]].copy();rest=old.copy();rest[:,HUM[sd]]=0;rs=rest.sum(1,keepdims=True);zero=rs[:,0]<1;rest[zero,1]=1;rs[zero]=1
        new=rest/rs*(1-a_)[:,None];new[:,HUM[sd]]=a_;o=np.argsort(-new,1)[:,:4];x=np.take_along_axis(new,o,1);x/=x.sum(1,keepdims=True);u=np.floor(x*255+1e-6).astype(int);u[:,0]+=255-u.sum(1);J[v]=o;W[v]=u;print(nm[q],'arm share mean %.2f was %.2f, pieces %d'%(a_.mean(),(h/255).mean(),connected_components(G_,False)[0]),'islands',bad.sum())
print('share of points whose old-movement weights changed',(full(J,W)!=F_).any(1).mean().round(3))
J2,W2=split(J,W,c,s,side)
def enc(blob,a):
    a=np.ascontiguousarray(a);n=len(a);raw=a.tobytes();st=len(raw)//n;e=bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),n,st));assert np.asarray(mo.decode_vertex_buffer(n,st,e)).tobytes()[:len(raw)]==raw;r=[len(blob),len(e),st];blob.extend(e+b'\0'*(-len(e)%4));return r
def rewrite(buf,L,j,w,blob):
    n={k:v for k,v in L.items()}
    for k,v in L.items():
        if k=='j':n[k]=enc(blob,j)
        elif k=='w':n[k]=enc(blob,w)
        elif isinstance(v,list) and len(v) in(2,3) and isinstance(v[0],int) and v[1]>50 and k!='hid':n[k]=[len(blob)]+v[1:];blob.extend(buf[v[0]:v[0]+v[1]]+b'\0'*(-v[1]%4))
    return n
bl=bytearray();K['layers']=[rewrite(buf,L,J2[cn[q]:cn[q+1]],W2[cn[q]:cn[q+1]],bl) for q,L in enumerate(LY)];open(O+'body.bin','wb').write(bl)
f0=full(J,W);f1=full(J2,W2);f1[:,1]+=f1[:,21:].sum(1);assert (f0==f1[:,:]*np.r_[np.ones(21,int),np.zeros(4,int)]).all();print('old movements unchanged: body ok')
# ---- skin and cloth: by place
def place(p):
    ax=np.abs(p[:,0]);y=p[:,1];z=p[:,2];bk=ss(.03,-.04,z);g=bk*ss(.045,.115,ax)*ss(1.17,1.30,y)+(1-bk)*ss(.035,.125,ax)*ss(1.30,1.40,y);g*=1-ss(1.43,1.50,y)*ss(.10,.05,ax);co=(1-bk)*ss(1.33,1.39,y)*(1-.75*ss(.10,.15,ax));return g*co,g*(1-co),(p[:,0]<0).astype(int)
app=open(B+'app.js').read();SM=json.loads(re.search(r'const META=(\{.*?\}),bin=',app).group(1));sb=open(B+'skin.bin','rb').read();sp=rd(sb,SM,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;sj,sw=rd(sb,SM,'j'),rd(sb,SM,'w');sj2,sw2=split(sj,sw,*place(sp));bl=bytearray();SM2=rewrite(sb,SM,sj2,sw2,bl);open(O+'skin.bin','wb').write(bl)
z=np.load('v9/body.npz');nb=len(z['V']);print('coarse body vs skin',nb,len(sp),(z['J']==sj[:nb]).all(),np.abs(z['V']-sp[:nb]).max());zj,zw=sj2[:nb],sw2[:nb]/255.
R=json.load(open('rig.json'));c4=np.array([SCj,ACj,SCj*[-1,1,1],ACj*[-1,1,1]]);K['bones']+=['clavL','scapL','clavR','scapR'];K['c0']+=c4.round(5).tolist()
R['bones']=K['bones'];R['c0'].update(dict(zip(K['bones'][21:],c4.tolist())))
sc=P[sca&(side==0)];rb=P[has(r'\brib\b')&(P[:,0]>.02)&(P[:,1]>1.14)&(P[:,1]<1.40)&(P[:,2]<.02)];R['scap_pts']=sc[::max(1,len(sc)//400)].tolist();R['rib_pts']=rb.tolist();json.dump(R,open('v11/rig.json','w'))
MA=np.concatenate([z['MA'],np.repeat(z['MA'][1:2],4,0)]);np.savez('v11/body.npz',**{k:z[k] for k in z if k not in('J','W','MA')},J=zj,W=zw,MA=MA)
CM=json.loads(re.search(r'const CLO=(\{.*?\});\n',app,re.S).group(1));cb=open(B+'cloth.bin','rb').read();cp=rd(cb,CM,'p').copy().view('<i2').reshape(-1,4)[:,:3]*1e-4;cj,cw=rd(cb,CM,'j'),rd(cb,CM,'w');cj2,cw2=split(cj,cw,*place(cp));bl=bytearray();CM2=rewrite(cb,{k:v for k,v in CM.items() if k!='hid'},cj2,cw2,bl);h=CM['hid'];CM2['hid']=[len(bl),h[1]];bl.extend(cb[h[0]:h[0]+h[1]]);bl.extend(b'\0'*(-len(bl)%4));open(O+'cloth.bin','wb').write(bl)
r=np.load('v10/cloth_ref.npz');GW=r['GW'];ok=np.isfinite(GW).all(1);G2=np.zeros((len(GW),25));k=np.where(ok)[0];o=np.argsort(-GW[k],1)[:,:4];w=np.take_along_axis(GW[k],o,1);w/=w.sum(1,keepdims=True);q=np.floor(w*255).astype(int);q[:,0]+=255-q.sum(1);X=np.load('v9/L1_cloth.npz')['X'];print({a:r[a].shape for a in r})
# rest place of each sim point on the hanging-arm body
GR=r['GR'];a,b=split(o.astype('u1'),q.astype('u1'),*place(GR[k]));G2[k]=full(a,b)/255.;np.savez('v11/cloth_w.npz',GW=G2,GR=GR,T=r['T'])
# ---- names: more muscles can be told apart
G=K['groups'];gi={g['key']:i for i,g in enumerate(G)}
G[gi['tz']].update(zh='斜方肌上段',en='Upper trapezius')
for key,zh,en in(('tzm','斜方肌中段','Middle trapezius'),('tzl','斜方肌下段','Lower trapezius'),('inf','棘下肌與小圓肌','Infraspinatus & teres minor'),('tmj','大圓肌','Teres major'),('rho','菱形肌','Rhomboids'),('sup','棘上肌','Supraspinatus'),('lev','提肩胛肌','Levator scapulae'),('anc','肘肌','Anconeus')):gi[key]=len(G);G.append(dict(key=key,zh=zh,en=en,walk=None,squat=None))
for i,x in enumerate(K['names']):
    if not x:continue
    l=x[0].lower()
    for rx,key in((r'transverse part of \w+ trapezius','tzm'),(r'ascending part of \w+ trapezius','tzl'),(r'infraspinatus|teres minor','inf'),(r'teres major','tmj'),(r'rhomboid','rho'),(r'supraspinatus','sup'),(r'levator scapulae','lev'),(r'anconeus','anc')):
        if re.search(rx,l) and not (key=='tzl' and 'descending' in l):x[1]=(gi[key]+1)*2+('right' in l.split());
json.dump(K,open(O+'walk.json','w'),separators=(',',':'),ensure_ascii=False);json.dump(dict(skin=SM2,cloth=CM2),open('v11/meta.json','w'),separators=(',',':'))
print([x for x in K['names'] if x and x[1]>72][:20])
