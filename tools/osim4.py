# independent check: OpenSim's own InverseDynamics and StaticOptimization on the same motion and floor force
import opensim as o,numpy as np,sys
import os;P0=os.getcwd()+'/';o.Logger.setLevelString('error');name=sys.argv[1];raj=name=='raj';K=np.load(name+'_kin.npz');D=np.load(name+'_dyn.npz');fn=[str(x) for x in K['names']];n=60;T=3.6
m=o.Model(name+'_scaled.osim');s=m.initSystem();cs=m.getCoordinateSet();nv=lambda p:np.array([p.get(i) for i in range(3)])
idx=np.arange(-6,n+7);tm=(idx+6)*T/n
names=[c.getName() for c in cs];Q=np.zeros((n,len(names)));G=np.zeros((n,18))
for k in range(n):
    for a,v in zip(fn,K['X'][k]):cs.get(a).setValue(s,float(v),False)
    m.assemble(s);m.realizePosition(s);Q[k]=[c.getValue(s) for c in cs]
    for e,q in enumerate('rl'):
        a=nv(m.getBodySet().get('talus_'+q).getPositionInGround(s));b=nv(m.getBodySet().get('toes_'+q).getPositionInGround(s));F=D['F'][k]
        G[k,9*e:9*e+9]=[F[0]/2,F[1]/2,0,a[0]+D['cop'][k],0,.6*a[2]+.4*b[2],0,0,0]
def sto(p,cols,A):
    A=A[idx%n];open(p,'w').write(p+'\nversion=1\nnRows=%d\nnColumns=%d\ninDegrees=no\nendheader\n'%(len(A),len(cols)+1)+'\t'.join(['time']+cols)+'\n'+'\n'.join('\t'.join('%.8f'%x for x in[t,*r]) for t,r in zip(tm,A))+'\n')
sto(P0+'off/%s_q.sto'%name,names,Q);gc=['%s_%s%s'%(q,k,a) for q in'rl' for k in('v','p','m') for a in'xyz'];sto(P0+'off/%s_grf.sto'%name,gc,G)
E=o.ExternalLoads();E.setDataFileName(P0+'off/%s_grf.sto'%name)
for q in'rl':
    f=o.ExternalForce();f.setName('foot_'+q);f.set_applied_to_body('calcn_'+q);f.set_force_expressed_in_body('ground');f.set_point_expressed_in_body('ground');f.set_force_identifier(q+'_v');f.set_point_identifier(q+'_p');f.set_torque_identifier(q+'_m');E.cloneAndAppend(f)
E.printToXML(P0+'off/%s_ext.xml'%name)
t=o.InverseDynamicsTool();t.setModelFileName(name+'_scaled.osim');t.setCoordinatesFileName(P0+'off/%s_q.sto'%name);t.setExternalLoadsFileName(P0+'off/%s_ext.xml'%name);t.setLowpassCutoffFrequency(-1);t.setStartTime(.36);t.setEndTime(3.9)
ex=o.ArrayStr();ex.append('Muscles');t.setExcludedForces(ex);t.setResultsDir(P0+'off');t.setOutputGenForceFileName(name+'_id.sto');print('ID',t.run())
tb=o.TimeSeriesTable(P0+'off/%s_id.sto'%name);lab=tb.getColumnLabels();tt=np.array(tb.getIndependentColumn());c=lambda x:np.array(tb.getDependentColumn(x).to_numpy());grid=.36+np.arange(n)*T/n;grid=grid[:-1]
for i,l in enumerate(D['leg']):
    v=np.interp(grid,tt,c(l+'_moment')+(c('knee_angle_r_beta_force') if raj and 'knee' in l else 0));d=v-D['tau'][:-1,i];print('%-16s official max %6.1f  mine %6.1f  diff max %.1f Nm'%(l,v[abs(v).argmax()],D['tau'][abs(D['tau'][:,i]).argmax(),i],abs(d).max()))
print('pelvis tilt residual',abs(c('pelvis_tilt_moment')).max().round(1))
# muscles
for a in[c_.getName() for c_ in cs if not c_.getDefaultLocked() and not c_.isDependent(s)]:
    r=o.CoordinateActuator(a);r.setName('res_'+a);leg=any(a.startswith(z) for z in('hip','knee','ankle'));r.setOptimalForce(10 if leg else 1000);r.setMinControl(-9);r.setMaxControl(9);m.addForce(r)
m.finalizeConnections();p=P0+'off/%s_so.osim'%name;m.printToXML(p)
A=o.AnalyzeTool();A.setName(name);A.setModelFilename(p);A.setCoordinatesFileName(P0+'off/%s_q.sto'%name);A.setExternalLoadsFileName(P0+'off/%s_ext.xml'%name);A.setLowpassCutoffFrequency(-1);A.setInitialTime(.36);A.setFinalTime(3.9);A.setResultsDir(P0+'off');A.setReplaceForceSet(False);A.setSolveForEquilibrium(False)
S=o.StaticOptimization();S.setStartTime(.36);S.setEndTime(3.9);S.setStepInterval(1);S.setUseModelForceSet(True);S.setUseMusclePhysiology(True);S.setActivationExponent(2);S.setConvergenceCriterion(1e-4);S.setMaxIterations(200);A.getAnalysisSet().cloneAndAppend(S);A.printToXML(P0+'off/%s_an.xml'%name)
print('SO',o.AnalyzeTool(P0+'off/%s_an.xml'%name).run())
