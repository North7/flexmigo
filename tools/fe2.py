from pathlib import Path
t=Path('skin_js.py').read_text()
def r(o,n):
    global t
    assert t.count(o)==1,(t.count(o),o[:100]);t=t.replace(o,n)
r("cf(p.y+p.x*cl.w*1.1+p.x*p.x*2.2,.036,7.,p.x+p.z)*.0080","cf(p.y+p.x*(cl.w*1.1+.16)+(vn(vec3(p.x*7.,p.z*7.,3.))-.5)*.10,.043,7.,(p.x+p.z)*.8)*.0085")
r("exp(-pow((rr-.080)/.052,2.))*(.38+.75*el)*cf(th*.10,.031","smoothstep(.030,.065,rr)*exp(-pow((rr-.075)/.055,2.))*(.38+.75*el)*cf(th*.10+rr*.12,.034")
r("mid*exp(-pow((r-.075)/.050,2.))*(.35+.65*abs(cl.x))*cf(th*.09,.027","mid*smoothstep(.020,.060,r)*exp(-pow((r-.070)/.055,2.))*(.28+.72*abs(cl.x))*cf(th*.09+r*.15,.031")
r("tone*=exp(-blood*vec3(.015,.17,.15));tone*=exp(-mel*vec3(.08,.13,.18));","tone*=exp(-blood*vec3(.02,.25,.22));tone*=exp(-mel*vec3(.11,.17,.23));")
r("mix(vec3(1.),vec3(.50,.72,.80),sub)","mix(vec3(1.),vec3(.58,.72,.77),sub)")
Path('skin_js.py').write_text(t)
