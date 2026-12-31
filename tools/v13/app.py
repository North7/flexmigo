import sys,shutil,re;sys.path[:0]=['v13'];from lib import *
O=sys.argv[1].rstrip('/')+'/';B='v13/before/';K=json.load(open(B+'walk.json'));buf=open(B+'body.bin','rb').read();0
h=np.round(255*np.load('v13/tuck.npz')['h']).astype('u1')
def enc(blob,a):
    a=np.ascontiguousarray(a);n=len(a);raw=a.tobytes();st=len(raw)//n;q=bytes(mo.encode_vertex_buffer(np.frombuffer(raw,'<f4'),n,st));assert np.asarray(mo.decode_vertex_buffer(n,st,q)).tobytes()[:len(raw)]==raw;r=[len(blob),len(q),st];blob.extend(q+b'\0'*(-len(q)%4));return r
Q=np.load('v13/lat.npz');bl=bytearray();o=0
for L in K['layers']:
    c=rd(buf,L,'c').copy();print('spare byte now',np.unique(c[:,3])[:5]);c[:,3]=h[o:o+L['count']];o+=L['count']
    for k,v in list(L.items()):
        if k=='c':L[k]=enc(bl,c)
        elif k in'jw':L[k]=enc(bl,Q[k.upper()][o-L['count']:o])
        elif isinstance(v,list):L[k]=[len(bl)]+v[1:];bl.extend(buf[v[0]:v[0]+v[1]]+b'\0'*(-v[1]%4))
open(O+'body.bin','wb').write(bl);json.dump(K,open(O+'walk.json','w'),separators=(',',':'),ensure_ascii=False)
s=open(B+'app.js').read()
def sub(a,b):
    global s;assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
sub("uKeep:{value:0},","uKeep:{value:0},uTuck:{value:0},uOut:{value:-.5},")
sub("attribute float aId;uniform float uSkin;","attribute float aId;attribute float aTuck;uniform float uTuck;uniform float uOut;uniform float uSkin;")
sub(".replace('#include <begin_vertex>',BEGIN);\n",".replace('#include <begin_vertex>',BEGIN);\n  // what the standing body keeps under its outer muscles steps back in depth, so a sliding shoulder blade cannot push the deep layer through them\n  if(/^(bone|flesh|glass|ink|pick|glow)$/.test(kind))s.vertexShader=s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>\\n{float k=aTuck*uTuck*smoothstep(-.004,.004,vRest.x-uOut);if(k>0.){vec4 q=projectionMatrix*vec4(mvPosition.xy,mvPosition.z-k,1.);gl_Position.z=q.z/q.w*gl_Position.w;}}`);\n")
sub("const col=dec('c');for(let i=0;i<L.count;i++)col[i*4+3]=","const col=dec('c'),tu=new Uint8Array(L.count);for(let i=0;i<L.count;i++)tu[i]=col[i*4+3];g.setAttribute('aTuck',new T.BufferAttribute(tu,1,true));for(let i=0;i<L.count;i++)col[i*4+3]=")
sub("l.mesh.visible=l.pick.visible=l.on=on}","l.mesh.visible=l.pick.visible=l.on=on}U.uOut.value=LAYERS[2].cut.value;")
sub("uTuck:{value:0}","uTuck:{value:.045}")
# seated row: the seat comes up to the body, the foot plates lie flat against the soles
sub("pad,g,0,.336,-.08),Math.PI/2)","pad,g,0,.366,-.08),Math.PI/2)")
sub("dark,g,0,.287,-.08)","dark,g,0,.317,-.08)")
sub("bar([0,.255,-.30],[0,.255,.60],.07,.06,frameM,g);bar([0,.23,-.24],[0,.05,-.24],.06,.06,frameM,g);bar([0,.23,.60],[0,.05,.60],.06,.06,frameM,g)","bar([0,.285,-.30],[0,.285,.66],.07,.06,frameM,g);bar([0,.26,-.24],[0,.05,-.24],.06,.06,frameM,g);bar([0,.26,.60],[0,.05,.60],.06,.06,frameM,g)")
a=s.index("bar([-.13,.27,.66],[.13,.27,.66]");b=s.index("\n",a)
s=s[:a]+"bar([-.185,.27,.66],[.185,.27,.66],.05,.05,frameM,g);for(const s of[-1,1]){turn(mesh(slab(.135,.28,.022,.02,.004),rub,g,s*.163,.3775,.7057),Math.PI/4);bar([s*.163,.27,.66],[s*.163,.362,.714],.04,.03,frameM,g)}"+s[b:]
open(O+'app.js','w').write(s)

for m in sys.argv[2:]:
    if m=='row':shutil.copy('v13/row.json',O+'row.json');continue
    j=json.load(open(B+m+'.json'));j.update(json.load(open('v13/mov/%s.json'%m)));j['cloth']=json.load(open('v11/mov/%s.cloth.json'%m));json.dump(j,open(O+m+'.json','w'),separators=(',',':'));shutil.copy('v11/mov/%s.bin'%m,O+m+'.bin')
