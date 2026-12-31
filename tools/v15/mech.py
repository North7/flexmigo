# what each muscle has to do to hold and move this body: joint loads from weight and floor, shared out over the muscles
import json,pickle,sys,re,numpy as np
from scipy.optimize import minimize
BAD=[]
from scipy.spatial.transform import Rotation as Ro
K=json.load(open('v15/before/walk.json'));C=np.array(K['c0'],float);BN=K['bones'];ix={b:i for i,b in enumerate(BN)};nb=len(BN);MASS=75.;G=np.array([0,-9.81,0])
ST=pickle.load(open('v15/strands.pkl','rb'))
PA={}
for s in'LR':
    PA.update({'thigh'+s:'pelvis','shank'+s:'thigh'+s,'pat'+s:'thigh'+s,'foot'+s:'shank'+s,'toe'+s:'foot'+s,'clav'+s:'thorax','scap'+s:'clav'+s,'hum'+s:'scap'+s,'ulna'+s:'hum'+s,'rad'+s:'ulna'+s,'hand'+s:'rad'+s})
PA.update(thorax='pelvis',head='thorax')
def sub(b):
    o=[b];[o.extend(sub(c)) for c in PA if PA[c]==b];return o
SUB={b:np.array([ix[x] for x in sub(b)]) for b in PA}
# share of body weight and where its middle sits, body at rest (de Leva 1996)
SEG=[('head',.0694,[0,1.60,.01]),('thorax',.2902,[0,1.27,-.02]),('pelvis',.1444,[0,.96,.005])]
c_=lambda b,s:C[ix[b+s]]
for s in'LR':
    SEG+=[('thigh'+s,.1416,c_('thigh',s)*.59+c_('shank',s)*.41),('shank'+s,.0433,c_('shank',s)*.554+c_('foot',s)*.446),('foot'+s,.0137,c_('foot',s)*.5+c_('toe',s)*.5),
          ('hum'+s,.0271,c_('hum',s)*.42+c_('ulna',s)*.58),('ulna'+s,.0162,c_('ulna',s)*.54+c_('hand',s)*.46),('hand'+s,.0061,c_('hand',s)+(c_('hand',s)-c_('ulna',s))*.28)]
SB=np.array([ix[a] for a,_,_ in SEG]);SM=np.array([b for _,b,_ in SEG])*MASS;SP=np.array([c for _,_,c in SEG])
print('mass',SM.sum())
def fmax(r):       # published leg strengths (gait2392, CC BY 3.0) where that model has the muscle, else size of the muscle in our own body
    return r['pcsa']*SIG
