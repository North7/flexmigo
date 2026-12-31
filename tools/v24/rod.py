# the bar as something the cloth run can feel: its height and depth for every frame of the run (lead-in, then 1.3 cycles), as v13/c1r.py wrote them for the first bar moves
# python v24/rod.py <walker> move ...
import sys,json,numpy as np
R=sys.argv[1]
for m in sys.argv[2:]:
    row=[l.split() for l in open('v19/moves.txt') if l.split() and l.split()[0]==m][0];N,lead=int(row[1]),int(row[3]);B=np.array(json.load(open(R+'/%s.json'%m))['bar']);n=len(B)
    def ab(t):x=(t%1)*n;i=int(x)%n;j=(i+1)%n;f=x-int(x);return B[i]*(1-f)+B[j]*f
    rod=[]
    W0={'bsquat':[.35,-.35],'goodmorning':[.35,-.35],'frontsquat':[.35,.30]}.get(m,[0,.5])   # where the bar comes from: a racked bar comes down onto the shoulders, any other from half a metre in front
    for k in range(lead):u=np.clip((k-(lead-60))/45,0,1);u=u*u*(3-2*u);rod.append(ab(0)+(1-u)*np.array(W0))
    for k in range(int(1.3*N)+1):rod.append(ab(k/N))
    np.array(rod,'<f4').tofile('v19/sim/%s.rod'%m);print(m,len(rod),'frames; track has',len(np.load('v19/sim/track_%s.npz'%m)['M']))
