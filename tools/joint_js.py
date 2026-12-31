# joints: real relief of the bones under the skin (moves the surface and its light), deeper folds, right side of the hand
import sys,json
S=sys.argv[1];a=open(S+'/app.js').read()
def r(o,n,c=1):
    global a;assert a.count(o)==c,(a.count(o),o[:90]);a=a.replace(o,n)
m0=json.load(open('v8/meta.json'))['skin'];m1=json.load(open('v8/meta2.json'))['skin'];r(json.dumps(m0,separators=(',',':')),json.dumps(m1,separators=(',',':')));open(S+'/skin.bin','wb').write(open('v8/skin2.bin','rb').read())
r("// ---------- skin relief, in metres of the resting body.","""// ---------- what lies under the skin at the joints, in metres of the resting body: kneecap, ankle bones, point of the elbow, knuckles, tendons and the hollows beside them.
// Places were read off this body's own surface; heights are estimates from anatomy, not a scan. The same height moves the surface and tilts its light. b = bend of knee or elbow, ankle, toes.
const FORM=`float bp(vec3 d,vec3 r){d/=r;return exp(-dot(d,d));}
float cp(vec3 p,vec3 a,vec3 b,float r){vec3 e=b-a;p-=a;p-=e*clamp(dot(p,e)/dot(e,e),0.,1.);return exp(-dot(p,p)/(r*r));}
float c2(vec2 p,vec2 a,vec2 b,float r){vec2 e=b-a;p-=a;p-=e*clamp(dot(p,e)/dot(e,e),0.,1.);return exp(-dot(p,p)/(r*r));}
float form(vec3 p,vec3 n,float arm,vec3 b){vec3 q=vec3(abs(p.x),p.y,p.z);float h=0.,k=b.x;
 if(arm<.5){
  if(q.y>.36&&q.y<.60){vec3 d=(q-vec3(.078,.492,.050))/vec3(.0225,.0255,.030);float e=dot(d,d);h+=.0056*exp(-e*e)*(1.-.40*k);
   h-=.0032*(1.-.3*k)*(bp(q-vec3(.049,.488,.040),vec3(.010,.021,.016))+bp(q-vec3(.107,.488,.036),vec3(.010,.021,.016)));
   h+=.0024*(.6+.6*k)*cp(q,vec3(.079,.470,.046),vec3(.080,.432,.031),.0075)-.0016*(bp(q-vec3(.061,.456,.034),vec3(.008,.012,.012))+bp(q-vec3(.098,.456,.032),vec3(.008,.012,.012)));
   h+=.0040*bp(q-vec3(.080,.424,.029),vec3(.011,.012,.020))-.0026*(1.-k)*bp(q-vec3(.080,.528,.060),vec3(.018,.009,.020));
   h+=.0040*bp(q-vec3(.044,.527,.036),vec3(.015,.022,.020))+.0022*bp(q-vec3(.112,.545,.035),vec3(.014,.024,.020))+.0032*k*(bp(q-vec3(.055,.470,.036),vec3(.014))+bp(q-vec3(.103,.470,.034),vec3(.014)));
   h+=(.5+.5*k)*(.0032*cp(q,vec3(.046,.575,-.040),vec3(.041,.460,-.050),.0070)+.0036*cp(q,vec3(.116,.575,-.036),vec3(.122,.460,-.040),.0065))-.0038*bp(q-vec3(.082,.490,-.063),vec3(.019,.026,.020));}
  else if(q.y<.20){h+=.0066*bp(q-vec3(.1125,.066,-.012),vec3(.016,.0150,.0125))+.0060*bp(q-vec3(.0550,.080,-.001),vec3(.014,.0150,.0135));
   h-=.0046*bp(q-vec3(.0955,.080,-.037),vec3(.012,.028,.011))+.0044*bp(q-vec3(.0625,.084,-.036),vec3(.012,.028,.011))+.0020*(bp(q-vec3(.114,.044,-.012),vec3(.012,.008,.016))+bp(q-vec3(.052,.057,.0),vec3(.012,.008,.015)))+.0024*bp(q-vec3(.104,.083,.022),vec3(.011));
   h+=.0026*cp(q,vec3(.077,.16,-.053),vec3(.076,.055,-.057),.0065);
   float t=smoothstep(.15,.6,n.y)*smoothstep(.140,.110,q.z);if(t>0.){vec2 g=q.xz,s=vec2(.088,.046);h+=t*(.0011+.0012*b.z)*(c2(g,vec2(.080,.040),vec2(.062,.125),.0032)*1.3+c2(g,s,vec2(.083,.122),.0026)+c2(g,s,vec2(.100,.115),.0026)+c2(g,s,vec2(.115,.105),.0026)+.8*c2(g,s,vec2(.128,.092),.0026));}}
 }else if(q.y>1.05){h+=.0054*(.8+.35*k)*bp(q-vec3(.205,1.124,-.038),vec3(.0105,.0150,.016))-.0034*(bp(q-vec3(.187,1.127,-.033),vec3(.008,.015,.010))+bp(q-vec3(.226,1.123,-.026),vec3(.009,.014,.011)));
  h+=.0050*bp(q-vec3(.1625,1.131,-.010),vec3(.012))+.0028*bp(q-vec3(.2425,1.134,-.001),vec3(.013))+.0026*bp(q-vec3(.234,1.128,.028),vec3(.013,.032,.015));
  h+=.0020*(.4+k)*cp(q,vec3(.207,1.175,.046),vec3(.212,1.122,.041),.0060)-.0024*bp(q-vec3(.209,1.114,.041),vec3(.014,.012,.014));}
 else if(q.y<.97){float pa=smoothstep(-.1,.5,n.z),dr=smoothstep(.1,-.5,n.z);vec2 g=q.xy;
  h+=.0046*bp(q-vec3(.2335,.904,.020),vec3(.0090,.0105,.010))+.0018*bp(q-vec3(.277,.893,.040),vec3(.010));
  h+=pa*smoothstep(.875,.895,q.y)*(.0015*c2(g,vec2(.249,.97),vec2(.253,.895),.0028)+.0012*c2(g,vec2(.258,.97),vec2(.261,.897),.0026));
  h+=.0036*(bp(q-vec3(.293,.808,.0485),vec3(.0085,.0105,.010))+bp(q-vec3(.271,.806,.0450),vec3(.0085,.0105,.010))+bp(q-vec3(.248,.806,.0475),vec3(.0080,.0100,.010))+.9*bp(q-vec3(.226,.806,.0550),vec3(.0075,.0095,.010)));
  h-=.0026*(bp(q-vec3(.2820,.800,.048),vec3(.0045,.013,.010))+bp(q-vec3(.2595,.800,.047),vec3(.0045,.013,.010))+bp(q-vec3(.2370,.800,.052),vec3(.0045,.013,.010)));
  vec2 s=vec2(.258,.890);h+=dr*smoothstep(.790,.806,q.y)*.0012*(c2(g,s,vec2(.293,.812),.0027)+c2(g,s,vec2(.271,.810),.0027)+c2(g,s,vec2(.248,.810),.0027)+.8*c2(g,s,vec2(.226,.810),.0025));
  h+=.0014*(bp(q-vec3(.297,.765,.077),vec3(.0075))+bp(q-vec3(.269,.764,.078),vec3(.0075))+bp(q-vec3(.244,.768,.080),vec3(.0070))+bp(q-vec3(.2225,.786,.081),vec3(.0065)));
  h+=.0007*(bp(q-vec3(.301,.7565,.102),vec3(.006))+bp(q-vec3(.2716,.7515,.112),vec3(.006))+bp(q-vec3(.2464,.7635,.108),vec3(.006))+bp(q-vec3(.2242,.785,.0985),vec3(.0055)));}
 return h;}
`;
// how far each joint is bent right now, 0 straight .. 1 folded; ankle and toes carry a sign
const BENDV=`{int L=vRest.x>0.?0:9;mat3 a=mat3(uB[3+L]),b=mat3(uB[5+L]),f=mat3(uB[6+L]),t=mat3(uB[7+L]),h=mat3(uB[8+L]),u=mat3(uB[9+L]);
 vec3 be=vec3(aC.g>127.?smoothstep(.12,1.5,acos(clamp(dot(h[1],u[1]),-1.,1.))):smoothstep(.12,1.6,acos(clamp(dot(a[1],b[1]),-1.,1.))),clamp(dot(b[1],f[2])*1.7,-1.,1.),clamp(dot(f[1],t[2])*2.4,0.,1.));BENDOUT
 if(vRest.y<.60||aC.g>127.&&vRest.y<1.20)transformed=(skinM()*vec4(vRest+normal*form(vRest,normal,aC.g/255.,be),1.)).xyz;}`;
// ---------- skin relief, in metres of the resting body.""")
# folds: a soft wide valley under every line, so the skin between two lines rises like a small roll
r("return ln((x-i)*sp,w,px)*(.45+.55*fract","float q=(x-i)/.34;return (ln((x-i)*sp,w,px)+.45*exp(-q*q)*smoothstep(sp*.5,sp*.2,px))*(.45+.55*fract")
r("clamp((t-.004)/.022,-1.,1.),.0068,.0009,5.,px)*.42*(.30+.70*","clamp((t-.004)/.022,-1.,1.),.0068,.0009,5.,px)*.60*(.30+.70*")
r("*9.,.0052,.0009,17.,px)*.62;}","*9.,.0052,.0009,17.,px)*.80;}")
a_=a.index(" // wrist: two or three lines");b_=a.index(" // ankle: folds in front");a=a[:a_]+""" // wrist: two or three lines that never leave. At rest the palm looks forward
 s=vRest.y-.893;float palm=smoothstep(-.15,.45,n.z);
 if(arm>.5&&abs(s)<.035)F+=palm*(ln(s+.0012*sin(ax*150.),.0009,px)*.55+ln(s-.0095+.0015*sin(ax*170.),.0009,px)*.38+ln(s+.0075,.0006,px)*.22)+(1.-palm)*exp(-s*s/(.014*.014))*folds(s,.0042,.0006,23.,px)*.30;
 // palm: the two lines across it and the one around the thumb, soft and never even
 if(arm>.5&&palm>.1&&vRest.y<.880&&vRest.y>.785){float jt=(vn(vRest*60.)-.5)*.004,ev=.45+.55*vn(vRest*45.+9.),y=vRest.y+jt;
  F+=palm*ev*.62*(ln(y-.808-.30*max(ax-.262,0.)-14.*(ax-.262)*(ax-.262),.0013,px)*smoothstep(.217,.226,ax)*smoothstep(.290,.278,ax)
   +ln(y-.824+.20*(ax-.262),.0013,px)*smoothstep(.224,.240,ax)*smoothstep(.302,.296,ax)
   +ln(length(vec2(ax-.304,(y-.845)*.80))-.037,.0014,px)*smoothstep(.304,.294,ax)*smoothstep(.812,.820,vRest.y)*smoothstep(.880,.862,vRest.y));}
 // fingers: rings over the two joints, clean lines on the inside; loose skin over the knuckles
 float u=vTint.b*255./127.*3.,th=step(.306,ax)*step(.80,vRest.y);
 if(arm>.5&&u>.55){float i=floor(u+.5),d=(u-i)*(i<1.5?.027:.022),on=step(i,2.5);float dor=smoothstep(-.15,.45,dot(n,mix(vec3(0.,-.85,-.53),vec3(.80,.10,-.59),th)));F+=on*(dor*exp(-d*d/(.0058*.0058))*folds(d,.0023,.00045,31.+i,px)*.75+(1.-dor)*(ln(d,.0010,px)*.55+.4*ln(d-.0024,.0006,px)*.55));}
 float kn=0.;if(arm>.5&&vRest.y<.83&&vRest.y>.78){vec3 g=vec3(ax,vRest.yz),w=vec3(.0065,.009,.010);kn=bp(g-vec3(.293,.807,.0485),w)+bp(g-vec3(.271,.805,.0450),w)+bp(g-vec3(.248,.805,.0475),w)+bp(g-vec3(.226,.805,.0550),w);F+=(1.-palm)*kn*folds(vRest.y-.806,.0030,.00045,37.,px)*.38;}
"""+a[b_:]
r("max(-vBend.y,0.)*folds(s,.0072,.0011,47.,px)*.8;","(.22+max(-vBend.y,0.)*.8)*folds(s,.0072,.0011,47.,px);")
r("(.18+vBend.z)*folds(s,.0052,.0008,53.,px)*.6;}","(.35+vBend.z)*folds(s,.0052,.0008,53.,px)*.7;}\n // skin over a bone that rubs and stretches is thicker, with a coarse criss-cross grain\n vec3 q=vec3(ax,vRest.yz);float jm=leg>.5?bp(q-vec3(.078,.490,.050),vec3(.026,.032,.03)):bp(q-vec3(.205,1.122,-.038),vec3(.018,.024,.02))+(1.-palm)*.7*kn;\n if(jm>.03)F+=jm*.13*smoothstep(.35,.65,vn(vRest*90.))*(folds(vRest.y*.86+ax*.50+(vn(vRest*140.)-.5)*.004,.0031,.0004,61.,px)+folds(vRest.y*.86-ax*.50+(vn(vRest*140.+5.)-.5)*.004,.0037,.0004,67.,px));")
r("if(leg>.5&&abs(s)<.075){float e=exp(-s*s/(.030*.030));","if(leg>.5&&abs(s)<.075){float e=exp(-s*s/(.030*.030));/* one soft line stays behind a straight knee */F+=back*(1.-k)*.5*(ln(s-.004+.004*cos((ax-.082)*50.),.0016,px)+.4*ln(s+.012,.0012,px))*(.4+.6*vn(vRest*50.));")
r("F+=front*exp(-t*t/(.034*.034))*(1.-k)","F+=smoothstep(.0,.95,n.z+(vn(vRest*70.)-.5)*.35)*exp(-t*t/(.034*.034))*(1.-k)")
# light and colour
r("(w==='skin'?'varying float vHid;'+(wear[2]?'':RELIEF)","(w==='skin'?'varying float vHid;'+(wear[2]?'':FORM+RELIEF)")
r("float px=length(fwidth(vRest)),am0=smoothstep(.4,.7,vTint.g);","float px=length(fwidth(vRest)),am0=smoothstep(.4,.7,vTint.g),fm=vRest.y<.60||am0>.5&&vRest.y<1.20?form(vRest,normalize(vNr),am0,vBend):0.;")
r("float H=-rl.x*.00115+","float H=fm-rl.x*.00185+")
r("n0=n;vec3 sx=dFdx(vP2)","vec3 sx=dFdx(vP2)")
r("float dt=dot(sx,r1);n=normalize(abs(dt)*n+sign(dt)*(dFdx(H)*r1+dFdy(H)*r2));}\n float under","float dt=dot(sx,r1);n0=normalize(abs(dt)*n+sign(dt)*(dFdx(fm)*r1+dFdy(fm)*r2));n=normalize(abs(dt)*n+sign(dt)*(dFdx(H)*r1+dFdy(H)*r2));}\n float under")
r("float as=ao*(1.-.42*clamp(sh,0.,1.));","float as=ao*(1.-.42*clamp(sh,0.,1.))*(1.-.30*smoothstep(0.,.0040,-fm));tone*=mix(vec3(1.),vec3(.965,.85,.82),smoothstep(.0012,.0048,fm)*.55);")
# the surface itself, in the depth pass as well
r("s.vertexShader.replace(BEGIN,BEGIN+'\\nvHid=aHid;')","s.vertexShader.replace(BEGIN,BEGIN+'\\nvHid=aHid;'+BENDV.replace('BENDOUT',wear[2]?'':'vNr=normal;vBend=be;'))")
i=a.index("   // how far each joint is bent right now");j=a.index("   s.vertexShader=(w!=='skin'?CLOTHV",i);a=a[:i]+"   const BEND=w==='skin'&&!wear[2];\n"+a[j:]
r("CLOTHV:'attribute float aHid;varying float vHid;')","CLOTHV:'attribute float aHid;varying float vHid;'+FORM)");r("+UP+BEND);}","+UP);}")
open(S+'/app.js','w').write(a);print('joints ok',len(a))
