from pathlib import Path
t=Path('skin_js.py').read_text()
def r(o,n,c=1):
    global t
    assert t.count(o)==c,(t.count(o),o[:100]);t=t.replace(o,n)
a=t.index("// furrows between the small islands");b=t.index("// x = depth of the folds",a)
t=t[:a]+"""// small rounded mounds that melt into each other: a sharp-edged pattern reads as reptile skin (idea from the open "Nobody" portrait, written anew here)
float cells(vec3 p){vec3 b=floor(p-.5),f=p-b;float a=0.;for(int i=0;i<8;i++){vec3 g=vec3(float(i&1),float((i>>1)&1),float((i>>2)&1)),r=g+.10+.80*h33(b+g)-f;a+=exp(-9.*dot(r,r));}return 1.+log(a+1e-4)*.30;}
"""+t[b:]
r("(smoothstep(0.,.34,cells(p*330.))-.8)*.75","(cells(p*330.)-.72)*1.25")
r("(smoothstep(0.,.34,cells(p*860.+7.))-.8)*.5","(cells(p*860.+7.)-.72)*.75")
r("tone*=exp(-blood*vec3(.015,.19,.17));tone*=exp(-mel*vec3(.09,.14,.19));","tone*=exp(-blood*vec3(.070,.205,.158));tone*=exp(-mel*vec3(.082,.122,.190));")
r("mix(vec3(.560,.335,.232),vec3(.735,.480,.352),uDay)","mix(vec3(.550,.322,.220),vec3(.730,.456,.326),uDay)",2)
r("glow(n,v,26.)*.060*gl","glow(n,v,26.)*.080*gl")
Path('skin_js.py').write_text(t)
e=Path('edit9.py').read_text()
o="皮膚的毛孔和細紋是程式畫的；"
assert e.count(o)==1
e=e.replace(o,"皮膚的毛孔、細紋和膚色是程式畫的；").replace("關節皺摺跟著當下的關節角度變深變淺，位置和深淺是推估。","關節和衣服的皺摺跟著當下的動作變深變淺，位置和深淺是推估。")
Path('edit9.py').write_text(e)
