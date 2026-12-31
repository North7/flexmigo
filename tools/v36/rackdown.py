# the bar comes down onto the shoulders, hands and bar together: shoulders stay, the elbow keeps its side, the hand keeps its turn. rackdown.py <WK dir> <move> <down mm> <back mm> <her extra down mm> ; run in work/. Writes <WK>/<move>.json and fem.json there (the product's files are only read)
import sys,json,os,shutil,numpy as np;from scipy.spatial.transform import Rotation as Ro
W,mv=sys.argv[1:3];dn,bk,ex=[float(v)*1e-3 for v in sys.argv[3:6]];S='$FLEXMIGO/walker/';sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from fem_pose import swing,un
d=json.load(open(S+mv+'.json'));F=np.array(d['frames'],float);bar=np.array(d['bar'],float);dl=np.array([0,-dn,-bk])
for k in range(F.shape[1]):
    R=Ro.from_quat(F[:,k,:4]).as_matrix();P=F[:,k,4:];v=R[1]@dl;bar[k]+=v[1:]
    for o in(8,17):
        s,E,H=P[o].copy(),P[o+1].copy(),P[o+3].copy();u,f=E-s,H-E;L,M=np.linalg.norm(u),np.linalg.norm(f);D=H+v-s;c=min(np.linalg.norm(D),(L+M)*.999);D=un(D);pole=un(u-D*(u@D));x=(L*L-M*M+c*c)/(2*c);E2=s+D*x+pole*np.sqrt(max(0,L*L-x*x));W2=s+D*c;q1,q2=swing(u,E2-s),swing(f,W2-E2)
        R[o]=q1@R[o];P[o+2]=q2@(P[o+2]-E)+E2;P[o+1]=E2;R[o+1]=q2@R[o+1];R[o+2]=q2@R[o+2];P[o+3]=W2
    q=Ro.from_matrix(R).as_quat();q*=np.sign((q*F[:,k,:4]).sum(1))[:,None];F[:,k,:4]=q;F[:,k,4:]=P
d['frames']=np.round(F,5).tolist();d['bar']=np.round(bar,5).tolist()
def put(n,o):
    p=W+'/'+n
    if os.path.islink(p):os.remove(p)
    json.dump(o,open(p,'w'),separators=(',',':'))
put(mv+'.json',d);p=W+'/fem.json';f=json.load(open(p));f['lift'][mv]=[-round(ex*1e3,1)] if ex else [0];f['lift'][mv+'Up']=4;put('fem.json',f);print('wrote',mv,F.shape)
