# 練伴 Flexmigo marks, second round. 64x64, two inks: currentColor and var(--hot); var(--cut) is the ground
import math
R=lambda v:('%.2f'%v).rstrip('0').rstrip('.')
def fibres():
    o=''
    for k in range(-2,3):
        b=k*10.5;t=3.1-.35*abs(k);l,r=32+2*(b-t),32+2*(b+t)
        o+='<path fill="%s" d="M32 3Q%s 32 32 61Q%s 32 32 3Z"/>'%('var(--hot)' if k==1 else 'currentColor',R(l),R(r))
    return '<g transform="rotate(32 32 32)">'+o+'</g>'
def scan():
    o='';y=3
    for w,gap,hot in((13,0,0),(18,0,0),(14,1.6,0),(40,0,0),(54,0,1),(50,0,1),(38,0,0),(30,0,0),(27,0,0),(31,0,0)):
        o+='<rect x="%s" y="%s" width="%s" height="4" rx="2" fill="%s"/>'%(R(32-w/2),R(y),w,'var(--hot)' if hot else 'currentColor');y+=5.9+gap
    return o
def ring():
    p=lambda cx,a:(cx+17*math.cos(math.radians(a)),32+17*math.sin(math.radians(a)))
    def arc(cx,a,b):
        x0,y0=p(cx,a);x1,y1=p(cx,b);return 'M%s %sA17 17 0 %d 1 %s %s'%(R(x0),R(y0),(b-a)%360>180,R(x1),R(y1))
    L,Q=24,40;w='stroke-width="7.500"';k='stroke="var(--cut)" stroke-width="12"'
    # left ring passes over at the top, right ring over at the bottom: really linked
    return '<g fill="none" transform="rotate(-32 32 32)"><circle cx="24" cy="32" r="17" stroke="currentColor" %s/><path %s d="%s"/><circle cx="40" cy="32" r="17" stroke="var(--hot)" %s/><path %s d="%s"/><path stroke="currentColor" %s d="%s"/></g>'%(w,k,arc(Q,82,154),w,k,arc(L,262,334),w,arc(L,255,341))
M={
'A':'<g fill="none" stroke-width="8.500"><path stroke="currentColor" d="M12 60V31A24 24 0 0 1 36 7H60"/><path stroke="var(--hot)" d="M25.500 60V43.500A13 13 0 0 1 38.500 30.500H53"/></g>',
'B':ring(),'C':fibres(),'D':scan()}
N={'A':('雙軌 F','兩條軌道並行，合成字母 F'),'B':('相扣','兩個環扣在一起，就是練伴'),'C':('纖維','繃緊的肌纖維，亮的那條在出力'),'D':('掃描','一層層掃出人形，亮的那層是胸')}
# drawn wordmark: one line width, the x is two strokes crossing
W='''<svg class="wm" viewBox="-3 5 175 48" aria-label="Flexmigo"><g fill="none" stroke="currentColor" stroke-width="4.600"><path d="M15 10H12A6 6 0 0 0 6 16V40M0 22H14M22 8V40"/><path d="M30 30H48V28A8 8 0 0 0 40 20H38A8 8 0 0 0 30 28V32A8 8 0 0 0 38 40H47"/><path d="M71 20L54 40"/><path d="M79 40V28A8 8 0 0 1 87 20H87.500A7.500 7.500 0 0 1 95 27.500V40M95 27.500A7.500 7.500 0 0 1 102.500 20H103A8 8 0 0 1 111 28V40"/><path d="M119 20V40"/><path d="M145 20V42A8 8 0 0 1 137 50H129M145 28A8 8 0 0 0 137 20H135A8 8 0 0 0 127 28V32A8 8 0 0 0 135 40H137A8 8 0 0 0 145 32"/><rect x="153" y="20" width="18" height="20" rx="8"/><path stroke="var(--hot)" d="M54 20L71 40"/></g><circle cx="119" cy="12" r="2.900" fill="currentColor"/></svg>'''
if __name__=='__main__':
    for k,v in M.items():open(k+'.svg','w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" color="#ede9e2">'+v.replace('var(--hot)','#ff8a3d').replace('var(--cut)','#131312')+'</svg>')
    s='''<!doctype html><meta charset=utf-8><title>logo</title><style>body{margin:0;background:#131312;color:#ede9e2;font:15px "Inter Tight","Noto Sans TC","PingFang TC",sans-serif;width:1200px}
.r{display:grid;grid-template-columns:1fr 1fr}.c{display:grid;grid-template-columns:330px 270px;height:350px;border-bottom:1px solid #ffffff14}.d{--hot:#ff8a3d;--cut:#131312;display:grid;place-content:center;justify-items:center;gap:20px}.d>svg:first-child{width:150px;height:150px}
.l{background:#ece8df;color:#24211d;--hot:#c8480c;--cut:#ece8df;display:grid;place-content:center;justify-items:center;gap:20px}.w{display:flex;align-items:center;gap:10px;font-weight:700;font-size:20px}.w .g{width:34px}.wm{height:34px}.d .wm{height:36px}
.ic{width:84px;height:84px;border-radius:20px;background:#131312;color:#ede9e2;--hot:#ff8a3d;--cut:#131312;display:grid;place-items:center}.ic svg{width:54px}.s{display:flex;align-items:center;gap:16px}.xs{width:22px}.t{position:absolute;padding:14px 20px;color:#a39d94;font-size:14px}.t b{color:#ede9e2;font-size:18px;margin-right:10px}</style><div class=r>'''
    for k,v in M.items():
        g='<svg class=g viewBox="0 0 64 64">'+v+'</svg>';s+=f'<div><div class=t><b>{k}　{N[k][0]}</b>{N[k][1]}</div><div class=c><div class=d>{g}{W}</div><div class=l><div class=s><div class=ic>{g}</div><svg class=xs viewBox="0 0 64 64">{v}</svg></div><div class=w>{g}練伴{W}</div></div></div></div>'
    open('compare.html','w').write(s+'</div>')