def prep():
    g=open('../osim/models/g2392.osim').read();lit={n:float(re.search(r'<max_isometric_force>([\d.]+)',b)[1]) for n,b in re.findall(r'<Millard2012EquilibriumMuscle name="(\w+)_r">(.*?)</Millard2012EquilibriumMuscle>',g,re.S)}
    global MAPN;M=MAPN={'gluteus maximus':'glut_max','gluteus medius':'glut_med','gluteus minimus':'glut_min','tensor fasciae latae':'tfl','piriformis':'peri','quadratus femoris':'quad_fem','iliacus':'iliacus','psoas major':'psoas','sartorius':'sar','rectus femoris':'rect_fem','vastus lateralis':'vas_lat','vastus intermedius':'vas_int','vastus medialis':'vas_med','Long head of biceps femoris':'bifemlh','Short head of biceps femoris':'bifemsh','semitendinosus':'semiten','semimembranosus':'semimem','adductor longus':'add_long','adductor brevis':'add_brev','adductor magnus':'add_mag','gracilis':'grac','pectineus':'pect','Lateral head of gastrocnemius':'lat_gas','Medial head of gastrocnemius':'med_gas','soleus':'soleus','tibialis anterior':'tib_ant','extensor digitorum longus':'ext_dig','extensor hallucis longus':'ext_hal','fibularis tertius':'per_tert','fibularis longus':'per_long','fibularis brevis':'per_brev','tibialis posterior':'tib_post','flexor digitorum longus':'flex_dig','flexor hallucis longus':'flex_hal'}
    for r in ST:
        same=[z for z in ST if z['name']==r['name'] and z['side']==r['side']];r['pcsa']=sum(z['vol'] for z in same)*1e6/(np.mean([z['L'] for z in same])*100*r['lf'])
    q=[(sum(v for k,v in lit.items() if re.fullmatch(M[r['name']]+r'\d?',k)),r['pcsa'],r['name']) for r in ST if r['side']=='L' and r['c']==0 and r['name'] in M];sig=np.sum([a for a,_,_ in q])/np.sum([b for _,b,_ in q])
    for r in ST:
        n=sum(z['name']==r['name'] and z['side']==r['side'] for z in ST);f=sum(v for k,v in lit.items() if re.fullmatch(M.get(r['name'],'-')+r'\d?',k));r['lit']=f>0;r['F']=(f or r['pcsa']*45)/n
    for side in 'LR':          # trunk: same published model gives one strength for the whole back muscle and one for each oblique
        for names,F in ((('iliocostalis lumborum','longissimus thoracis','multifidus lumborum'),2500.),(('external oblique',),900.),(('internal oblique',),900.)):
            z=[r for r in ST if r['side']==side and r['name'] in names];t=sum(r['vol'] for r in z)
            for r in z:r['F']=F*r['vol']/t
    # arm and shoulder: Saul 2015 table 3; shoulder blade: Seth 2019 table 1 (published peak forces, N)
    U={'Clavicular part of deltoid':1218.9,'Acromial part of deltoid':1103.5,'Spinal part of deltoid':201.6,'supraspinatus':499.2,'infraspinatus muscle':1075.8,'subscapularis':1306.9,'teres minor':269.5,'teres major':144.,'Clavicular part of pectoralis major':444.3,'Sternocostal part of pectoralis major':658.3,'Abdominal part of pectoralis major':498.1,'latissimus dorsi':797.,'coracobrachialis':208.2,'Long head of triceps brachii':771.8,'Lateral head of triceps brachii':717.5,'Medial head of triceps brachii':717.5,'anconeus':283.2,'supinator':379.6,'Long head of biceps brachii':525.1,'Short head of biceps brachii':316.8,'brachialis':1177.4,'brachioradialis':276.,'Humeral head of pronator teres':557.2,'pronator quadratus':284.7,'extensor carpi radialis longus':337.3,'extensor carpi radialis brevis':252.5,'extensor carpi ulnaris':192.9,'flexor carpi radialis':407.9,'Humeral head of flexor carpi ulnaris':479.8,'palmaris longus':101.,'Descending part of trapezius':1244.6,'Transverse part of trapezius':470.4,'Ascending part of trapezius':414.4,'serratus anterior':1325.8,'rhomboid major':407.4,'rhomboid minor':200.2,'levator scapulae':280.}
    seen=set()
    for r in ST:
        n=sum(z['name']==r['name'] and z['side']==r['side'] for z in ST);k=r['name'].replace('S ','') if r['name'].startswith('S ') else r['name'];k=k.replace(' of S ',' of ')
        if k in U:r['F']=U[k]/n;seen.add(k)
    print('not matched',set(U)-seen)
    return sig,q
sig,q=prep();print('strength per cm2, ours vs published legs: %.0f N'%sig)
TB=json.load(open('../osim/tab.json'))
for r in ST:
    k=[x for x in TB if r['name'] in MAPN and re.fullmatch(MAPN[r['name']]+r'\d?',x)];r['tb']=None
    if k:r['tb']={j:(np.array([t[0] for t in TB[k[0]][j]]),np.mean([[t[1] for t in TB[x][j]] for x in k],0),np.mean([[t[2]-TB[x]['L0'] for t in TB[x][j]] for x in k],0)) for j in('knee_angle','ankle_angle','subtalar_angle')};r['ln0']=np.mean([TB[x]['ln0'] for x in k]);r['lopt']=np.mean([TB[x]['lopt'] for x in k])
def bend(M,s):      # knee, ankle, inside tilt of the foot, in the published model's own signs (straight knee 0, bent negative; toes up positive; sole inwards positive)
    R=lambda b:Ro.from_matrix(M[ix[b+s],:,:3]);k=-np.degrees((R('thigh').inv()*R('shank')).as_rotvec()[0]);r=np.degrees((R('shank').inv()*R('foot')).as_rotvec());return dict(knee_angle=np.clip(k,-120,10),ankle_angle=np.clip(-r[0],-45,40),subtalar_angle=np.clip(r@INV[s],-20,20))
