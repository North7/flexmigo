import json,re
def apply(s):
    def r(o,n):
        nonlocal s
        assert s.count(o)==1,(s.count(o),o[:90]);s=s.replace(o,n)
    M=json.load(open('v8/meta.json'))['skin']
    a=s.index("// ---------- skin: one closed surface");b=s.index("// ---------- ground: half-metre")
    s=s[:a]+"""// ---------- skin and clothes: soft surfaces computed around the muscles and bones above, with the plain head. Dressed, the page shows the movement alone; effort colours belong to the muscle view.
const SKIN=(()=>{const META="""+json.dumps(M,separators=(',',':'))+""",bin=new Uint8Array(skinBuf),out={pre:[],mesh:[],x:0,to:0};
  const L=META,n=L.count,dec=k=>{const[o,l,st]=L[k],t=new Uint8Array(n*st);T.MeshoptDecoder.decodeVertexBuffer(t,n,st,bin.subarray(o,o+l));return t},g=new T.BufferGeometry(),p=new T.InterleavedBuffer(new Int16Array(dec('p').buffer),4),nb=dec('n'),J=dec('j'),W=dec('w'),c=new Uint8Array(n*4);
  // colour slot: r = how open the spot is to light, g = share of arm bones, b = place along a finger, a = muscle underneath
  for(let i=0;i<n;i++){let arm=0;for(let q=0;q<4;q++)if([8,9,10,11,17,18,19,20].includes(J[i*4+q]))arm+=W[i*4+q];c[i*4]=nb[i*4+3];c[i*4+1]=Math.min(255,arm);const gd=p.array[i*4+3];c[i*4+3]=gd&255;c[i*4+2]=gd>>8}
  g.setAttribute('position',new T.InterleavedBufferAttribute(p,3,0));g.setAttribute('normal',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(new Int8Array(nb.buffer),4),3,0,true));
  g.setAttribute('aId',new T.BufferAttribute(new Float32Array(n).fill(NN-1),1));g.setAttribute('aBelly',new T.BufferAttribute(new Float32Array(n).fill(1),1));g.setAttribute('aC',new T.BufferAttribute(c,4));g.setAttribute('aJ',new T.BufferAttribute(J,4));g.setAttribute('aW',new T.BufferAttribute(W,4,true));
  const[o,l,m]=L.i,ix=new Uint8Array(m*4);T.MeshoptDecoder.decodeIndexBuffer(ix,m,4,bin.subarray(o,o+l));g.setIndex(new T.BufferAttribute(new Uint32Array(ix.buffer),1));
  const cut={value:-9},add=(mt,k)=>{const q=new T.Mesh(g,mt);q.frustumCulled=false;q.renderOrder=k;q.visible=false;scene.add(q);return q};
  // shorts and tee are the same surface pushed outwards in the shader, so they bend exactly with the skin
  ['skin','shorts','tee'].forEach((name,i)=>{const side=i?T.DoubleSide:T.FrontSide;out.pre.push(add(patch(new T.MeshBasicMaterial({colorWrite:false,transparent:true,side,forceSinglePass:true}),cut,name+'pre'),4+i*2));out.mesh.push(add(patch(new T.MeshBasicMaterial({transparent:true,depthWrite:false,side,forceSinglePass:true}),cut,name),5+i*2))});return out})();

"""+s[b:]
    # shader
    a=s.index("  if(kind==='skin')f=f.replace(");b=s.index("  if(kind==='ink'){s.vertexShader=")
    s=s[:a]+"""  const wear=/^(skin|tee|shorts)(pre)?$/.exec(kind);
  if(wear){const w=wear[1],E=w==='tee'?TEE:w==='shorts'?SHORTS:'1.';
   f=f.replace('void main() {',NOISE+NECK+SOFT+(w==='skin'?(wear[2]?'':RELIEF):wear[2]?'':FOLD)+'void main() {').replace(CUT,CUT+`float hem=${E};if(hem<${w!=='skin'&&wear[2]?'fwidth(hem)':'0.'})discard;\\n`);
   if(!wear[2])f=f.replace('#include <opaque_fragment>',(w==='skin'?SKINF:CLOTHF.replace('FOLDH',w==='tee'?'foldT(vRest,normalize(vNr),vTint.g,vCl)':'foldS(vRest,normalize(vNr),vCl)').replace('CLOTH',w==='tee'?'mix(vec3(.50,.485,.455),vec3(.66,.64,.60),uDay)':'mix(vec3(.105,.125,.160),vec3(.125,.150,.190),uDay)')));
   if(!s.vertexShader.includes('vNormal'))s.vertexShader='varying vec3 vN2;varying vec3 vP2;\\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\\nvN2=normalize(mat3(viewMatrix)*(mat3(skinM())*normal));vP2=-mvPosition.xyz;');else s.vertexShader='varying vec3 vN2;varying vec3 vP2;\\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\\nvN2=normalize(mat3(viewMatrix)*(mat3(skinM())*normal));vP2=-mvPosition.xyz;');}
"""+s[b:]
    s=s.replace("""   if(!s.vertexShader.includes('vNormal'))s.vertexShader='varying vec3 vN2;varying vec3 vP2;\\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\\nvN2=normalize(mat3(viewMatrix)*(mat3(skinM())*normal));vP2=-mvPosition.xyz;');else s.vertexShader=""","   s.vertexShader=")
    r("  if(kind==='skin'||kind==='skinpre')s.vertexShader","  if(wear)s.vertexShader")
    r("mvPosition.z+.025,1.)","mvPosition.z+${wear[1]==='skin'?'.025*smoothstep(1.505,1.46,vRest.y)':wear[1]==='tee'?'.038':'.033'},1.)")
    a=s.index("  if(wear)s.vertexShader");e=s.index("\n",a);ln=s[a:e]
    k=ln.index("'#include <project_vertex>\\n{vec4 q");t=ln.index("');}",k) if "');}" in ln[k:] else ln.rindex("')")
    ln2=ln[:k]+"`"+ln[k+1:t]+"`"+ln[t+1:]
    s=s[:a]+ln2+s[e:]
    r("function patch(m,cut,kind){","""// distance inside the garment, in metres of the resting body: crew neck, short sleeves, hems
const TEE='min(min(min(vRest.y-(.940+.004*sin(vRest.x*9.)),neck(vRest)),max(vRest.y-1.205-(abs(vRest.x)-.20)*.9,(.62-vTint.g)*.1)),1.535-vRest.y)',SHORTS='min(min(vRest.y-.585,.995-vRest.y),(.5-vTint.g)*.1)';
// soft light: red travels further through skin than blue, so shadows end warm instead of grey
const NECK=`float neck(vec3 p){float a=1.472-p.y-p.z*(p.z>0.?.62:.30)+p.x*p.x*mix(2.,7.,smoothstep(-.06,.07,p.z)),b=(length(vec2(p.x,p.z-.008))-.079)*.9,h=max(.016-abs(a-b),0.)/.016;return max(a,b)-h*h*.004;}\n`;
const SOFT=`varying float vUp;varying vec3 vN2;varying vec3 vP2;
vec3 softL(vec3 n,vec3 v,float ao,float sub){vec3 l=normalize(vec3(.42,.62,.66)),w=mix(vec3(.45),vec3(.72,.52,.44),sub),d=clamp((dot(n,l)+w)/(1.+w),0.,1.);d*=d*.35+.65;
 vec3 up=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);float h=dot(n,up)*.5+.5;vec3 amb=mix(mix(vec3(.30,.25,.23),vec3(.50,.45,.41),uDay),mix(vec3(.46,.46,.49),vec3(.62,.61,.61),uDay),h);
 vec3 o=pow(vec3(clamp(ao,.02,1.)),mix(vec3(1.),vec3(.58,.72,.77),sub));return (d*mix(.86,.74,uDay)*mix(vec3(1.),o,.55)+amb*o);}
float glow(vec3 n,vec3 v,float p){vec3 h=normalize(normalize(vec3(.42,.62,.66))+v);return pow(max(dot(n,h),0.),p);}\\n`;
// ---------- skin relief, in metres of the resting body. Lines come from the joint angles of the moment (vBend: knee or elbow, ankle, toes); depths are estimates, not a scan.
const RELIEF=`varying vec3 vNr;varying vec3 vBend;
float ln(float d,float w,float px){float k=sqrt(w*w+px*px);return exp(-d*d/(k*k))*w/k;}
// a family of folds across a limb: s along it, sp their spacing, never evenly spaced nor equally deep
float folds(float s,float sp,float w,float seed,float px){s+=((vn(vRest*24.+seed)-.5)*.0065+(vn(vRest*65.+seed)-.5)*.0018)*min(1.,sp/.005);float x=s/sp,i=floor(x+.5);return ln((x-i)*sp,w,px)*(.45+.55*fract(sin(i*12.99+seed)*437.5))*smoothstep(.20,.62,vn(vRest*38.+i*3.7+seed));}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
// small rounded mounds that melt into each other: a sharp-edged pattern reads as reptile skin (idea from the open "Nobody" portrait, written anew here)
float cells(vec3 p){vec3 b=floor(p-.5),f=p-b;float a=0.;for(int i=0;i<8;i++){vec3 g=vec3(float(i&1),float((i>>1)&1),float((i>>2)&1)),r=g+.10+.80*h33(b+g)-f;a+=exp(-9.*dot(r,r));}return 1.+log(a+1e-4)*.30;}
// x = depth of the folds, y = fine relief, z = how much of the fine relief can be seen from here
vec3 relief(float px,float arm){vec3 n=normalize(vNr);float sd=sign(vRest.x),ax=abs(vRest.x),leg=1.-arm,F=0.,back=smoothstep(.05,-.55,n.z),front=smoothstep(-.05,.55,n.z);
 // knee: soft folds behind it when it bends, slack skin over the kneecap when it is straight
 float k=vBend.x,s=vRest.y-.462;
 if(leg>.5&&abs(s)<.075){float e=exp(-s*s/(.030*.030));F+=back*e*k*(folds(s+.006*cos((ax-.078)*40.),.0125,.0016,3.,px)*1.15+folds(s,.0052,.0007,9.,px)*.35);
  float t=s-.030,q=length(vec2(ax-.078,t*.8));F+=front*exp(-t*t/(.034*.034))*(1.-k)*folds(t+q*q*3.2*clamp((t-.004)/.022,-1.,1.),.0068,.0009,5.,px)*.42*(.30+.70*smoothstep(.004,.024,length(vec2((ax-.078)*.5,t-.002))));}
 // elbow: crease in the bend, loose rings over the point when straight
 s=vRest.y-1.118;
 if(arm>.5&&abs(s)<.060){float w=.0022*cos((ax-.215)*60.);F+=front*((.16+.95*k)*(ln(s+w,.0011,px)+.6*ln(s-.0085-w,.0008,px))+k*.5*exp(-s*s/(.018*.018))*folds(s,.0046,.0007,13.,px));
  F+=back*exp(-s*s/(.022*.022))*(1.-k)*folds(s+dot(vRest.xz-vec2(.212*sd,-.035),vRest.xz-vec2(.212*sd,-.035))*9.,.0052,.0009,17.,px)*.62;}
 // wrist: two or three lines that never leave
 s=vRest.y-.893;float palm=smoothstep(.15,-.45,n.x*sd);
 if(arm>.5&&abs(s)<.03)F+=palm*(ln(s,.0008,px)*.50+ln(s-.0095+.002*sin(vRest.z*150.),.0007,px)*.38+ln(s+.0075,.0006,px)*.2)+(1.-palm)*exp(-s*s/(.012*.012))*folds(s,.0038,.0005,23.,px)*.22;
 // fingers: rings over the two joints, one clean line on the inside
 float u=vTint.b*255./127.*3.;
 if(arm>.5&&u>.55){float i=floor(u+.5),d=(u-i)*(i<1.5?.027:.022),on=step(i,2.5);float dor=smoothstep(-.1,.5,n.x*sd);F+=on*(dor*exp(-d*d/(.0052*.0052))*folds(d,.0023,.00042,31.+i,px)*.42+(1.-dor)*(ln(d,.0007,px)*.42+.5*ln(d-.0022,.0004,px)*.42));}
 // ankle: folds in front when the shin leans over the foot, behind when the heel lifts; toes the same on top
 if(leg>.5&&vRest.y<.16){s=vRest.y-.086+(vRest.z-.03)*-.35;F+=front*exp(-s*s/(.022*.022))*max(vBend.y,0.)*(folds(s,.0088,.0013,41.,px)*.9+folds(s,.0036,.0006,43.,px)*.3);
  s=vRest.y-.070;F+=back*exp(-s*s/(.020*.020))*max(-vBend.y,0.)*folds(s,.0072,.0011,47.,px)*.8;
  s=vRest.z-.112;F+=smoothstep(.1,.6,n.y)*exp(-s*s/(.013*.013))*(.18+vBend.z)*folds(s,.0052,.0008,53.,px)*.6;}
 float m1=1.-smoothstep(.0006,.0016,px),m2=1.-smoothstep(.0002,.00065,px),h=0.;
 if(m1>.01){vec3 p=vRest*vec3(1.,.72,1.);h+=m1*(cells(p*520.)-.72)*.62;if(m2>.01)h+=m2*(cells(p*1150.+7.)-.72)*.55;}
 return vec3(F,h,m1);}\n`;
// ---------- cloth folds, in metres of the resting body: the same height pushes the surface out and tilts its light. cl = hip bend, arm lift, trunk bend, trunk twist right now; an estimate of how cloth gathers, not a cloth simulation.
const FOLD=`varying vec4 vCl;varying vec3 vNr;
float cf(float s,float sp,float seed,float t){s+=(vn(vec3(t*15.,s*9.,seed))-.5)*sp*1.3;float x=s/sp,i=floor(x+.5),c=cos((x-i)*3.14159);return c*c*mix(1.,c*c,.55)*(.35+.65*fract(sin(i*12.99+seed)*437.5))*smoothstep(.24,.62,vn(vec3(t*12.+i*5.3,i*2.7,seed+4.)));}
float foldS(vec3 p,vec3 n,vec4 cl){float sd=sign(p.x),ax=abs(p.x),F=max(cl.x,0.),E=max(-cl.x,0.),fr=smoothstep(-.2,.5,n.z),bk=smoothstep(.2,-.5,n.z),H=0.,mid=smoothstep(0.,.03,ax);
 vec2 d=vec2(.832,.555),q=vec2(ax-.02,p.y-.845);float s=dot(q,vec2(-d.y,d.x)),t=dot(q,d);
 H+=mid*fr*exp(-s*s/.0036)*smoothstep(-.02,.03,t)*(.20+F*.95)*cf(s+F*.012,.028,3.+sd,t)*.0085;
 float r=length(vec2(ax,p.y-.800)),th=atan(p.y-.800,ax+.002);
 H+=mid*smoothstep(.020,.060,r)*exp(-pow((r-.070)/.055,2.))*(.28+.72*abs(cl.x))*cf(th*.09+r*.15,.031,13.+sd,r)*.0060*(fr+.7*bk);
 s=p.y-.795;H+=mid*bk*exp(-s*s/.0020)*(1.-F)*(.45+E)*cf(s+ax*.18-E*.01,.023,23.+sd,p.x)*.0065;
 th=atan(p.z,ax-.085);H+=smoothstep(.80,.61,p.y)*smoothstep(3.05,2.5,abs(th))*cf(th*.075+cl.x*.012,.052,33.+sd,p.y*.5)*.0070*(1.-.6*F*fr);
 s=p.y-.655;H+=mid*bk*F*exp(-s*s/.0022)*cf(s,.022,43.+sd,p.x)*.0060;
 return H*smoothstep(.945,.905,p.y);}
float foldT(vec3 p,vec3 n,float arm,vec4 cl){float sd=sign(p.x),ax=abs(p.x),el=cl.y,b=1.-arm,fr=smoothstep(-.2,.5,n.z),bk=smoothstep(.2,-.5,n.z),H=0.;
 float env=smoothstep(.945,.985,p.y)*smoothstep(1.20,1.07,p.y);
 H+=b*env*(.32+.5*abs(cl.w)+fr*max(cl.z,0.)*.9+bk*max(-cl.z,0.)*.6)*cf(p.y+p.x*(cl.w*1.5+.08+.30*n.z)+(vn(vec3(p.x*9.,p.y*6.,p.z*9.+3.))-.5)*.17,.044,7.,(p.x+p.z)*1.25)*.0085;
 H+=b*smoothstep(1.24,1.00,p.y)*abs(n.z)*cf(p.x+cl.w*.02,.056,17.+step(0.,n.z),p.y*.5)*.0050;
 vec2 q=vec2(.158-ax,p.y-1.315);float rr=length(q),th=atan(q.y,q.x),away=smoothstep(3.0,2.3,abs(th));
 H+=smoothstep(0.,.05,ax)*away*smoothstep(.030,.065,rr)*exp(-pow((rr-.075)/.055,2.))*(.38+.75*el)*cf(th*.10+rr*.12,.034,27.+sd,rr)*.0075*smoothstep(1.47,1.42,p.y);
 float s=ax-.155;H+=el*exp(-s*s/.0012)*smoothstep(1.375,1.41,p.y)*smoothstep(.1,.7,n.y)*cf(s,.021,37.+sd,p.z)*.0060;
 H+=smoothstep(.25,.75,arm)*smoothstep(1.35,1.31,p.y)*(.5+.6*el)*cf(p.y+ax*.45,.029,47.+sd,p.z*1.4+p.x)*.0055;
 return H*smoothstep(.0,.012,neck(p));}\n`;
const SKINF=`{vec3 n=normalize(vN2),v=normalize(vP2);float px=length(fwidth(vRest)),am0=smoothstep(.4,.7,vTint.g);vec3 rl=relief(px,am0),n0=n;float vein=0.;
 {vec3 vq=vRest*vec3(30.,11.,30.);vq+=(vn(vRest*22.)-.5)*1.5;float vz=max(am0*smoothstep(1.10,1.02,vRest.y)*smoothstep(.760,.80,vRest.y),(1.-am0)*smoothstep(.135,.10,vRest.y)*smoothstep(.0,.6,vNr.y+vNr.z)*step(vRest.z,.12));
  vein=vz*smoothstep(.060,.0,abs(vn(vq)-.5))*smoothstep(.35,.6,vn(vRest*13.+9.));
  float H=-rl.x*.00115+rl.y*.000115+(vn(vRest*75.)+.5*vn(vRest*160.)-.75)*.00042+vein*.00045;n0=n;vec3 sx=dFdx(vP2),sy=dFdy(vP2),r1=cross(sy,n),r2=cross(n,sx);float dt=dot(sx,r1);n=normalize(abs(dt)*n+sign(dt)*(dFdx(H)*r1+dFdy(H)*r2));}
 float under=mix(.42,.92,smoothstep(0.,.045,mix(1.548,1.500,smoothstep(-.05,.045,vRest.z))-vRest.y));float ao=mix(mix(smoothstep(.05,.92,vTint.r),under,smoothstep(1.462,1.49,vRest.y)),1.,max(vUp,.55*smoothstep(.24,.16,vRest.y))),fr=1.-max(dot(n,v),0.),ax=abs(vRest.x),arm=smoothstep(.4,.7,vTint.g);
 float mot=vn(vRest*46.)*.6+vn(vRest*120.)*.4-.5;
 float pink=(1.-arm)*(exp(-pow((vRest.y-.480)/.045,2.))*.55+smoothstep(.10,.02,vRest.y)*.8)+arm*(exp(-pow((vRest.y-1.115)/.035,2.))*step(vRest.z,-.005)*.6+smoothstep(.90,.80,vRest.y)*.75);
 vec3 tone=mix(vec3(.550,.322,.220),vec3(.730,.456,.326),uDay);tone=mix(tone,tone*vec3(1.05,.80,.76),clamp(pink+mot*.35,0.,1.)*.62);tone*=1.+mot*.07;
 // two pigments, as in real skin: blood gives red patches, melanin gives brown ones. Sun side a little darker, inner side paler; a few small moles; veins faint and cool
 float sdx=sign(vRest.x),sun=smoothstep(-.5,.6,mix(vNr.z*.5+vNr.x*sdx*.6,vNr.x*sdx*.8-vNr.z*.2,arm)),near=1.-smoothstep(.0008,.0030,px);
 float blood=(vn(vRest*21.+3.)-.5)*.9+(vn(vRest*58.+5.)-.5)*.8+(vn(vRest*150.)-.5)*.7*near,mel=(vn(vRest*13.+11.)-.5)*.8+(vn(vRest*95.+2.)-.5)*.6+(vn(vRest*430.)-.5)*.8*near;
 tone*=mix(vec3(1.05,1.06,1.07),vec3(.955,.905,.875),sun);tone*=exp(-blood*vec3(.070,.205,.158));tone*=exp(-mel*vec3(.082,.122,.190));
 {vec3 g=vRest*26.,b=floor(g),h=h33(b+3.);float dd=length(g-b-.25-.5*h)/26.,rr=.0006+.0009*h.y;tone*=mix(vec3(1.),vec3(.52,.38,.32),step(h.x,.035)*(1.-smoothstep(rr*.4,rr+px,dd))*.55);}
 tone*=mix(vec3(1.),vec3(.86,.955,.99),vein*.8);
 tone*=mix(vec3(1.),vec3(.80,.60,.54),clamp(rl.x,0.,1.)*.85);tone*=1.+rl.y*vec3(.045,.08,.09);
 tone=mix(tone,tone*vec3(1.05,1.08,1.10),(1.-arm)*vBend.x*exp(-pow((vRest.y-.495)/.04,2.))*smoothstep(0.,.6,vNr.z));
 // the clothes rest on the skin: a soft shade just past each hem
 float e1=vRest.y-.585,e2=vRest.y-1.205-(ax-.20)*.9;float sh=(1.-arm)*smoothstep(-.030,0.,e1)+arm*smoothstep(-.030,0.,e2);
 float nk=neck(vRest);sh+=(1.-arm)*smoothstep(-.022,.0,nk)*step(1.38,vRest.y)*step(vRest.y,1.485);
 float as=ao*(1.-.42*clamp(sh,0.,1.));
 // light spreads inside skin: red blurs the relief most, blue least; two layers of shine, broken up by the pores
 vec3 lt=vec3(softL(normalize(mix(n0,n,.40)),v,as,1.).r,softL(normalize(mix(n0,n,.80)),v,as,.85).g,softL(n,v,as,.75).b);
 vec3 c=tone*lt;float gl=(.75+.5*vn(vRest*210.))*(1.+rl.y*.5);
 c+=vec3(1.,.95,.90)*(glow(n0,v,8.)*.040+glow(n,v,26.)*.080*gl+glow(n,v,90.)*.055*gl*rl.z)*ao*(1.-.6*clamp(rl.x,0.,1.))*(1.+1.5*pow(fr,3.));c+=tone*vec3(1.1,.85,.75)*pow(fr,3.)*.16*ao;
 outgoingLight=c;diffuseColor.a=uSkin*mix(1.,.10+pow(fr,1.6)*.75,uLook);diffuseColor.a=min(diffuseColor.a,uSkin);}
#include <opaque_fragment>`;
const CLOTHF=`{vec3 n=normalize(vN2),v=normalize(vP2);if(!gl_FrontFacing)n=-n;
 // slack folds, a fine knit and a stitched hem
 vec3 q=vRest*vec3(9.,30.,9.)+vec3(vRest.y*10.,vRest.x*26.,0.);float f0=vn(q)+.5*vn(q*2.1+7.),sl=mix(.0014,.0010,smoothstep(1.02,1.24,vRest.y)),FH0=FOLDH;
 vec3 sx=dFdx(vP2),sy=dFdy(vP2),r1=cross(sy,n),r2=cross(n,sx);float dt=dot(sx,r1),fh=f0*sl+FH0*1.25;n=normalize(abs(dt)*n-sign(dt)*(dFdx(fh)*r1+dFdy(fh)*r2));
 float ao=mix(smoothstep(.05,.92,vTint.r),1.,vUp),fr=1.-max(dot(n,v),0.),px=length(fwidth(vRest))*900.,knit=(vn(vRest*vec3(900.,520.,900.))-.5)*(1.-smoothstep(.5,1.6,px));
 float heather=vn(vRest*vec3(150.,420.,150.))-.5;vec3 base=CLOTH*(1.+knit*.22+heather*.16);
 base*=.93+clamp(FH0*38.,0.,.16);base*=1.-.20*(smoothstep(.0145,.0155,hem)-smoothstep(.0165,.0175,hem));base*=mix(.86,1.,smoothstep(0.,.0025,hem));
 vec3 c=base*softL(n,v,ao,.12)+base*pow(fr,2.5)*.14;if(!gl_FrontFacing)c=base*mix(.30,.62,uDay);
 outgoingLight=c;float a=mix(1.,.05+pow(fr,2.)*.45,uLook);diffuseColor.a=min(a,1.)*uSkin*clamp(hem/max(fwidth(hem),1e-6),0.,1.);}
#include <opaque_fragment>`;
function patch(m,cut,kind){""")
    r("   s.vertexShader='varying vec3 vN2;","""   const OFF=w==='tee'?'.0065+(1.-arm)*(.007*smoothstep(1.34,1.22,vRest.y)+.006*smoothstep(1.10,.94,vRest.y))+arm*.0095*smoothstep(1.34,1.20,vRest.y)':'.0045+.0085*smoothstep(.88,.60,vRest.y)*(.3+.7*smoothstep(-.4,.6,sign(vRest.x)*normal.x))';
   if(w!=='skin')s.vertexShader=s.vertexShader.replace(BEGIN,BEGIN+`\\n{float arm=vTint.g;int L=vRest.x>0.?0:9;vec3 ty=uB[3+L][1].xyz,py=uB[0][1].xyz,pz=uB[0][2].xyz,cy=uB[1][1].xyz;vNr=normal;
    vCl=vec4(clamp(atan(-dot(ty,pz),dot(ty,py))/1.7,-1.,1.),clamp(acos(clamp(dot(normalize(uB[8+L][1].xyz),normalize(cy)),-1.,1.))/1.6,0.,1.),clamp(atan(dot(cy,pz),dot(cy,py))/.5,-1.,1.),clamp(dot(uB[1][0].xyz,pz)*3.,-1.,1.));
    transformed+=normalize(mat3(skinM())*normal)*(${OFF}+${w==='tee'?'foldT(vRest,normal,arm,vCl)':'foldS(vRest,normal,vCl)'});}`);
   // the shade in the armpit belongs to a hanging arm; it lifts away with the arm
   const UP=`{int ub=vRest.x>0.?8:17;float c=dot(normalize(mat3(uB[ub])*vec3(0.,1.,0.)),normalize(mat3(uB[1])*vec3(0.,1.,0.)));vUp=smoothstep(.95,.35,c)*smoothstep(.98,1.10,vRest.y)*smoothstep(1.46,1.38,vRest.y)*.85;ub=vRest.x>0.?3:12;c=dot(normalize(mat3(uB[ub])*vec3(0.,1.,0.)),normalize(mat3(uB[0])*vec3(0.,1.,0.)));vUp=max(vUp,smoothstep(.97,.45,c)*smoothstep(.20,.40,vRest.y)*smoothstep(.98,.88,vRest.y)*step(aC.g,128.)*.75);}`;
   // how far each joint is bent right now, 0 straight .. 1 folded; ankle and toes carry a sign
   const BEND=w==='skin'&&!wear[2]?`{vNr=normal;int L=vRest.x>0.?0:9;mat3 a=mat3(uB[3+L]),b=mat3(uB[5+L]),f=mat3(uB[6+L]),t=mat3(uB[7+L]),h=mat3(uB[8+L]),u=mat3(uB[9+L]);
    vBend=vec3(aC.g>127.?smoothstep(.12,1.5,acos(clamp(dot(h[1],u[1]),-1.,1.))):smoothstep(.12,1.6,acos(clamp(dot(a[1],b[1]),-1.,1.))),clamp(dot(b[1],f[2])*1.7,-1.,1.),clamp(dot(f[1],t[2])*2.4,0.,1.));}`:'';
   s.vertexShader=(w!=='skin'?NOISE+NECK+FOLD:'')+(BEND?'varying vec3 vNr;varying vec3 vBend;':'')+'varying float vUp;varying vec3 vN2;""")
    r("vP2=-mvPosition.xyz;')","vP2=-mvPosition.xyz;'+UP+BEND)")
    # the plain head keeps its own pale colour in every look
    r("float bare=uSkin*(1.-smoothstep(.012,.05,k));","float bare=uSkin*step(vAx.w,3.)*(1.-smoothstep(.012,.05,k));")
    r("smoothstep(-.25,.55,nl)),uSkin);","smoothstep(-.25,.55,nl)),uSkin*step(vAx.w,3.));")
    r("vec3(.004,.010,.016),edge*.45)","vec3(.004,.010,.016),edge*.45*(1.-uSkin))")
    # dressed, the plain head stays in the see-through look too
    r("U.uHead.value=g?0:1;HEADM.mesh.visible=t<.999;","const hs=ease(SKIN.x);U.uHead.value=g&&hs<.5?0:1;HEADM.mesh.visible=t<.999||hs>.002;")
    r("HEADM.fade.opacity=1-t;","HEADM.fade.opacity=Math.max(1-t,hs);")
    # under full skin the real neck muscles step aside for one clean neck
    r("let f=FH+s.fragmentShader.replace('void main() {','void main() {\\n'+CUT);","let f=FH+s.fragmentShader.replace('void main() {','void main() {\\n'+CUT+(/^(bone|flesh)$/.test(kind)?'if(uSkin>.97&&uLook<.5&&vRest.y>1.44&&vAx.w<3.)discard;\\n':''));")
    # one skin tone everywhere, and no ink outline: soft bodies have none
    r("mix(vec3(.43,.255,.170),vec3(.56,.355,.250),uDay)","mix(vec3(.550,.322,.220),vec3(.730,.456,.326),uDay)")
    r("SKIN.ink.visible=k>.01&&SKIN.x>=.5;","")
    r("HEADM.ink.visible=k>.01;","HEADM.ink.visible=k>.01&&SKIN.x<.5;")
    r("HEADM.pick.visible=!g;","HEADM.pick.visible=!g;")
    r("if(tn>.001)drawIds()","if(tn>.001&&sk<.999)drawIds()")
    r("SKIN.mesh.visible=sk>.002;SKIN.pre.visible=sk>.002;","for(const q of SKIN.mesh)q.visible=sk>.002;for(const q of SKIN.pre)q.visible=sk>.002;")
    # fully dressed and solid: the body alone is drawn and casts the shadow
    r("for(const q of SKIN.pre)q.visible=sk>.002;","for(const q of SKIN.pre)q.visible=sk>.002;const only=sk>.999&&lk<.001;for(const l of LAYERS){l.mesh.visible=l.on&&!only}SKIN.mesh[0].castShadow=sk>.6;")
    r("return out})();\n\n// ---------- ground","out.mesh[0].customDepthMaterial=patch(new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking}),cut,'depth');return out})();\n\n// ---------- ground")
    r("hot=pow(min(vA*1.7,1.),1.15)*smoothstep(.05,.6,vBelly);","hot=pow(min(vA*1.7,1.),1.15)*smoothstep(.05,.6,vBelly)*(1.-uSkin);")
    r("v=>{SKIN.to=+(v==='skin');","v=>{const w=v==='skin';if(w!==dressed){dressed=w;document.body.classList.toggle('dressed',w);relook()}SKIN.to=+w;")
    r("const CUTS={","let dressed=false;\nconst CUTS={")
    r("tt=m&&tnTo===1?34:0;","tt=m&&tnTo===1&&!dressed?34:0;")
    r("bot=m?c.top-8:d.top-16,right=m?innerWidth:c.left;","bot=m?(dressed?d:c).top-8:d.top-16,right=m||dressed?innerWidth:c.left;")
    r("cam.setViewOffset(w,h,w/2-cx,h/2-cy,w,h);cam.updateProjectionMatrix();","VT=[w/2-cx,h/2-cy,w,h];if(!VN||VN[2]!==w||VN[3]!==h||reduce)VN=[...VT];cam.setViewOffset(w,h,VN[0],VN[1],w,h);cam.updateProjectionMatrix();")
    r("function size(){","// the figure glides to the middle of whatever space is free\nlet VT,VN;\nfunction size(){")
    r("function step(dt){","function step(dt){if(VN&&Math.hypot(VT[0]-VN[0],VT[1]-VN[1])>.2){const g=1-Math.exp(-dt*7);VN[0]+=(VT[0]-VN[0])*g;VN[1]+=(VT[1]-VN[1])*g;cam.setViewOffset(VN[2],VN[3],VN[0],VN[1],VN[2],VN[3])}")
    r("$('info').setAttribute('aria-expanded',false);\n","$('info').setAttribute('aria-expanded',false);if(dressed)return;\n")
    r('minDistance:.7','minDistance:.38')
    return s
