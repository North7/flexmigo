# evidence -> tiers, by the written rules. out/*.json -> tiers.json
import json,glob,os,statistics as st,re
H=os.path.dirname(os.path.abspath(__file__));EX={}
NAMES=json.load(open(H+'/names.json'));SCAP={'tz','sa'};NAMED=re.compile(r"([A-Z][A-Za-z'’\-]+(?: [A-Z][a-z]+)?)(?: et al\.?| & [A-Z][a-z]+| and [A-Z][a-z]+)?,? \(?((?:19|20)\d\d)")
DUP={('inverted_row','D9')}   # same study also listed under D16
def study(r):
    m=NAMED.search(r['where']+' ; '+(r.get('load')or''));return r['src']+('/'+m[1]+' '+m[2] if m else '')
SCAP_MAIN={'shrug','face_pull','seated_row','bent_over_row','one_arm_dumbbell_row','inverted_row','reverse_fly'}
RK={'main':3,'assist':2,'stab':1,None:0}
def lvl(role,v,ex):   # v = mean-equivalent %MVC
    if role=='stabiliser':return 'stab' if v>=10 else None
    return 'main' if v>=40 else 'assist' if v>=20 else None
for f in sorted(glob.glob(H+'/out/*.json')):
    d=json.load(open(f));G=os.path.basename(f)[0]
    for e in d['exercises']:
        S=[(e['id'],e)]
        if e['id']=='lunge':   # bodyweight and loaded are different efforts: two rows
            bw=[r for r in e['data'] if re.search('bodyweight',r['load'])];S=[('lunge',{**e,'data':bw}),('lunge_db',{**e,'data':[r for r in e['data'] if r not in bw]})]
        for id_,x in S:
            by={}
            for r in x['data']:
                v=r.get('value')
                if v is None or 'MVI' not in (r.get('norm')or'').upper() and 'MVC' not in (r.get('norm')or'').upper() or r.get('metric')=='relative' or r.get('stat') not in('mean','peak') or 'MAXIMAL' in (r.get('load')or''):continue
                if (id_,r['src']) in DUP:continue
                if r['m'].startswith('x:triceps surae'):r={**r,'m':'sol'}
                by.setdefault((r['m'],r.get('part') if r['m']=='tz' else None),{}).setdefault(study(r),[]).append(r)
            M={}
            for (m,part),src in by.items():
                vals=[];roles=[];ns=0
                for s,rs in src.items():
                    a=[r for r in rs if r['stat']=='mean' and r['phase']=='concentric'] or [r for r in rs if r['stat']=='mean'] or rs
                    vals.append((st.mean(r['value']*(1 if r['stat']=='mean' else 2/3) for r in a),s,a[0]['seen'],'mean' if a[0]['stat']=='mean' else 'peak'));roles+=[r['role'] for r in a];ns+=max((r.get('n') or 0) for r in a)
                role=max(set(roles),key=roles.count);v=st.median(q[0] for q in vals);t=lvl(role,v,id_);tt=[lvl(role,q[0],id_) for q in vals];lo,hi=min(RK[q] for q in tt),max(RK[q] for q in tt)
                o=dict(tier=t,pct=round(v,1),range=[round(min(q[0] for q in vals)),round(max(q[0] for q in vals))],role=role,k=len(vals),n=ns,ev='A' if len(vals)>1 else 'B',mixed=len(set(tt))>1,src=sorted({f'{G}:{q[1]}' for q in vals}),snippet=all(q[2]=='search-snippet' for q in vals))
                if part:o['part']=part
                if m in SCAP and id_ not in SCAP_MAIN and t=='main':o['tier']='assist';o['cap']='scapula'
                if m not in M or RK[o['tier']]>RK[M[m]['tier']]:M[m]=o
            for g,ms in(('ham',('bf','st','sm')),('quad',('rf','vl','vm','vi'))):
                if g in M:
                    q=M.pop(g)
                    for m in ms:M.setdefault(m,{**q,'whole':g})
            for m,frm in(('sm','st'),('vi','vl')):   # deep or neighbouring heads that surface electrodes cannot separate follow their neighbour
                if m not in M and frm in M:M[m]={**M[frm],'ev':'C','from':frm}
            for r in x.get('inferred',[]):
                m=r['m'];t='stab' if r['role']=='stabiliser' else 'main' if r.get('main') else 'assist'
                if m in M and not(M[m].get('from')) and not(m=='ilp' and r.get('main')):continue
                if m in M and M[m].get('from'):continue
                for q in {'ham':('bf','st','sm'),'quad':('rf','vl','vm','vi')}.get(m,(m,)):
                    if q in M and q!=m:continue
                    M[q]=dict(tier=t,pct=None,role=r['role'],ev='C',why=r['why'],src=[f"{G}:{r['src']}"] if r.get('src') else [])
            q=[M[m] for m in('vl','vm','vi') if m in M and M[m]['role']!='stabiliser' and M[m]['pct'] is not None]
            if q:
                b=max(q,key=lambda v:RK[v['tier']])['tier']
                for v in q:
                    if v['tier']!=b:v['tier']=b;v['joined']=True
            if not any(v['tier']=='main' for v in M.values()):
                c=[(v['pct'] or 0,m) for m,v in M.items() if v['role']!='stabiliser' and v['pct'] is not None and not v.get('cap') and not(m in SCAP and id_ not in SCAP_MAIN)]
                for p,m in c:
                    if p>=max(c)[0]-5 or m in('vl','vm','vi') and max(c)[1] in('vl','vm','vi'):M[m]['tier']='main';M[m]['raised']=True
            for v in M.values():     # no number without a measurement of that very muscle, read in the paper itself
                if v.get('from') or v.get('snippet'):v.update(like=v['pct'],pct=None,ev='C',mixed=False)
            EX[id_]=dict(group=G,muscles=M,notes=x.get('notes',''),relative=sum(1 for r in x['data'] if r.get('metric')=='relative'))
SRC={f"{os.path.basename(f)[0]}:{k}":v for f in glob.glob(H+'/out/*.json') for k,v in json.load(open(f))['sources'].items()}
miss=[k for k in EX if k not in NAMES];json.dump(dict(exercises=EX,sources=SRC),open(H+'/tiers.json','w'),ensure_ascii=False,indent=1);print(len(EX),'exercises',len(SRC),'sources','no name:',miss)
if __name__=='__main__':
    for k,e in EX.items():
        T={t:[f"{m}{'' if v['pct'] is None else ' %d'%round(v['pct'])}{v['ev']}{'!' if v.get('mixed') else ''}" for m,v in sorted(e['muscles'].items(),key=lambda q:-(q[1]['pct'] or 0)) if v['tier']==t] for t in('main','assist','stab')};print(k,'| 主',*T['main'],'| 輔',*T['assist'],'| 穩',*T['stab'])
