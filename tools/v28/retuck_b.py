# 2026-12-31, after v28/swap.py: same as v13/tuck.py (first half), reading the new body and writing under v28/
# how far each point steps back (0..1 of .045 m) → v13/tuck.npz ; prints what changes on the standing body
import sys;sys.path[:0]=['v13','v11'];from lib import *;import kp
K,buf,P,ID,J,W,N,T,cn=load();nm=[x[0].lower() if x else '' for x in K['names']]+['head'];e=np.load('v28/cover.npz')['e'];ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));h0=1-ss(0,.06,e);h=h0.copy()
has=lambda p:np.array([bool(re.search(p,x)) for x in nm]+[False]*50)[ID]
y=P[:,1]
for p,v,w in(('serratus anterior',.55,ss(1.36,1.30,y) if False else 1-ss(1.30,1.36,y)),(r'^(left|right) scapula$',.7,1-ss(1.28,1.32,y)),('rhomboid',.75,1.),(r'\brib$|intercostal|serratus posterior|iliocostalis|longissimus|subscapularis',.8,1.)):
    m=has(p);print(p,m.sum());h[m]=np.maximum(h[m],(v*w*np.ones(len(P)))[m])
np.savez('v28/tuck0.npz',h=h)
