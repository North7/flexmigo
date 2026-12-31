# puts the woman's body into walker/app.js: python v25/app25.py <walker>   (once, on an app.js that does not have it yet)
import sys
p=sys.argv[1].rstrip('/')+'/app.js';s=open(p).read();assert 'const FEM=' not in s
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
rep("const HEAD=`attribute vec4 aJ;","const HEAD=`attribute vec3 aF;uniform float uFem;attribute vec4 aJ;")
rep("vec3 gP=vRest,gN=normal;grip(gP,gN);","vec3 rF=aF*(1e-4*uFem),gP=vRest+rF,gN=normal;grip(gP,gN);")
# below 60 cm and at the joints the skin takes its resting point straight from vRest: her shift has to be added there too (without it her legs below mid-thigh kept his shape, with a step where the two met)
rep("(vRest.y<.60?vRest:gP)+normal*fz*form(","(vRest.y<.60?vRest+rF:gP)+normal*fz*form(")
rep("transformed=keep(vRest,transformed);transformed=hinge(vRest+normal*fz*","transformed=keep(vRest+rF,transformed);transformed=hinge(vRest+rF+normal*fz*")
rep("uHead:{value:1},","uHead:{value:1},uFem:{value:0},")
rep("const wear=/^(skin|tee|shorts)(pre)?$/.exec(kind);","const wear=/^(skin|tee|shorts|ftee|fleg)(pre)?$/.exec(kind);")
rep("if(wear){const w=wear[1],E=w==='skin'?'1.':'vRim';","if(wear){const w=wear[1],fw=w[0]==='f',sk=w==='skin'||fw,E=w==='skin'?'1.':'vRim';")
rep("NOISE+NECK+SOFT+(w==='skin'?'varying float vHid;'+(wear[2]?'':FORM+RELIEF):'varying vec3 vNr;varying float vFold;varying float vRim;')","NOISE+NECK+SOFT+(sk?FEMF:'')+(w==='skin'?'varying float vHid;'+(wear[2]?'':FORM+RELIEF):fw?'const float vFold=.62;':'varying vec3 vNr;varying float vFold;varying float vRim;')")
# her skin is cut where her clothes cover it (6 mm in from their edge), his where the cloth run says so
rep("(w==='skin'?'if(vHid>.5&&uLook<.5&&!(vTint.g>.5&&vRest.y<1.175))discard;float hem=1.;","(w==='skin'?'if(uFem<.5?(vHid>.5&&uLook<.5&&!(vTint.g>.5&&vRest.y<1.175)):(uLook<.5&&max(dTee(vPf,vTint.g),dLeg(vPf,vTint.g))>.006))discard;float hem=1.;")
rep(":`float hem=${E};",":fw?`float hem=${w==='ftee'?'dTee':'dLeg'}(vPf,vTint.g);if(hem<0.)discard;\\n`:`float hem=${E};")
# the light-and-shade stored on the skin was worked out for him in shorts: on her legs it would show as a band that ends where his shorts end, so the leggings do without it
rep("CLOTHF.replace('HEMW',w==='tee'?'.016':'.020').replace('CLOTH',w==='tee'?","(w==='fleg'?CLOTHF.replace('smoothstep(.05,.92,vTint.r)','.88'):CLOTHF).replace('HEMW',w==='tee'?'.016':fw?'.010':'.020').replace('CLOTH',/tee/.test(w)?")
rep("if(w!=='skin')s.vertexShader=s.vertexShader.replace(BEGIN,BEGIN+`","if(!sk)s.vertexShader=s.vertexShader.replace(BEGIN,BEGIN+`")
rep("vHid=float((h>>int(uHid.x))&(h>>int(uHid.y))&1);}'+BENDV.replace('BENDOUT',wear[2]?'':'vNr=normal;vBend=be;')","vHid=float((h>>int(uHid.x))&(h>>int(uHid.y))&1);vPf=aPf*1e-4;}'+BENDV.replace('BENDOUT',wear[2]||fw?'':'vNr=normal;vBend=be;')")
rep("s.vertexShader=(w!=='skin'?CLOTHV:'attribute float aHid;uniform vec2 uHid;varying float vHid;'+FORM)","s.vertexShader=(!sk?CLOTHV:'attribute float aHid;uniform vec2 uHid;varying float vHid;attribute vec3 aPf;varying vec3 vPf;'+FORM)")
rep("(mat3(skinM())*'+(w==='skin'?'nor()':'vNr')+'))","(mat3(skinM())*'+(sk?'nor()':'vNr')+'))")
rep("wear[1]==='tee'?'(.034+.12*uCb.x*(1.-uCb.x))':'.031'","wear[1]==='tee'?'(.034+.12*uCb.x*(1.-uCb.x))':wear[1]==='ftee'?'.029':wear[1]==='fleg'?'.027':'.031'")
rep("function patch(m,cut,kind){",open('v25/fem_glsl.js').read()+"function patch(m,cut,kind){")
a="const child=(out,b,par)=>out[b].p.copy(C0[b]).sub(C0[par]).applyQuaternion(out[par].q).add(out[par].p);\n"
rep(a,a+open('v25/fem_block.js').read())
rep("U.uB.value[b].compose(P[b].p,P[b].q,one).multiply(m4.makeTranslation(-c.x,-c.y,-c.z))}","U.uB.value[b].compose(P[b].p,P[b].q,FEM.on?FEM.S[b]:one).multiply(m4.makeTranslation(-c.x,-c.y,-c.z))}")
rep("  for(let b=0;b<NB;b++){const c=C0[b];U.uB.value[b].compose(P[b].p,P[b].q,FEM.on","  if(FEM.on)FEM.pose(P);\n  for(let b=0;b<NB;b++){const c=C0[b];U.uB.value[b].compose(P[b].p,P[b].q,FEM.on")
rep("RIDE[k]?.(g,at,m.eq,v)","RIDE[k]?.(g,FEM.on&&!FEM.nobar.has(k)?a=>{const r=at(a);return a===m.eq.bar&&Array.isArray(r)&&r.length===2?[r[0]+FEM.db.y,r[1]+FEM.db.z]:r}:at,m.eq,v)")
rep("for(const q of SKIN.shell)q.visible=sk<.998;","for(const q of SKIN.shell)q.visible=sk<.998;if(FEM.geo){const f=FEM.on;for(const i of[1,2]){SKIN.mesh[i].visible&&=!f;SKIN.pre[i].visible&&=!f}for(const q of FEM.wear)q.visible=f&&sk>.002}")
rep("const FX=window.FX={hooks:{},FG};","const FX=window.FX={hooks:{},FG};FX.body=on=>FEM.set(on);if(/[?&]body=f\\b/.test(location.search))FEM.set(true).catch(e=>console.error(e));")
open(p,'w').write(s);print('app.js',len(s))
