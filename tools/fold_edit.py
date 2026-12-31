from pathlib import Path
t=Path('skin_js.py').read_text()
def r(o,n):
    global t
    assert t.count(o)==1,(t.count(o),o[:100]);t=t.replace(o,n)
# ---- cloth folds, shared by both shader stages
r("const SKINF=`{","""// ---------- cloth folds, in metres of the resting body: the same height pushes the surface out and tilts its light. cl = hip bend, arm lift, trunk bend, trunk twist right now; an estimate of how cloth gathers, not a cloth simulation.
const FOLD=`varying vec4 vCl;varying vec3 vNr;
float cf(float s,float sp,float seed,float t){s+=(vn(vec3(t*15.,s*9.,seed))-.5)*sp*1.3;float x=s/sp,i=floor(x+.5),c=cos((x-i)*3.14159);return c*c*mix(1.,c*c,.55)*(.35+.65*fract(sin(i*12.99+seed)*437.5))*smoothstep(.24,.62,vn(vec3(t*12.+i*5.3,i*2.7,seed+4.)));}
float foldS(vec3 p,vec3 n,vec4 cl){float sd=sign(p.x),ax=abs(p.x),F=max(cl.x,0.),E=max(-cl.x,0.),fr=smoothstep(-.2,.5,n.z),bk=smoothstep(.2,-.5,n.z),H=0.,mid=smoothstep(0.,.03,ax);
 vec2 d=vec2(.832,.555),q=vec2(ax-.02,p.y-.845);float s=dot(q,vec2(-d.y,d.x)),t=dot(q,d);
 H+=mid*fr*exp(-s*s/.0036)*smoothstep(-.02,.03,t)*(.20+F*.95)*cf(s+F*.012,.028,3.+sd,t)*.0085;
 float r=length(vec2(ax-.012,p.y-.800)),th=atan(p.y-.800,ax-.012);
 H+=mid*exp(-pow((r-.075)/.050,2.))*(.35+.65*abs(cl.x))*cf(th*.09,.027,13.+sd,r)*.0060*(fr+.7*bk);
 s=p.y-.795;H+=bk*exp(-s*s/.0020)*(1.-F)*(.45+E)*cf(s+ax*.18-E*.01,.023,23.+sd,p.x)*.0065;
 th=atan(p.z,ax-.085);H+=smoothstep(.80,.61,p.y)*smoothstep(3.05,2.5,abs(th))*cf(th*.075+cl.x*.012,.052,33.+sd,p.y*.5)*.0070*(1.-.6*F*fr);
 s=p.y-.655;H+=bk*F*exp(-s*s/.0022)*cf(s,.022,43.+sd,p.x)*.0060;
 return H*smoothstep(.945,.905,p.y);}
float foldT(vec3 p,vec3 n,float arm,vec4 cl){float sd=sign(p.x),ax=abs(p.x),el=cl.y,b=1.-arm,fr=smoothstep(-.2,.5,n.z),bk=smoothstep(.2,-.5,n.z),H=0.;
 float env=smoothstep(.945,.985,p.y)*smoothstep(1.20,1.07,p.y);
 H+=b*env*(.42+.4*abs(cl.w)+fr*max(cl.z,0.)*.9+bk*max(-cl.z,0.)*.6)*cf(p.y+p.x*cl.w*1.1+p.x*p.x*2.2,.036,7.,p.x+p.z)*.0080;
 H+=b*smoothstep(1.24,1.00,p.y)*abs(n.z)*cf(p.x+cl.w*.02,.056,17.+step(0.,n.z),p.y*.5)*.0050;
 vec2 q=vec2(.158-ax,p.y-1.315);float rr=length(q),th=atan(q.y,q.x),away=smoothstep(3.0,2.3,abs(th));
 H+=away*exp(-pow((rr-.080)/.052,2.))*(.38+.75*el)*cf(th*.10,.031,27.+sd+2.*step(0.,n.z),rr)*.0075*smoothstep(1.47,1.42,p.y);
 float s=ax-.155;H+=el*exp(-s*s/.0012)*smoothstep(1.375,1.41,p.y)*smoothstep(.1,.7,n.y)*cf(s,.021,37.+sd,p.z)*.0060;
 H+=smoothstep(.25,.75,arm)*smoothstep(1.35,1.31,p.y)*(.5+.6*el)*cf(p.y+ax*.45,.029,47.+sd,p.z*1.4+p.x)*.0055;
 return H*smoothstep(.0,.012,neck(p));}\\n`;
const SKINF=`{""")
# neck() lives in the fragment block; the vertex stage needs it too
i=t.index("const SOFT=`float neck(vec3 p)");j=t.index("\nvarying float vUp;",i)
nk=t[i+len("const SOFT=`"):j]
t=t[:i]+"const NECK=`"+nk+"\\n`;\nconst SOFT=`"+t[j+1:]
r("NOISE+SOFT+(w==='skin'&&!wear[2]?RELIEF:'')","NOISE+NECK+SOFT+(w==='skin'?(wear[2]?'':RELIEF):wear[2]?'':FOLD)")
r("transformed+=normalize(mat3(skinM())*normal)*(${OFF});}`);","""int L=vRest.x>0.?0:9;vec3 ty=uB[3+L][1].xyz,py=uB[0][1].xyz,pz=uB[0][2].xyz,cy=uB[1][1].xyz;vNr=normal;
    vCl=vec4(clamp(atan(-dot(ty,pz),dot(ty,py))/1.7,-1.,1.),clamp(acos(clamp(dot(normalize(uB[8+L][1].xyz),normalize(cy)),-1.,1.))/1.6,0.,1.),clamp(atan(dot(cy,pz),dot(cy,py))/.5,-1.,1.),clamp(dot(uB[1][0].xyz,pz)*3.,-1.,1.));
    transformed+=normalize(mat3(skinM())*normal)*(${OFF}+${w==='tee'?'foldT(vRest,normal,arm,vCl)':'foldS(vRest,normal,vCl)'});}`);""")
