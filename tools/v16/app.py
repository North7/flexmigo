import sys,json
O=sys.argv[1].rstrip('/')+'/';s=open('v16/before/app.js').read();NOTE=open('v16/note.txt').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
r("d.uv?'tiny':'beat';","d.uv?'tiny':'beat';")
r("const lvl=(d,p)=>{const k=amp(d);return!k?-1","const lvl=(d,p)=>{const k=amp(d);return!k||d.na?-1")
r("(v/TOP)+4,'text-anchor':'end','font-size':11,fill:'var(--dim)'});t.textContent=v+'%'}if(!w)return;","(v/TOP)+4,'text-anchor':'end','font-size':11,fill:'var(--dim)'});t.textContent=w?.lv?'':v+'%'}if(!w||w.na)return;")
r("(d.calc?'約':'')+v+'%'","d.lv||(d.calc?'約':'')+v+'%'");r("d.tier||'大小不明':'沒資料'","d.na?'算不準':d.tier||'大小不明':'沒資料'")
r("$('pct').innerHTML=K==='pct'?","$('pct').innerHTML=w?.lv?w.lv:w?.na?'算不準':K==='pct'?");r("$('pct').className=K==='pct'?'':K==='tiny'?'txt'","$('pct').className=w?.lv?'txt':K==='pct'?'':K==='tiny'?'txt'")
r("K==='pct'?(w.calc?`，推算 · ${b[1]}`","w?.lv?'，推算':w?.na?'，沒有可靠的大小':K==='pct'?(w.calc?`，推算 · ${b[1]}`")
i=s.index("<p>寫「推算」的沒有人量過");j=s.index("</p>",i)+4;s=s[:i]+NOTE+s[j:]
open(O+'app.js','w').write(s);print(len(s))