INV={'R':np.array([.121,.605,.787]),'L':-np.array([-.121,.605,.787])}
def mats(fr):       # rest place -> place in this frame, 3x4 for every bone
    R=Ro.from_quat(fr[:,:4]).as_matrix();return np.concatenate([R,(fr[:,4:7]-np.einsum('bij,bj->bi',R,C))[:,:,None]],2)
H=np.array([np.pad(r['H'],((0,16-len(r['H'])),(0,0),(0,0)),'edge') for r in ST]);L0=np.array([np.linalg.norm(np.diff(h[:,:,:3].sum(1),axis=0),axis=1).sum() for h in H]);FM=np.array([r['F'] for r in ST]);LF=np.array([r['lf'] for r in ST])
def full(Q):        # older movements carry no collar bone or shoulder blade: they ride on the chest, as in the page
    Q=np.asarray(Q,float)
    if len(Q)==nb:return Q
    t=Q[1];R=Ro.from_quat(t[:,:4]);return np.concatenate([Q]+[np.c_[t[:,:4],R.apply(C[b]-C[1])+t[:,4:7]][None] for b in range(len(Q),nb)])
path=lambda M:np.einsum('bij,snbj->sni',M,H)
length=lambda M:np.linalg.norm(np.diff(path(M),axis=1),axis=2).sum(1)
def turn(M,b,p,ax,h):           # everything beyond joint b turned about p
    r=Ro.from_rotvec(ax*h).as_matrix();N=M.copy();k=SUB[b];N[k,:,:3]=r@M[k,:,:3];N[k,:,3]=(M[k,:,3]-p)@r.T+p;return N
def knee_tab(Q):                # where the knee cap sits on the thigh for each bend of the knee
    o={}
    for s in'LR':
        t,k,p=(Ro.from_quat(Q[ix[b+s],:,:4]) for b in('thigh','shank','pat'));a=np.degrees((t.inv()*k).as_rotvec()[:,0]);rv=(t.inv()*p).as_rotvec();ps=t.inv().apply(Q[ix['pat'+s],:,4:7]-Q[ix['thigh'+s],:,4:7]);g_=np.linspace(a.min()-3,a.max()+3,200);o[s]=(g_,np.array([np.polyval(np.polyfit(a,y,4),g_) for y in np.c_[rv,ps].T]).T)
    return o
