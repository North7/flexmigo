import opensim as o,numpy as np,json
o.Logger.setLevelString('off');m=o.Model('g2392_scaled.osim');s=m.initSystem();cs=m.getCoordinateSet()
mu=[o.Millard2012EquilibriumMuscle.safeDownCast(u) for u in m.getMuscles() if u.getName().endswith('_r')];c={k:cs.get(k+'_r') for k in('knee_angle','ankle_angle','subtalar_angle','hip_flexion')}
def zero():
    for k in range(cs.getSize()):
        q=cs.get(k)
        if not q.getName().startswith('pelvis') and not q.isDependent(s):q.setValue(s,0.,False)
    m.assemble(s)
zero();m.realizeDynamics(s);out={u.getName()[:-2]:dict(ln0=u.getNormalizedFiberLength(s),lopt=u.get_optimal_fiber_length(),L0=u.getLength(s),F=u.getMaxIsometricForce()) for u in mu}
for j,g in(('knee_angle',np.arange(-120,11,5)),('ankle_angle',np.arange(-45,41,5)),('subtalar_angle',np.arange(-20,21,10))):
    zero()
    if c[j].getLocked(s):c[j].setLocked(s,False)
    for u in mu:out[u.getName()[:-2]][j]=[]
    for a in g:
        c[j].setValue(s,float(np.radians(a)));m.realizeDynamics(s)
        for u in mu:out[u.getName()[:-2]][j].append((float(a),u.computeMomentArm(s,c[j]),u.getLength(s)))
json.dump(out,open('tab.json','w'))
for k in('vas_lat','rect_fem','semimem','bifemsh','med_gas','soleus','tib_ant','per_long','tib_post'):print(k,round(out[k]['ln0'],2),[round(x[1]*100,1) for x in out[k]['knee_angle'][::4]],[round(x[1]*100,1) for x in out[k]['ankle_angle'][::3]],[round(x[1]*100,1) for x in out[k]['subtalar_angle']])
