# another body shape from the same MakeHuman base, stood on a skeleton of its own proportions.
# python v24/body1.py <walker> <name> target=weight ...      (targets are files in mh/, without .target.gz)
# 1. our joint centres are re-spaced by how the shape's own joints moved (limb lengths, hip and shoulder width, trunk height);
# 2. mh2.py then lays the shape's skin on that skeleton exactly as it laid the standing body on ours.
import sys,os,json,re,numpy as np;sys.path[:0]=['.','v13','v11','v23']
RDW=sys.argv[1].rstrip('/')+'/';NAME=sys.argv[2];MIX=[(a.split('=')[0],float(a.split('=')[1])) for a in sys.argv[3:]]
import mh1
V0,J0=mh1.V,mh1.J;VB,_,G_=mh1.load();N=len(V0)
def tgt(n):
    # a target is plain text: vertex number and three offsets per line. mh/ holds the male ones, mhf/ the female ones
    import gzip;D=np.zeros((N,3));f=('mhf/' if os.path.exists('mhf/'+n+'.target.gz') else 'mh/')+n+'.target.gz'
    for l in gzip.open(f,'rt'):
        q=l.split()
        if len(q)==4 and l[0]!='#':D[int(q[0])]=[float(x) for x in q[1:]]
    return D
BASE=any(n=='base' for n,_ in MIX);MIX=[(n,w) for n,w in MIX if n!='base']      # base=1: start from the bare base mesh instead of the standing (male) body
V1=(VB if BASE else V0)+sum(w*tgt(n) for n,w in MIX);J1={k[6:]:V1[v].mean(0) for k,v in G_.items() if k.startswith('joint-')}
K=json.load(open(RDW+'walk.json'));BN=K['bones'];C=np.array(K['c0']).reshape(-1,3);b=BN.index
L=lambda J,a,c:np.linalg.norm(J[a]-J[c]);r=lambda a,c:L(J1,a,c)/L(J0,a,c)
g0,g1=J0['ground'][1],J1['ground'][1]
R=dict(ankle=(J1['l-ankle'][1]-g1)/(J0['l-ankle'][1]-g0),shank=r('l-knee','l-ankle'),thigh=r('l-upper-leg','l-knee'),hipw=J1['l-upper-leg'][0]/J0['l-upper-leg'][0],
       trunk=(J1['l-shoulder'][1]-J1['l-upper-leg'][1])/(J0['l-shoulder'][1]-J0['l-upper-leg'][1]),shw=J1['l-shoulder'][0]/J0['l-shoulder'][0],neck=(J1['head'][1]-J1['l-shoulder'][1])/(J0['head'][1]-J0['l-shoulder'][1]),
       uparm=r('l-shoulder','l-elbow'),forearm=r('l-elbow','l-hand'),foot=r('l-ankle','l-foot-1') if 'l-foot-1' in J0 else 1.)
print('ratios to the standing body:',{k:round(float(v),3) for k,v in R.items()})
C1=C.copy()
for S,sg in(('L',1),('R',-1)):
    an,kn,hp,toe=b('foot'+S),b('shank'+S),b('thigh'+S),b('toe'+S)
    C1[an]=C[an]*[1,R['ankle'],1];C1[toe]=C1[an]+(C[toe]-C[an])*R['foot'];C1[kn]=C1[an]+(C[kn]-C[an])*R['shank'];C1[b('pat'+S)]=C1[kn]+(C[b('pat'+S)]-C[kn])*R['shank'];C1[hp]=C1[kn]+(C[hp]-C[kn])*R['thigh']
    dx=C[hp][0]*R['hipw']-C1[hp][0]
    for i in(an,toe,kn,b('pat'+S),hp):C1[i][0]+=dx
hy0,hy1=C[b('thighL')][1],C1[b('thighL')][1];sy0=C[b('humL')][1]
ty=lambda y:hy1+(y-hy0)*R['trunk'] if y<=sy0 else hy1+(sy0-hy0)*R['trunk']+(y-sy0)*R['neck']
for n in('pelvis','thorax','head'):C1[b(n)]=[C[b(n)][0],ty(C[b(n)][1]),C[b(n)][2]]
for S in 'LR':
    for n in('clav','scap','hum'):C1[b(n+S)]=[C[b(n+S)][0]*R['shw'],ty(C[b(n+S)][1]),C[b(n+S)][2]]
    sh,el,rd_,wr=b('hum'+S),b('ulna'+S),b('rad'+S),b('hand'+S)
    C1[el]=C1[sh]+(C[el]-C[sh])*R['uparm'];C1[rd_]=C1[el]+(C[rd_]-C[el])*R['forearm'];C1[wr]=C1[el]+(C[wr]-C[el])*R['forearm']
os.makedirs('v24/%s'%NAME,exist_ok=True);K2=dict(K);K2['c0']=np.round(C1,5).ravel().tolist();K2.pop('frames',None);json.dump(K2,open('v24/%s/walk.json'%NAME,'w'))
src=open('mh2.py').read()
a="from mh1 import V,F,J,N";assert a in src
src=src.replace(a,a+"\nV=V1_;J=J1_")
a="HX=.178";assert src.count(a)==1;src=src.replace(a,"HX=.178*%r"%float(R['shw']))
# the hand is aimed with the anatomical model's knuckles: they ride along with the wrist
a="def head(o):v=mc(o);return v[v[:,1]<np.quantile(v[:,1],.12)].mean(0)";assert a in src
src=src.replace(a,"def head(o):v=mc(o);return v[v[:,1]<np.quantile(v[:,1],.12)].mean(0)+(C['hand'+U]-C_OLD[BN_.index('hand'+U)])")
# the two patches under the shorts were written for the standing body's heights; they move with the hip
HS=float(C1[b('thighL')][1]/C[b('thighL')][1])
for old in("(P[:,1]>.80)&(P[:,1]<1.02)","(P[:,1]>.74)&(P[:,1]<.90)"):
    assert src.count(old)==1;lo,hi=[float(x) for x in re.findall(r"[<>](\.\d+|\d\.\d+)",old)];src=src.replace(old,"(P[:,1]>%.4f)&(P[:,1]<%.4f)"%(lo*HS,hi*HS))
a="P,Q,WW=cc(P,F,WW);np.savez('v8/mhfull.npz',P=P,Q=Q,W=WW)";assert a in src;src=src.replace(a,"P,Q,WW=cc(P,F,WW)")
G={'V1_':V1,'J1_':J1,'C_OLD':C,'BN_':BN};sys.argv=[sys.argv[0],'v24/%s'%NAME];exec(compile(src,'mh2','exec'),G)
PA=G['P'];ref=np.load('v8/mhfull.npz');P=ref['P'];assert PA.shape==P.shape
print('skin moves: mean %.1f mm, largest %.1f mm; height %.3f -> %.3f m; lowest point %.4f -> %.4f'%(np.linalg.norm(PA-P,axis=1).mean()*1e3,np.linalg.norm(PA-P,axis=1).max()*1e3,P[:,1].max(),PA[:,1].max(),P[:,1].min(),PA[:,1].min()))
np.savez('v24/%s_full.npz'%NAME,P=P,PA=PA,Q=G['Q'],C1=C1,W=G['WW'])
