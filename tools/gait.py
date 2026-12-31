import zipfile,re,json,numpy as np
from multiprocessing import Pool
P='../data/ab.xlsx'
C=['AnkleAngles','KneeAngles','HipAngles','PelvisAngles','GASnorm','RFnorm','VLnorm','BFnorm','STnorm','TAnorm','ERSnorm','GRF_vert','GRF_ap']
def one(i):
    z=zipfile.ZipFile(P); ss=one.ss if hasattr(one,'ss') else None
    if ss is None:
        ss=one.ss=[re.sub('<[^>]+>','',t) for t in re.findall(r'<si>(.*?)</si>',z.read('xl/sharedStrings.xml').decode('utf8'),re.S)]
    x=z.read(f'xl/worksheets/sheet{i}.xml').decode()
    cols={};head={}
    for col,row,attr,v in re.findall(r'<c r="([A-Z]+)(\d+)"([^>]*)><v>([^<]*)</v>',x):
        if row=='1': head[col]=ss[int(v)] if 't="s"' in attr else v
        elif 't="' not in attr: cols.setdefault(col,{})[int(row)-2]=float(v)
    out={}
    for col,h in head.items():
        d=cols.get(col,{})
        if h in C and len(d)>=1000: out[h]=np.array([d.get(k,np.nan) for k in range(1001)])[::10]
    return i,out
if __name__=='__main__':
    with Pool(6) as p: R=p.map(one,range(2,140),chunksize=6)
    acc={c:[] for c in C}
    for i,o in R:
        for c,v in o.items():
            if np.isfinite(v).all(): acc[c].append(v)
    res={}
    for c in C:
        a=np.array(acc[c]); med=np.median(a,0); 
        m=a.mean(0); res[c]=m.round(4).tolist()
        print(c,a.shape,'sd',a.std(0).mean().round(2),m[::10].round(2))
    res['n']={c:len(acc[c]) for c in C}
    json.dump(res,open('gait.json','w'))
