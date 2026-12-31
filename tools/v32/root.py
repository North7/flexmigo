# how deep the shirt lies inside the body, frame by frame, straight out of the simulation and then as the page has it; by region.  python v32/root.py <move>
import sys;m=sys.argv[1];sys.argv=['x'];sys.path[:0]=['v31','v11'];from seen import *
X=np.memmap('v19/sim/%s.raw'%m,'<f4','r').reshape(-1,nA,3);M=np.load('v19/sim/track_%s.npz'%m)['M'];row=[l.split() for l in open('v19/moves.txt') if l.split()[0]==m][0];N,lead=int(row[1]),int(row[3]);print('frames',len(X),len(M),'lead',lead,'cycle',N)
G=np.load('v19/hang.npz');n0a=int(G['n0']);gr=G['GR'];sh=np.arange(n0a,nA);hx=gr[sh]
arm=G['GW'][sh][:,[8,9,10,11,17,18,19,20]].sum(1)
SVt=(SV[:,1]>.9);T3=cKDTree
reg={'R collar/shoulder':(hx[:,0]<-.05)&(hx[:,0]>-.17)&(hx[:,1]>1.40),'L same':(hx[:,0]>.05)&(hx[:,0]<.17)&(hx[:,1]>1.40),'chest':(np.abs(hx[:,0])<.15)&(hx[:,1]<1.38)&(hx[:,1]>1.1)&(hx[:,2]>.03),'back':(np.abs(hx[:,0])<.15)&(hx[:,1]<1.4)&(hx[:,1]>1.1)&(hx[:,2]<-.03),'sleeves':arm>.6}
def deep(x,Mk):
    y=posed(Mk,SV,SJ,SW);sn=nrm(y);d,i=T3(y).query(x);s=((x-y[i])*sn[i]).sum(1);s[d>.05]=.02;return s
for k in sorted(set(list(range(0,lead,24))+list(range(lead-24,lead+1,8))+list(range(lead,len(X),30)))):
    s=deep(np.array(X[k][sh],float),M[k]);print('%4d %-8s'%(k,'lead' if k<lead else 't=%.2f'%((k-lead)/N)),'  '.join('%s: %d in, worst %.0f mm'%(a,(s[g]<-.002).sum(),s[g].min()*1e3) for a,g in reg.items()))
