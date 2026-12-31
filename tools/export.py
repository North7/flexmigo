import json,re,sys,ctypes,numpy as np,meshoptimizer as mo
out=sys.argv[1];z=np.load('rig.npz');M=json.load(open('m.json'));V,N,C,I,J,W=[z[k] for k in'VNCIJW'];K=json.load(open('walk.json'))
x=np.arange(60)/60
def bump(*bs):
    y=0*x+.05
    for c,w,a in bs:
        d=(x-c+.5)%1-.5;y=y+a*np.exp(-(d/w)**2)
    return y
m=lambda k:np.array(K['emg'][k])
# key, zh, en, regex, measured?, curve
G=[('gas','小腿肚（腓腸肌）','Gastrocnemius',r'gastrocnemius|plantaris',1,m('GASnorm')),
('sol','比目魚肌','Soleus',r'soleus|calcaneal tendon',0,bump((.42,.13,1),(.22,.12,.45))),
('ta','脛前肌','Tibialis anterior',r'tibialis anterior',1,m('TAnorm')),
('ext','伸趾肌群','Toe extensors',r'extensor (digitorum|hallucis) longus|fibularis tertius',0,m('TAnorm')),
('fib','腓骨肌群','Fibularis',r'fibularis (longus|brevis)',0,bump((.44,.12,1),(.2,.12,.35))),
('tp','脛後肌與屈趾肌','Tibialis posterior & toe flexors',r'tibialis posterior|flexor (digitorum|hallucis) longus',0,bump((.42,.14,1),(.1,.08,.5))),
('rf','股直肌','Rectus femoris',r'rectus femoris',1,m('RFnorm')),
('vl','股外側肌','Vastus lateralis',r'vastus lateralis',1,m('VLnorm')),
('vm','股內側肌與股中間肌','Vastus medialis & intermedius',r'vastus (medialis|intermedius)',0,m('VLnorm')),
('bf','股二頭肌','Biceps femoris',r'biceps femoris',1,m('BFnorm')),
('st','半腱肌','Semitendinosus',r'semitendinosus',1,m('STnorm')),
('sm','半膜肌','Semimembranosus',r'semimembranosus',0,m('STnorm')),
('gx','臀大肌','Gluteus maximus',r'gluteus maximus',0,bump((.05,.09,1),(.95,.05,.4))),
('gm','臀中肌與臀小肌','Gluteus medius & minimus',r'gluteus (medius|minimus)',0,bump((.1,.1,1),(.28,.12,.5))),
('tfl','闊筋膜張肌','Tensor fasciae latae',r'tensor fasciae',0,bump((.12,.1,.8),(.38,.12,.6))),
('add','內收肌群','Adductors',r'adductor (longus|brevis|magnus|minimus)|pectineus|gracilis',0,bump((.03,.07,.6),(.62,.09,.9))),
('ilp','髂腰肌','Iliopsoas',r'psoas|iliacus',0,bump((.62,.11,1))),
('sar','縫匠肌','Sartorius',r'sartorius',0,bump((.66,.1,1))),
('ers','豎脊肌','Erector spinae',r'iliocostalis|longissimus (thoracis)|spinalis|multifidus lumborum',1,m('ERSnorm'))]
def grp(m_):
    if m_['layer']=='skeleton':return 0
    for i,g in enumerate(G):
        if re.search(g[3],m_['name']) :return (i+1)*2+(m_['side']=='right')
    return 0
LAY=['skeleton','deep muscles','superficial muscles'];blob=bytearray();secs=[];names=[None]*len(M);info=[]
tot=0
for li,l in enumerate(LAY):
    P=[];Q=[];CC=[];JJ=[];WW=[];II=[];o=0
    for si,m_ in enumerate(M):
        if m_['layer']!=l:continue
        a,b=m_['v0'],m_['v1'];f=(I[m_['i0']:m_['i1']]-a).astype(np.uint32);v=np.ascontiguousarray(V[a:b],np.float32)
        dst=np.zeros_like(f);err=ctypes.c_float(0) 
        tgt=int(len(f)*(.55 if l=='skeleton' else .42))//3*3
        n=mo.simplify(dst,f,v,target_index_count=tgt,target_error=.0009,options=mo.SIMPLIFY_ERROR_ABSOLUTE)
        n=n[0] if isinstance(n,tuple) else n
        f=dst[:n].astype(np.int64)
        u,first=np.unique(f,return_index=True);u=u[np.argsort(first)];rm=np.zeros(b-a,int);rm[u]=np.arange(len(u));f=rm[f]
        names[si]=[m_['name'],grp(m_)]
        c=C[a:b][u].astype(float);belly=np.clip((c[:,0]-c[:,1])/np.maximum(c[:,0],1)*1.9-.45,0,1) if li else 0*c[:,0]
        P.append(np.c_[np.round(V[a:b][u]*1e4),np.full(len(u),si)].astype('<i2'))
        Q.append(np.c_[np.round(N[a:b][u]*127).astype(int)&255,(belly*255).astype(int)].astype('u1'))
        if 'cornea' in m_['name']:C[a:b,:3]=(70,48,36)
        CC.append(np.c_[C[a:b][u][:,:3],np.full(len(u),grp(m_))].astype('u1'));JJ.append(J[a:b][u]);WW.append(W[a:b][u]);II.append(f+o);o+=len(u)
        if l!='skeleton' and si%60==0:info.append((m_['name'],round(float(np.quantile(belly,.1)),2),round(float(np.quantile(belly,.9)),2)))
    s={'count':o}
    for k,arr in(('p',P),('n',Q),('c',CC),('j',JJ),('w',WW)):
        d=np.ascontiguousarray(np.concatenate(arr));raw=d.tobytes();st=len(raw)//o
        e=bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),o,st));assert np.asarray(mo.decode_vertex_buffer(o,st,e)).tobytes()[:len(raw)]==raw;s[k]=[len(blob),len(e),st];blob+=e+b'\0'*(-len(e)%4)
    f=np.concatenate(II).astype(np.uint32);e=bytes(mo.encode_index_buffer(f,len(f),o));s['i']=[len(blob),len(e),len(f)];blob+=e+b'\0'*(-len(e)%4);secs.append(s);tot+=len(f)//3;print(l,o,len(f)//3)
open(out+'/body.bin','wb').write(blob)
json.dump(dict(layers=secs,names=names,groups=[dict(key=g[0],zh=g[1],en=g[2],measured=g[4],curve=(g[5]/g[5].max()).round(3).tolist()) for g in G],bones=K['bones'],c0=K['c0'],frames=K['frames'],stride=K['stride'],n=K['n']),open(out+'/walk.json','w'),ensure_ascii=False,separators=(',',':'))
print('tris',tot,'MB',len(blob)/1e6,info)
