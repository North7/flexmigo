# Form sheet: what the joints are doing in a movement file, in the terms a coach would use, so each movement can be held against its teaching points.
# python v30/form.py <walker folder> <move> [phase ...]      (phases 0..1; default 0 .25 .5)
import json,sys,numpy as np
D=sys.argv[1].rstrip('/')+'/';K=json.load(open(D+'walk.json'));B=K['bones'];C=np.array(K['c0']);I=B.index
def q2r(q):
    x,y,z,w=q/np.linalg.norm(q);return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
un=lambda v:v/max(np.linalg.norm(v),1e-9)
ang=lambda a,b:float(np.degrees(np.arccos(np.clip(un(a)@un(b),-1,1))))
UP=np.array([0,1.,0])
E0=ang(C[I('ulnaL')]-C[I('humL')],C[I('handL')]-C[I('ulnaL')])
PN={'L':np.array([0,0,1.]),'R':np.array([0,0,1.])}   # in a hand's own frame the palm faces +z and the fingers run along -y (v14/up14.py frame())
def sheet(mv,phases):
    J=json.load(open(D+mv+'.json'));F=J['frames'];n=len(F[0]);out=[]
    for t in phases:
        i=int(round(t*n))%n;P={b:np.array(F[I(b)][i][4:7]) for b in B if I(b)<len(F)};Rm={b:q2r(np.array(F[I(b)][i][:4])) for b in B if I(b)<len(F)}
        pt=lambda b,rest:P[b]+Rm[b]@(rest-C[I(b)])     # a point given standing, carried by a bone
        r={'t':t};tr=P['thorax']-P['pelvis'];Rp=Rm['pelvis'];Rt=Rm['thorax'];fwd=Rp@np.array([0,0,1.]);r['trunk from upright']=ang(tr,UP);r['trunk faces']=('down' if (Rt@np.array([0,0,1.]))[1]<-.5 else 'up' if (Rt@np.array([0,0,1.]))[1]>.5 else 'ahead')
        r['spine bend (chest vs pelvis)']=float(np.degrees(np.arcsin(np.clip(np.cross(Rp@UP,Rt@UP)@(Rp@np.array([1,0,0.])),-1,1))))   # + = rounded forward, - = arched back
        r['spine twist']=float(np.degrees(np.arctan2((Rp.T@Rt@np.array([0,0,1.]))[0],(Rp.T@Rt@np.array([0,0,1.]))[2])))
        r['pelvis height']=float(P['pelvis'][1]);hd=Rm['head']@np.array([0,0,1.]);r['head: face vs chest']=ang(hd,Rt@np.array([0,0,1.]))
        floor=min(min(pt('foot'+S,np.array([C[I('foot'+S)][0],0,C[I('foot'+S)][2]-.055]))[1],pt('toe'+S,np.array([C[I('toe'+S)][0],0,C[I('toe'+S)][2]+.06]))[1]) for S in 'LR');floor=min(floor,.012) if floor<.03 else 0.;r['floor at']=floor
        for S,sg in(('L',1),('R',-1)):
            hip,kn,an,ball=P['thigh'+S],P['shank'+S],P['foot'+S],P['toe'+S];th=kn-hip;sh=an-kn;ft=ball-an
            r['knee bend '+S]=ang(th,sh);thp=Rp.T@th;r['hip bend '+S]=float(np.degrees(np.arctan2(thp[2],-thp[1])));r['hip out '+S]=float(np.degrees(np.arctan2(sg*thp[0],np.hypot(thp[1],thp[2]))))
            r['thigh from level '+S]=float(np.degrees(np.arcsin(np.clip(-un(th)[1],-1,1))))    # 90 hanging straight down, 0 level
            a0=ang(C[I('foot'+S)]-C[I('shank'+S)],C[I('toe'+S)]-C[I('foot'+S)]);r['ankle bend '+S]=ang(sh,ft)-a0    # + = shin towards toes (dorsiflexion), from the standing angle
            heel=pt('foot'+S,np.array([C[I('foot'+S)][0],0,C[I('foot'+S)][2]-.055]));bl=pt('toe'+S,np.array([C[I('toe'+S)][0],0,C[I('toe'+S)][2]]));tip=pt('toe'+S,np.array([C[I('toe'+S)][0],0,C[I('toe'+S)][2]+.07]))
            r['heel up '+S]=float(heel[1]-floor);r['ball up '+S]=float(bl[1]-floor);ff=Rm['foot'+S]@np.array([0,0,1.]);r['foot turn-out '+S]=float(np.degrees(np.arctan2(sg*(ff@(Rp@np.array([1,0,0.]))),ff@fwd))) if abs(ff[1])<.8 else float('nan')
            fh=un(ff*[1,0,1]);r['knee ahead of toes '+S]=float((kn-tip)@fh);r['knee ahead of ankle '+S]=float((kn-an)@fh);r['knee in/out of foot line '+S]=float(sg*np.cross(fh,(kn-an)*[1,0,1])[1])   # + = knee inside the line of the foot
            sho,el,wr=P['hum'+S],P['ulna'+S],P['hand'+S];ua=el-sho;fa=wr-el;r['elbow bend '+S]=ang(ua,fa)-E0;uat=Rt.T@ua;r['arm lift '+S]=ang(uat,np.array([0,-1.,0]));r['arm plane '+S]=float(np.degrees(np.arctan2(uat[2],sg*uat[0])))   # 90 = straight ahead, 0 = out to the side, -90 = behind
            hdir=Rm['hand'+S]@np.array([0,-1.,0]);r['wrist bend '+S]=ang(fa,hdir);r['palm faces '+S]=(lambda n:'down' if n[1]<-.6 else 'up' if n[1]>.6 else 'in' if sg*n[0]<-.6 else 'out' if sg*n[0]>.6 else 'ahead' if n@fwd>0 else 'back')(Rm['hand'+S]@PN[S]);r['hand height '+S]=float(wr[1]-floor);r['forearm from upright '+S]=ang(fa,UP) if fa[1]>0 else ang(-fa,UP)
            r['elbow from side '+S]=ang(uat*[1,0,1],np.array([sg,0,0.])) if np.hypot(uat[0],uat[2])>.2*np.linalg.norm(uat) else float('nan')
        sw=np.linalg.norm(C[I('humL')]-C[I('humR')]);hw=np.linalg.norm(C[I('thighL')]-C[I('thighR')]);leg=np.linalg.norm(C[I('thighL')]-C[I('shankL')])+np.linalg.norm(C[I('shankL')]-C[I('footL')])
        d=P['footL']-P['footR'];r['feet apart (x hip width)']=float(np.linalg.norm(d*[1,0,1])/hw);r['feet apart (x leg length)']=float(np.linalg.norm(d*[1,0,1])/leg);r['hands apart (x shoulder width)']=float(np.linalg.norm(P['handL']-P['handR'])/sw)
        r['hands to feet (x body)']=float(np.linalg.norm(((P['handL']+P['handR'])/2-(P['toeL']+P['toeR'])/2)*[1,0,1])/1.75)
        r['wrist under shoulder (ahead +)']=float(((P['handL']-P['humL'])*[1,0,1])@un((Rt@UP)*[1,0,1])) if abs((Rt@UP)[1])<.9 else float(((P['handL']-P['humL']))@fwd)
        mid=((P['footL']+P['toeL'])/2+(P['footR']+P['toeR'])/2)/2;shj=(P['humL']+P['humR'])/2;hipj=(P['thighL']+P['thighR'])/2;knj=(P['shankL']+P['shankR'])/2
        r['hip joint above knee joint']=float(hipj[1]-knj[1]);r['shoulders ahead of mid-foot']=float((shj-mid)@fwd if abs(fwd[1])<.7 else shj[2]-mid[2]);r['shoulder height']=float(shj[1]-floor);r['hip height']=float(hipj[1]-floor)
        r['hands ahead of shoulders']=float((((P['handL']+P['handR'])/2)-shj)[2]);r['hands above shoulders']=float((((P['handL']+P['handR'])/2)-shj)[1]);r['hands ahead of hips']=float((((P['handL']+P['handR'])/2)-hipj)[2])
        if J.get('bar'):
            by,bz=J['bar'][i][:2];r['bar height']=float(by-floor);r['bar ahead of mid-foot']=float(bz-mid[2]);r['bar ahead of shoulders']=float(bz-shj[2]);r['bar above shoulders']=float(by-shj[1]);r['bar ahead of knees']=float(bz-knj[2]);r['bar above hips']=float(by-hipj[1])
        out.append(r)
    return out
if __name__=='__main__':
    ph=[float(x) for x in sys.argv[3:]] or [0,.25,.5];S=sheet(sys.argv[2],ph);print(sys.argv[2],' '*14,'  '.join('t=%.2f'%s['t'] for s in S))
    for k in S[0]:
        if k=='t':continue
        v=[s[k] for s in S];f=(lambda x:'%7s'%x) if isinstance(v[0],str) else (lambda x:'%7.0f'%(x*1e3)+'mm' if any(w in k for w in(' up ','height','ahead','in/out','under','floor at','above')) else '%7.2f'%x if '(x ' in k else '%7.0f°'%x)
        if isinstance(v[0],str):f=lambda x:'%7s'%x
        print('  %-34s'%k,' '.join(f(x) for x in v))