def solve(Q,T,n=30,pw=2,floor=('footL','footR'),amin=.01,cone=.5,tab=None,ext=None):
    f=Q.shape[1];P0=np.array([Ro.from_quat(Q[b,:,:4]).apply(x-C[b])+Q[b,:,4:7] for b,x in zip(SB,SP)]);W=2j*np.pi*np.arange(f//2+1)/T;F_=np.fft.rfft(P0,axis=1);F_[:,9:]=0;acc=np.fft.irfft(F_*(W**2)[None,:,None],f,1)
    Y0=None;st=np.arange(n)*f//n;A_=[];info=[]
    for k in st:
        M=mats(Q[:,k]);w=SM[:,None]*(G-acc[:,k]);x=P0[:,k];TF=-w.sum(0);J=lambda b:Q[ix[b],k,4:7];Rb=lambda b:M[ix[b],:,:3]
        xs=[(x[i],w[i],SB[i]) for i in range(len(SB))];free=[]
        if floor:
            m0=np.cross(x,w).sum(0);z=-(m0[0]-0)/TF[1]*-1;cz=(-m0[0])/(-TF[1])       # floor push line: fore-aft place that balances everything
            # sum x cross w + c cross TF = 0 about x axis: c_z = m0x / TFy  (c_y=0)
            cz=m0[0]/TF[1]
            for b in floor:
                c=np.array([.6*J(b)[0]+.4*J(b.replace('foot','toe'))[0],0,cz]);xs.append((c,TF/len(floor),ix[b]));free.append((b,np.array([1.,0,0]),TF/len(floor)))
            info.append(cz-np.mean([J(b)[2] for b in floor]))
        rows=[]
        for s in'LR':
            Rt=Rb('thigh'+s);e=np.eye(3);kx=Rt@e[0];rows+=[('thigh'+s,a) for a in e]+[('shank'+s,kx),('foot'+s,Rb('shank'+s)@e[0]),('foot'+s,Rb('foot'+s)@INV[s])]
            r0=np.cross(c_('ulna',s)-c_('hum',s),c_('hand',s)-c_('ulna',s));rows+=[('hum'+s,a) for a in e]+[('ulna'+s,Rb('hum'+s)@(r0/np.linalg.norm(r0))),('rad'+s,(lambda v:v/np.linalg.norm(v))(J('hand'+s)-J('rad'+s))),('hand'+s,Rb('hand'+s)@e[0]),('hand'+s,Rb('hand'+s)@e[2])]+[('clav'+s,a) for a in e]+[('scap'+s,a) for a in e]
        rows+=[('thorax',a) for a in np.eye(3)]+[('head',a) for a in np.eye(3)]
        L=length(M);ln=1+(L-L0)/(LF*L0);Mh=M.copy();bd={s:bend(M,s) for s in'LR'}
        for s in'LR':
            for q_ in('shank','pat','foot','toe'):Mh[ix[q_+s]]=M[ix['thigh'+s]]
        Lh=length(Mh)
        for i,r in enumerate(ST):
            if r['tb']:ln[i]=r['ln0']+((Lh[i]-L0[i])+sum(np.interp(bd[r['side']][j],t[0],t[2]) for j,t in r['tb'].items()))/r['lopt']
        cap=FM*np.maximum(np.exp(-(ln-1)**2/.45),.3);pas=FM*np.where([bool(r['tb']) for r in ST],np.minimum((np.exp(np.maximum(ln-1,0)*4/.6)-1)/(np.e**4-1),[.35 if r['g'] in('vl','vi','vm','sol','ta','ext','fib','fbr','tp','bfs') else .06 for r in ST]),0);h=2e-3;Arm=[];need=[]
        def dl(b,p,a):
            o=[]
            for sg in(1,-1):
                N=turn(M,b,p,a,sg*h)
                if b.startswith('shank') and tab:         # the knee cap follows the shin
                    s=b[-1];t=Ro.from_matrix(Rb('thigh'+s));an=np.degrees((t.inv()*Ro.from_matrix(N[ix[b],:,:3])).as_rotvec()[0]);ta=tab[s];v=np.array([np.interp(an,ta[0],ta[1][:,i]) for i in range(6)]);v0=np.array([np.interp(np.degrees((t.inv()*Ro.from_matrix(Rb(b))).as_rotvec()[0]),ta[0],ta[1][:,i]) for i in range(6)])
                    R=(t*Ro.from_rotvec(v[:3])).as_matrix();c=t.apply(v[3:])+J('thigh'+s);N[ix['pat'+s]]=np.c_[R,c-R@C[ix['pat'+s]]]
                o.append(length(N))
            return (o[0]-o[1])/(2*h)
        for b,a in rows:
            p=J(b);ar=-dl(b,p,a);nth=sum(z[0]==b for z in rows[:len(Arm)])
            if b[:5]=='shank' or b[:4]=='foot':
                j='knee_angle' if b[0]=='s' else('ankle_angle','subtalar_angle')[nth]
                for i,r in enumerate(ST):
                    if r['tb'] and r['side']==b[-1]:ar[i]=np.interp(bd[b[-1]][j],r['tb'][j][0],r['tb'][j][1])*(1 if j[0]=='s' else -1)
            Arm.append(ar);kk=set(SUB[b]);need.append(-sum(np.cross(x_-p,w_)@a for x_,w_,bb in xs if bb in kk))
        A=np.array(Arm)*cap;b_=np.array(need)-np.array(Arm)@pas;nr=len(rows);nm=len(ST);X=[];lo=[];hi=[];wt=[]
        for b,ax,Fo in free:         # sideways place of the push under each foot: up to 2 cm either way
            X.append([np.cross(ax*.02,Fo)@a if ix[b] in set(SUB[r]) else 0 for r,a in rows]);lo.append(-1);hi.append(1);wt.append(.05)
        for s in'LR':                # shoulder blade rests on the ribs: push only, two spots on its inner edge
            ks=ix['scap'+s];cen=(M[1]@np.r_[0,1.3,0,1]);sg=1 if s=='L' else -1
            for q_ in([.075*sg,1.40,-.075],[.085*sg,1.27,-.085]):
                pt=M[ks]@np.r_[q_,1];nrm=pt-cen;nrm-=Rb('thorax')[:,1]*(nrm@Rb('thorax')[:,1]);nrm/=np.linalg.norm(nrm);X.append([300*np.cross(pt-J(r),nrm)@a if ks in set(SUB[r]) and r!='thorax' else 0 for r,a in rows]);lo.append(0);hi.append(4);wt.append(.02)
        X=np.array(X).T
        # joint slack: ligaments and what we cannot know; dear
        sl=np.eye(nr)*20;nx=X.shape[1];E=np.c_[A,X,sl];rh=b_
        # ball of the upper arm must be pressed into its socket: sideways part no more than cone x inward part
        C_=[];sl2=[]
        if cone:
            for s in'LR':
                sg=1 if s=='L' else -1;gl=Rb('scap'+s)@(lambda v:v/np.linalg.norm(v))(np.array([sg*.80,.05,.55]));u=np.cross(gl,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(gl,u);h2=1e-3
                D=[]
                for a in(gl,u,v):
                    o=[]
                    for q_ in(1,-1):
                        N=M.copy();N[SUB['hum'+s],:,3]+=a*h2*q_;o.append(length(N))
                    D.append(-(o[0]-o[1])/(2*h2)*cap)
                wb=sum(w_ for x_,w_,bb in xs if bb in set(SUB['hum'+s]));
                for t in range(8):
                    d=np.cos(t*np.pi/4)*D[1]+np.sin(t*np.pi/4)*D[2]+cone*D[0];d0=(np.cos(t*np.pi/4)*u+np.sin(t*np.pi/4)*v+cone*gl)@wb;C_.append((d/100,-d0/100))     # d.a + d0 <= 0
        nc=len(C_);nt=nm+nx+nr;R_=np.zeros((nr+nc,nt+nc));R_[:nr,:nt]=E;r_=np.r_[rh,[c[1] for c in C_]]
        for i,(d,_) in enumerate(C_):R_[nr+i,:nm]=d;R_[nr+i,nt+i]=1
        NK=np.array([sum(z['name']==r['name'] and z['side']==r['side'] for z in ST) for r in ST]);w1=np.ones(nm);tw=np.r_[np.full(nm,1.),wt,np.full(nr,6.),np.full(nc,1e-3)]
        for it in range(1 if pw==2 else 6):
            tw[:nm]=w1/np.sqrt(NK)
            # least effort sharing, solved through its dual: one price per joint axis, smooth and small
            Z=np.r_[E,np.c_[np.array([c[0] for c in C_])*1.,np.zeros((nc,nx+nr))]] if nc else E;bb=np.r_[rh,[c[1] for c in C_]] if nc else rh;lo_=np.r_[np.full(nm,amin),lo,np.full(nr,-9)];hi_=np.r_[np.ones(nm),hi,np.full(nr,9)];q2=tw[:nt]**2
            def dual(y):
                v=np.clip(y@Z/q2,lo_,hi_);r0=bb-Z@v;return -(.5*(q2*v*v).sum()+y@r0),-r0
            y0=Y0 if Y0 is not None and len(Y0)==len(bb) else np.zeros(len(bb))
            o_=minimize(dual,y0,jac=True,method='L-BFGS-B',bounds=[(None,None)]*nr+[(None,0)]*nc,options=dict(maxiter=6000,maxfun=9000,ftol=1e-13,gtol=1e-4,maxcor=40));Y0=o_.x;s_=np.clip(o_.x@Z/q2,lo_,hi_);r0=bb-Z@s_;BAD.append(max(abs(r0[:nr]).max(),(np.maximum(-r0[nr:],0).max() if nc else 0)))
            w1=np.sqrt(np.maximum(s_[:nm],.02)/.2)
        A_.append(s_[:nm]);info.append((np.array(need),s_[nm+nx:nm+nx+nr]*20,np.array(Arm),ln,cap))
    nd=[i for i in info if isinstance(i,tuple)];cp=[i for i in info if not isinstance(i,tuple)]
    return np.array(A_),dict(rows=[r for r,_ in rows],need=np.array([i[0] for i in nd]),slack=np.array([i[1] for i in nd]),arm=np.array([i[2] for i in nd]),ln=np.array([i[3] for i in nd]),cap=np.array([i[4] for i in nd]),cop=np.array(cp),st=st)
def group(A):          # one number per page group, by strength
    o={}
    for g in dict.fromkeys(r['g'] for r in ST):
        i=[k for k,r in enumerate(ST) if r['g']==g and r['side']=='L'];o[g]=(A[:,i]*FM[i]).sum(1)/FM[i].sum()
    return o
if __name__=='__main__':
    import time;Q=np.array(json.load(open('v15/before/squat.json'))['frames'],float);Q=full(Q);tab=knee_tab(Q);t=time.time();A,I=solve(Q,3.6,n=12,tab=tab);print('%.1f s'%(time.time()-t))
    r=I['rows'];print('cop ahead of ankle',I['cop'].round(3)[::3])
    for i,n in enumerate(r):
        if not n.endswith('R'):print('%-7s need %s  slack %.1f'%(n,I['need'][::2,i].round(0),abs(I['slack'][:,i]).max()))
    z=np.load('../osim/g2392_dyn.npz');mu=[str(x)[:-2] for x in z['mus']]
    print('moment arms cm, start/deep: ours | gait2392')
    for nm,g,j,gj,sg in(('vastus lateralis','vas_lat','shankL',3,1),('rectus femoris','rect_fem','shankL',3,1),('semimembranosus','semimem','shankL',3,1),('gluteus maximus','glut_max2','thighL',0,-1),('Long head of biceps femoris','bifemlh','thighL',0,-1),('semimembranosus','semimem','thighL',0,-1),('adductor magnus','add_mag2','thighL',0,-1),('rectus femoris','rect_fem','thighL',0,-1),('soleus','soleus','footL',4,-1),('tibialis anterior','tib_ant','footL',4,-1),('Medial head of gastrocnemius','med_gas','footL',4,-1)):
        k=[i for i,q_ in enumerate(ST) if q_['name']==nm and q_['side']=='L'];a=I['arm'][:,r.index(j)][:,k].mean(1)*100;b=z['arm'][:,gj,mu.index(g)]*100;print('  %-30s %s | %s'%(nm+' '+j[:-1],a[[0,2,6]].round(1),b[[0,12,28]].round(1)))
    o=group(A);print({k:(round(v.min()*100),round(v.max()*100)) for k,v in o.items()})

    o=group(A);W=json.load(open('v15/before/walk.json'));me={g['key']:g['squat'].get('m') for g in W['groups'] if g.get('squat')};B_=json.load(open(sys.argv[1]))['exercises']['bodyweight_squat'] if len(sys.argv)>1 else {}
    print('peak at',{k:int(I['st'][v.argmax()]) for k,v in o.items() if v.max()>.15})
    for j,l_ in (('thighL',0),('thighL',1),('thighL',2),('clavL',0),('clavL',2),('thorax',0),('footL',0)):
        i=r.index(j)+l_;
        for k in (0,6):
            m=I['arm'][k,i]*I['cap'][k]*A[k];o_=np.argsort(-abs(m));print(j,l_,'t',k,'need',I['need'][k,i].round(0),'slack',I['slack'][k,i].round(0),[(ST[q_]['name'][:16]+str(ST[q_]['c'])+ST[q_]['side'],round(I['arm'][k,i,q_]*100,1),round(float(m[q_]),1),round(float(A[k,q_]),2)) for q_ in o_[:8]])
    print('shoulder slack',I['slack'][:,r.index('humL')].round(0),'arms',{q_['name'][:14]+str(q_['c']):I['arm'][6,r.index('humL'),i].round(3) for i,q_ in enumerate(ST) if q_['side']=='L' and q_['g'] in('da','dm','cb','bb','pecu')})
