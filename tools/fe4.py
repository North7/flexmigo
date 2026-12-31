from pathlib import Path
t=Path('skin_js.py').read_text()
def r(o,n):
    global t
    assert t.count(o)==1,(t.count(o),o[:100]);t=t.replace(o,n)
r("27.+sd+2.*step(0.,n.z)","27.+sd")
r("float r=length(vec2(ax-.012,p.y-.800)),th=atan(p.y-.800,ax-.012);","float r=length(vec2(ax,p.y-.800)),th=atan(p.y-.800,ax+.002);")
r("if(hem<0.)discard;","if(hem<${w!=='skin'&&wear[2]?'fwidth(hem)':'0.'})discard;")
Path('skin_js.py').write_text(t)
