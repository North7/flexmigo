# joint loads (inverse dynamics with estimated floor force) + capacity and moment arms of every right leg muscle
import opensim as o,numpy as np,sys
o.Logger.setLevelString('off');name=sys.argv[1];raj=name=='raj';K=np.load(name+'_kin.npz');fn=[str(x) for x in K['names']];X,U,Ud=K['X'],K['U'],K['Ud'];N=len(X)
def mk(off):
    m=o.Model(name+'_scaled.osim')
    if off:
        for i in range(m.getForceSet().getSize()):m.getForceSet().get(i).set_appliesForce(False)
    return m,m.initSystem()
D,sd=mk(True);M,sm=mk(False);nv=lambda p:np.array([p.get(i) for i in range(3)])
def pose(m,s,x,u):
    cs=m.getCoordinateSet()
    for n,v in zip(fn,x):cs.get(n).setValue(s,float(v),False)
    m.assemble(s)
    for n,v in zip(fn,u):
        cs.get(n).setSpeedValue(s,float(v))
        if n.startswith('knee') and raj:cs.get(n+'_beta').setSpeedValue(s,float(v))
NU=sd.getNU();ix={}
for c in D.getCoordinateSet():
    for d in D.getCoordinateSet():d.setSpeedValue(sd,0.)
    c.setSpeedValue(sd,1.);u=sd.getU();ix[c.getName()]=[i for i in range(NU) if abs(u.get(i)-1)<1e-9][0]
ids=o.InverseDynamicsSolver(D);leg=['hip_flexion_r','hip_adduction_r','hip_rotation_r','knee_angle_r','ankle_angle_r']
mus=[o.Millard2012EquilibriumMuscle.safeDownCast(u) for u in M.getMuscles() if u.getName().endswith('_r') and not u.getName().startswith(('ercspn','intobl','extobl'))]
arms=[b for b in D.getBodySet() if b.getName().split('_')[0] in('humerus','ulna','radius','hand')];mg=9.80665;shift=[] if raj else np.load('arm.npy')
foot=lambda s,q:(nv(D.getBodySet().get('talus_'+q).getPositionInGround(s)),nv(D.getBodySet().get('toes_'+q).getPositionInGround(s)))
out={k:[] for k in('tau','cap','pas','arm','cop','F','fl','resid')}
J_=int(sys.argv[2]);KS=list(range(J_,N,4))
for k in KS:
    pose(D,sd,X[k],U[k]);D.realizeVelocity(sd);ud=o.Vector(NU,0.)
    for n,v in zip(fn,Ud[k]):
        ud.set(ix[n],float(v))
        if n.startswith('knee') and raj:ud.set(ix[n+'_beta'],float(v))
    r=ids.solve(sd,ud);t0=np.array([r.get(i) for i in range(NU)])
    F=t0[[ix['pelvis_tx'],ix['pelvis_ty'],ix['pelvis_tz']]]
    a,b=foot(sd,'r');p0=np.array([a[0],0,.6*a[2]+.4*b[2]]);l=foot(sd,'l');pl=np.array([l[0][0],0,.6*l[0][2]+.4*l[1][2]])
    body={'r':D.getBodySet().get('calcn_r'),'l':D.getBodySet().get('calcn_l')};g=D.getGround()
    loc={q:g.findStationLocationInAnotherFrame(sd,o.Vec3(*map(float,p)),body[q]) for q,p in(('r',p0),('l',pl))}
    loc2={q:g.findStationLocationInAnotherFrame(sd,o.Vec3(float(p[0]+.1),0,float(p[2])),body[q]) for q,p in(('r',p0),('l',pl))}
    if raj:                                    # how far ahead the arms sit, compared with hanging down
        w=[(bb.getMass(),nv(bb.findStationLocationInGround(sd,bb.getMassCenter()))[0]) for bb in arms];x1=X[k].copy()
        for n in fn:
            if n.startswith(('arm_','elbow')):x1[fn.index(n)]=0
        pose(D,sd,x1,U[k]*0);D.realizePosition(sd);w0=[bb.getMass()*nv(bb.findStationLocationInGround(sd,bb.getMassCenter()))[0] for bb in arms]
        shift.append(sum(q*x for q,x in w)-sum(w0));pose(D,sd,X[k],U[k]);D.realizeVelocity(sd)
    dof=['pelvis_tilt','pelvis_list','pelvis_rotation']+leg;h=1e-5
    def Jt(l):
        J=np.zeros((len(dof),3,2))
        for i,n in enumerate(dof):
            for sg in(1,-1):
                x=X[k].copy();x[fn.index(n)]+=sg*h;pose(D,sd,x,U[k]);D.realizePosition(sd)
                for e,q in enumerate('rl'):J[i,:,e]+=sg*nv(body[q].findStationLocationInGround(sd,l[q]))/(2*h)
        return J
    f=np.array([F[0]/2,F[1]/2,0]);J0,J1=Jt(loc),Jt(loc2);G=lambda J:(J[:,:,0]+J[:,:,1])@f
    need=t0[ix['pelvis_tilt']]+(0 if raj else mg*shift[k])      # forward arms tip the trunk ahead
    g0,g1=G(J0)[0],G(J1)[0];c=(need-g0)/(g1-g0);Jr=(J0+c*(J1-J0))[:,:,0]
    t=np.array([t0[ix[n]]+(t0[ix[n+'_beta']] if raj and n.startswith('knee') else 0) for n in leg])-Jr[3:]@f
    out['tau'].append(t);out['cop'].append(.1*c);out['F'].append(F);out['resid'].append((np.array([t0[ix[n]] for n in dof[1:3]])-G(J0+c*(J1-J0))[1:3]))
    pose(M,sm,X[k],U[k]);M.realizeDynamics(sm);cc=[M.getCoordinateSet().get(n) for n in leg]
    out['cap'].append([u.getMaxIsometricForce()*u.getActiveForceLengthMultiplier(sm)*u.getForceVelocityMultiplier(sm)*u.getCosPennationAngle(sm) for u in mus])
    out['pas'].append([u.getPassiveFiberForceAlongTendon(sm) for u in mus]);out['fl'].append([u.getNormalizedFiberLength(sm) for u in mus])
    out['arm'].append([[u.computeMomentArm(sm,c_) for u in mus] for c_ in cc])
np.savez(name+'_dyn%d.npz'%J_,ks=KS,shift=np.array(shift) if raj else [],mus=[u.getName() for u in mus],fmax=[u.getMaxIsometricForce() for u in mus],leg=leg,bw=D.getTotalMass(sd)*mg,**{k:np.array(v) for k,v in out.items()})