r("s.vertexShader=(BEND?'varying vec3 vNr;varying vec3 vBend;':'')+","s.vertexShader=(w!=='skin'?NOISE+NECK+FOLD:'')+(BEND?'varying vec3 vNr;varying vec3 vBend;':'')+")
r("CLOTHF.replace('CLOTH',","CLOTHF.replace('FOLDH',w==='tee'?'foldT(vRest,normalize(vNr),vTint.g,vCl)':'foldS(vRest,normalize(vNr),vCl)').replace('CLOTH',")
r("float f0=vn(q)+.5*vn(q*2.1+7.),sl=mix(.0030,.0016,smoothstep(1.02,1.24,vRest.y));","float f0=vn(q)+.5*vn(q*2.1+7.),sl=mix(.0014,.0010,smoothstep(1.02,1.24,vRest.y)),FH0=FOLDH;")
r("dt=dot(sx,r1);n=normalize(abs(dt)*n-sign(dt)*(dFdx(f0)*r1+dFdy(f0)*r2)*sl*-1.);","dt=dot(sx,r1),fh=f0*sl+FH0*1.25;n=normalize(abs(dt)*n-sign(dt)*(dFdx(fh)*r1+dFdy(fh)*r2));")
r("base*=1.-.20*(smoothstep(.0145","base*=.93+clamp(FH0*38.,0.,.16);base*=1.-.20*(smoothstep(.0145")
# ---- skin: closer to the real thing
r("float m1=1.-smoothstep(.00045,.0013,px),m2=1.-smoothstep(.0002,.00060,px),h=0.;","float m1=1.-smoothstep(.0007,.0022,px),m2=1.-smoothstep(.0002,.00065,px),h=0.;")
r("cells(p*330.))-.8)*.55","cells(p*330.))-.8)*.75")
r("float H=-rl.x*.00105+rl.y*.000075+(vn(vRest*75.)+.5*vn(vRest*160.)-.75)*.00030;","""vec3 vq=vRest*vec3(30.,11.,30.);vq+=(vn(vRest*22.)-.5)*1.5;float vz=max(am0*smoothstep(1.10,1.02,vRest.y)*smoothstep(.760,.80,vRest.y),(1.-am0)*smoothstep(.135,.10,vRest.y)*smoothstep(.0,.6,vNr.y+vNr.z)*step(vRest.z,.12));
  vein=vz*smoothstep(.060,.0,abs(vn(vq)-.5))*smoothstep(.35,.6,vn(vRest*13.+9.));
  float H=-rl.x*.00115+rl.y*.000115+(vn(vRest*75.)+.5*vn(vRest*160.)-.75)*.00042+vein*.00045;n0=n;""")
