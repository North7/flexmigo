from pathlib import Path
t=Path('skin_js.py').read_text()
def r(o,n):
    global t
    assert t.count(o)==1,(t.count(o),o[:100]);t=t.replace(o,n)
r("H+=away*exp","H+=smoothstep(0.,.05,ax)*away*exp") if "H+=away*exp" in t else r("H+=away*smoothstep(.030,.065,rr)","H+=smoothstep(0.,.05,ax)*away*smoothstep(.030,.065,rr)")
r("H+=bk*exp(-s*s/.0020)","H+=mid*bk*exp(-s*s/.0020)")
r("H+=bk*F*exp(-s*s/.0022)","H+=mid*bk*F*exp(-s*s/.0022)")
r("tone*=exp(-blood*vec3(.02,.25,.22));tone*=exp(-mel*vec3(.11,.17,.23));","tone*=exp(-blood*vec3(.015,.19,.17));tone*=exp(-mel*vec3(.09,.14,.19));")
r("tone*=1.+rl.y*vec3(.08,.13,.15);","tone*=1.+rl.y*vec3(.045,.08,.09);")
r("base*pow(fr,2.5)*.35;","base*pow(fr,2.5)*.14;if(!gl_FrontFacing)c=base*mix(.30,.62,uDay);")
r("['skin','shorts','tee'].forEach((name,i)=>{out.pre.push(add(patch(new T.MeshBasicMaterial({colorWrite:false,transparent:true}),cut,name+'pre'),4+i*2));out.mesh.push(add(patch(new T.MeshBasicMaterial({transparent:true,depthWrite:false}),cut,name),5+i*2))});",
"['skin','shorts','tee'].forEach((name,i)=>{const side=i?T.DoubleSide:T.FrontSide;out.pre.push(add(patch(new T.MeshBasicMaterial({colorWrite:false,transparent:true,side,forceSinglePass:true}),cut,name+'pre'),4+i*2));out.mesh.push(add(patch(new T.MeshBasicMaterial({transparent:true,depthWrite:false,side,forceSinglePass:true}),cut,name),5+i*2))});")
r("vec3 n=normalize(vN2),v=normalize(vP2);\n // slack folds","vec3 n=normalize(vN2),v=normalize(vP2);if(!gl_FrontFacing)n=-n;\n // slack folds")
Path('skin_js.py').write_text(t)
