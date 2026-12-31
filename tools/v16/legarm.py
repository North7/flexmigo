import sys,io,contextlib,json,numpy as np;sys.path[:0]=['v16']
with contextlib.redirect_stdout(io.StringIO()):import mech as m
# hip levers against the published model through the squat; shoulder levers at rest against ranges measured on bodies (cm)
Q=m.full(json.load(open('v16/before/squat.json'))['frames']);z=np.load('../osim/g2392_dyn.npz');mu=[str(x)[:-2] for x in z['mus']]
def arm(k,j,a):
    M=m.mats(Q[:,k]);p=Q[m.ix[j],k,4:7];return -(m.length(m.turn(M,j,p,a,2e-3))-m.length(m.turn(M,j,p,a,-2e-3)))/4e-3*100
for nm,g in(('gluteus maximus','glut_max2'),('Long head of biceps femoris','bifemlh'),('semimembranosus','semimem'),('adductor magnus','add_mag2'),('rectus femoris','rect_fem'),('gluteus medius','glut_med1'),('psoas major','psoas'),('tensor fasciae latae','tfl')):
    i=[q for q,r in enumerate(m.ST) if r['name']==nm and r['side']=='L'];print('%-26s hip bend ours %s | model %s'%(nm,[round(float(arm(k,'thighL',np.array([1.,0,0]))[i].mean()),1) for k in(0,20,60)],(z['arm'][[0,12,28],0,mu.index(g)]*100).round(1)))
print('rest, left shoulder: + lifts forward / + lifts sideways / + turns in')
a=[-arm(0,'humL',np.array([1.,0,0])),arm(0,'humL',np.array([0,0,1.])),-arm(0,'humL',np.array([0,1.,0]))]
for n in dict.fromkeys(r['name'] for r in m.ST if any(m.BN.index('humL')==h[:,3].argmax() or m.BN.index('ulnaL')==h[:,3].argmax() for h in r['H']) and r['side']=='L'):
    i=[q for q,r in enumerate(m.ST) if r['name']==n and r['side']=='L'];print('%-36s'%n,*['%6.1f'%x[i].mean() for x in a])