r("vec3 rl=relief(px,am0);","vec3 rl=relief(px,am0),n0=n;float vein=0.;")
a=t.index(" // colour is never one flat coat");b=t.index(" tone*=mix(vec3(1.),vec3(.80,.60,.54)",a)
t=t[:a]+""" // two pigments, as in real skin: blood gives red patches, melanin gives brown ones. Sun side a little darker, inner side paler; a few small moles; veins faint and cool
 float sdx=sign(vRest.x),sun=smoothstep(-.5,.6,mix(vNr.z*.5+vNr.x*sdx*.6,vNr.x*sdx*.8-vNr.z*.2,arm)),near=1.-smoothstep(.0008,.0030,px);
 float blood=(vn(vRest*21.+3.)-.5)*.9+(vn(vRest*58.+5.)-.5)*.8+(vn(vRest*150.)-.5)*.7*near,mel=(vn(vRest*13.+11.)-.5)*.8+(vn(vRest*95.+2.)-.5)*.6+(vn(vRest*430.)-.5)*.8*near;
 tone*=mix(vec3(1.05,1.06,1.07),vec3(.94,.895,.85),sun);tone*=exp(-blood*vec3(.015,.17,.15));tone*=exp(-mel*vec3(.08,.13,.18));
 {vec3 g=vRest*26.,b=floor(g),h=h33(b+3.);float dd=length(g-b-.25-.5*h)/26.,rr=.0006+.0009*h.y;tone*=mix(vec3(1.),vec3(.52,.38,.32),step(h.x,.035)*(1.-smoothstep(rr*.6,rr+px,dd))*step(.0,1.)*.8);}
 tone*=mix(vec3(1.),vec3(.86,.955,.99),vein*.8);
"""+t[b:]
r("tone*=1.+rl.y*vec3(.05,.08,.09);","tone*=1.+rl.y*vec3(.08,.13,.15);")
r("vec3 c=tone*softL(n,v,ao*(1.-.42*clamp(sh,0.,1.)),1.);c+=vec3(1.,.93,.86)*(glow(n,v,9.)*.045+glow(n,v,38.)*(.035+.03*rl.z))*ao*(1.-.5*clamp(rl.x,0.,1.));",
"""float as=ao*(1.-.42*clamp(sh,0.,1.));
 // light spreads inside skin: red blurs the relief most, blue least; two layers of shine, broken up by the pores
 vec3 lt=vec3(softL(normalize(mix(n0,n,.40)),v,as,1.).r,softL(normalize(mix(n0,n,.80)),v,as,.85).g,softL(n,v,as,.75).b);
 vec3 c=tone*lt;float gl=(.75+.5*vn(vRest*210.))*(1.+rl.y*.5);
 c+=vec3(1.,.95,.90)*(glow(n0,v,8.)*.040+glow(n,v,26.)*.060*gl+glow(n,v,90.)*.055*gl*rl.z)*ao*(1.-.6*clamp(rl.x,0.,1.))*(1.+1.5*pow(fr,3.));""")
Path('skin_js.py').write_text(t)
