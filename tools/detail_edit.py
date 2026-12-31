def ed(fn,ps):
    t=open(fn).read()
    for o,n in ps:
        assert t.count(o)==1,(fn,t.count(o),o[:70]);t=t.replace(o,n)
    open(fn,'w').write(t)
# finger coordinate: 0 knuckle, 1 and 2 the finger joints, 3 the tip; carried with the mesh as one more column
ed('mh2.py',[("for s in 'lr':\n    j=lambda a,b:J[f'{s}-finger-{a}-{b}'];across","FU=np.zeros(N)\nfor s in 'lr':\n    for f in range(1,6):\n        p_=[J[f'{s}-finger-{f}-{k}'] for k in(1,2,3,4)];w_=sum(wi(f'finger{f}-{k}.{s.upper()}') for k in(1,2,3));u_=np.zeros(N)\n        for k in range(3):\n            e_=p_[k+1]-p_[k];u_=u_+np.clip((V-p_[k])@e_/(e_@e_),0,1)\n        FU=np.where(w_>.5,u_,FU)\n    j=lambda a,b:J[f'{s}-finger-{a}-{b}'];across"),
("F=rm[F];P=P[u];WW=WW[u]","F=rm[F];P=P[u];WW=np.c_[WW[u],FU[u]]")])
ed('mh3.py',[("w=np.zeros((len(L),21))","w=np.zeros((len(L),22))"),("o=np.argsort(-W[u],1)[:,:4]","FD=W[u][:,21];W=W[:,:21];o=np.argsort(-W[u],1)[:,:4]"),("W=qw.astype('u1'))","W=qw.astype('u1'),D=FD);print('finger points',int((FD>.5).sum()))")])
ed('cloth3.py',[("gid[V[:,1]>1.5]=0","gid[V[:,1]>1.5]=0;gid=gid+256*np.round(np.clip(z['D'],0,3)/3*127).astype(int);assert gid.max()<32768")])
ed('skin_js.py',[
("c[i*4+3]=p.array[i*4+3]}","const gd=p.array[i*4+3];c[i*4+3]=gd&255;c[i*4+2]=gd>>8}"),
("// colour slot: r = how open the spot is to light, g = share of arm bones, a = muscle underneath","// colour slot: r = how open the spot is to light, g = share of arm bones, b = place along a finger, a = muscle underneath"),
("const SKINF=`{vec3 n=normalize(vN2),v=normalize(vP2);","""// ---------- skin relief, in metres of the resting body. Lines come from the joint angles of the moment (vBend: knee or elbow, ankle, toes); depths are estimates, not a scan.
const RELIEF=`varying vec3 vNr;varying vec3 vBend;
float ln(float d,float w,float px){float k=sqrt(w*w+px*px);return exp(-d*d/(k*k))*w/k;}
// a family of folds across a limb: s along it, sp their spacing, never evenly spaced nor equally deep
float folds(float s,float sp,float w,float seed,float px){float j=(vn(vRest*70.+seed)-.5)*.9+(vn(vRest*190.+seed)-.5)*.25,x=s/sp+j,i=floor(x+.5);return ln((x-i)*sp,w,px)*(.45+.55*fract(sin(i*12.99+seed)*437.5))*smoothstep(.22,.55,vn(vRest*110.+i*3.7+seed));}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
// furrows between the small islands of skin: distance between the two nearest cell centres
float cells(vec3 p){vec3 b=floor(p-.5),f=p-b;float a=9.,c=9.;for(int i=0;i<8;i++){vec3 g=vec3(float(i&1),float((i>>1)&1),float((i>>2)&1)),r=g+.12+.76*h33(b+g)-f;float d=dot(r,r);if(d<a){c=a;a=d;}else if(d<c)c=d;}return sqrt(c)-sqrt(a);}
// x = depth of the folds, y = fine relief, z = how much of the fine relief can be seen from here
vec3 relief(float px,float arm){vec3 n=normalize(vNr);float sd=sign(vRest.x),ax=abs(vRest.x),leg=1.-arm,F=0.,back=smoothstep(.05,-.55,n.z),front=smoothstep(-.05,.55,n.z);
 // knee: soft folds behind it when it bends, slack skin over the kneecap when it is straight
 float k=vBend.x,s=vRest.y-.462;
 if(leg>.5&&abs(s)<.075){float e=exp(-s*s/(.030*.030));F+=back*e*k*(folds(s+.006*cos((ax-.078)*40.),.0125,.0016,3.,px)*1.15+folds(s,.0052,.0007,9.,px)*.35);
  float t=s-.030,q=length(vec2(ax-.078,t*.8));F+=front*exp(-t*t/(.034*.034))*(1.-k)*folds(t+q*q*6.*sign(t),.0068,.0009,5.,px)*.42;}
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
 float m1=1.-smoothstep(.00045,.0013,px),m2=1.-smoothstep(.0002,.00060,px),h=0.;
 if(m1>.01){vec3 p=vRest*vec3(1.,.72,1.);h+=m1*(smoothstep(0.,.34,cells(p*330.))-.8)*.8;if(m2>.01)h+=m2*(smoothstep(0.,.34,cells(p*860.+7.))-.8)*.5;}
 return vec3(F,h,m1);}\\n`;
const SKINF=`{vec3 n=normalize(vN2),v=normalize(vP2);float px=length(fwidth(vRest)),am0=smoothstep(.4,.7,vTint.g);vec3 rl=relief(px,am0);
 {float H=-rl.x*.00105+rl.y*.000075+(vn(vRest*75.)+.5*vn(vRest*160.)-.75)*.00030;vec3 sx=dFdx(vP2),sy=dFdy(vP2),r1=cross(sy,n),r2=cross(n,sx);float dt=dot(sx,r1);n=normalize(abs(dt)*n+sign(dt)*(dFdx(H)*r1+dFdy(H)*r2));}
 """),
("tone*=1.+mot*.07;","""tone*=1.+mot*.07;
 // colour is never one flat coat: slow warm and pale patches, small specks up close, redder and darker in the folds, paler where skin is pulled tight
 float slow=vn(vRest*17.+3.)-.5,fine=vn(vRest*430.)-.5;tone*=vec3(1.)+slow*vec3(.05,-.05,-.07)+fine*vec3(.05,.09,.10)*(1.-smoothstep(.0008,.0025,px));
 tone*=1.-smoothstep(.70,.80,vn(vRest*260.+11.))*vec3(.05,.11,.14)*(1.-smoothstep(.0006,.0018,px));
 tone*=mix(vec3(1.),vec3(.80,.60,.54),clamp(rl.x,0.,1.)*.85);tone*=1.+rl.y*vec3(.05,.08,.09);
 tone=mix(tone,tone*vec3(1.05,1.08,1.10),(1.-arm)*vBend.x*exp(-pow((vRest.y-.495)/.04,2.))*smoothstep(0.,.6,vNr.z));"""),
("c+=vec3(1.,.93,.86)*(glow(n,v,9.)*.045+glow(n,v,38.)*.035)*ao;","c+=vec3(1.,.93,.86)*(glow(n,v,9.)*.045+glow(n,v,38.)*(.035+.03*rl.z))*ao*(1.-.5*clamp(rl.x,0.,1.));"),
("NOISE+SOFT+'void main() {'","NOISE+SOFT+(w==='skin'?RELIEF:'')+'void main() {'"),
("   s.vertexShader='varying float vUp;varying vec3 vN2;\"\"\")","""   // how far each joint is bent right now, 0 straight .. 1 folded; ankle and toes carry a sign
   const BEND=w==='skin'&&!wear[2]?`{vNr=normal;int L=vRest.x>0.?0:9;mat3 a=mat3(uB[3+L]),b=mat3(uB[5+L]),f=mat3(uB[6+L]),t=mat3(uB[7+L]),h=mat3(uB[8+L]),u=mat3(uB[9+L]);
    vBend=vec3(aC.g>127.?smoothstep(.12,1.5,acos(clamp(dot(h[1],u[1]),-1.,1.))):smoothstep(.12,1.6,acos(clamp(dot(a[1],b[1]),-1.,1.))),clamp(dot(b[1],f[2])*1.7,-1.,1.),clamp(dot(f[1],t[2])*2.4,0.,1.));}`:'';
   s.vertexShader=(BEND?'varying vec3 vNr;varying vec3 vBend;':'')+'varying float vUp;varying vec3 vN2;\"\"\")"""),
("vP2=-mvPosition.xyz;'+UP)","vP2=-mvPosition.xyz;'+UP+BEND)"),
("    return s\n","    r('minDistance:.7','minDistance:.38')\n    return s\n")])
