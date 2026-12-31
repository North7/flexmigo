from pathlib import Path
t=Path('skin_js.py').read_text()
def r(o,n,c=1):
    global t
    assert t.count(o)==c,(t.count(o),o[:100]);t=t.replace(o,n)
r("(cells(p*330.)-.72)*1.25","(cells(p*520.)-.72)*.62")
r("(cells(p*860.+7.)-.72)*.75","(cells(p*1150.+7.)-.72)*.55")
r("smoothstep(.0007,.0022,px),m2","smoothstep(.0006,.0016,px),m2")
r("smoothstep(rr*.6,rr+px,dd))*step(.0,1.)*.8)","smoothstep(rr*.4,rr+px,dd))*.55)")
r("vec3(.94,.895,.85),sun)","vec3(.955,.905,.875),sun)")
Path('skin_js.py').write_text(t)
