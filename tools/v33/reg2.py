import sys;W='$FLEXMIGO/walker';sys.argv=['x','$WORK/work',W]
exec(open('$WORK/regress.py').read())
print('---')
for m,d in(('frontsquat','before'),('bsquat','before2'),('goodmorning','before2'),('ohext','before')):
    a,b=meas(O+'v31/%s/%s.json'%(d,m)),meas(W+m+'.json');print(m,'| before',a[1],a[0],'| NOW',b[1],b[0])
print('=== elbow geometry, thorax frame (x out, y up, z forward), cm')
for nm,p in (('approved',O+'v31/before/frontsquat.json'),('now',W+'frontsquat.json')):
    F=np.array(json.load(open(p))['frames'])
    for k in (0,F.shape[1]//2):
        for S in 'LR':
            q=lambda n:Ro.from_quat(F[ix(n+S) if n!='thorax' else ix(n),k,:4]).as_matrix()
            t=q('thorax').T;s=1 if S=='L' else -1
            u=t@q('hum')@(C[ix('ulna'+S)]-C[ix('hum'+S)]);f=t@q('ulna')@(C[ix('hand'+S)]-C[ix('ulna'+S)]);w=q('thorax')@u
            print(nm,k,S,'elbow from shoulder out %.1f up %.1f fwd %.1f | hand from elbow out %.1f up %.1f fwd %.1f | upper arm %.0f deg below level (world)'%(*(u*100*[s,1,1]),*(f*100*[s,1,1]),np.degrees(np.arcsin(-w[1]/np.linalg.norm(w)))))
