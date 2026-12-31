from pathlib import Path
t=Path('skin_js.py').read_text()
def r(o,n,c=1):
    global t
    assert t.count(o)==c,(t.count(o),o[:100]);t=t.replace(o,n)
r("H+=b*env*(.42+.4*abs(cl.w)","H+=b*env*(.32+.5*abs(cl.w)")
r("cf(p.y+p.x*(cl.w*1.1+.16)+(vn(vec3(p.x*7.,p.z*7.,3.))-.5)*.10,.043,7.,(p.x+p.z)*.8)","cf(p.y+p.x*(cl.w*1.5+.08+.30*n.z)+(vn(vec3(p.x*9.,p.y*6.,p.z*9.+3.))-.5)*.17,.044,7.,(p.x+p.z)*1.25)")
Path('skin_js.py').write_text(t)
