# BodyParts3D 4.0 (official archive, research/external/bodyparts3d-4.0): read element files, map our structures to them
import numpy as np,json,os,re
B4=os.path.join(os.path.dirname(os.path.abspath(__file__)),'bp4','isa_BP3D_4.0_obj_99')
def obj(fid):
    v=[];f=[]
    for l in open(os.path.join(B4,fid+'.obj'),errors='replace'):
        if l.startswith('v '):v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('f '):
            q=[int(x.split('/')[0])-1 for x in l.split()[1:]]
            for k in range(1,len(q)-1):f.append([q[0],q[k],q[k+1]])
    return np.array(v),np.array(f,'i8')
def head(fid):
    h={}
    for l in open(os.path.join(B4,fid+'.obj'),errors='replace'):
        if not l.startswith('#'):break
        m=re.match(r'# ([^:]+?)\s*: (.*)',l)
        if m:h[m.group(1)]=m.group(2).strip()
    return h
def table(path):
    T={}
    for l in open(path,errors='replace').read().split('\n')[1:]:
        p=l.split('\t')
        if len(p)==3:T.setdefault(p[0],[]).append((p[1],p[2]))
    return T
