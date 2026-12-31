# a bent elbow or knee: two soft tubes pressed together on the inside, a bony corner on the outside. python v17/skin.py <walker>
import sys
O=sys.argv[1].rstrip('/')+'/';s=open('v17/base.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
r("// how far each joint is bent right now","""// The inside of a bend. Blended bones keep every point at its distance from the joint, which leaves two round lobes with a pinched slit, like a balloon animal.
// Here the front of the limb stays a tube on each side until the two meet: skin slides away from the crease, the two sides press flat against each other, and the soft part beside the crease swells a little.
const HINGE=`bool hingeP(vec3 p,out vec3 o,out mat4 M,out float w,out vec3 ax_,out float be_){w=0.;be_=0.;o=p;M=mat4(1.);ax_=vec3(0.);bool arm=aC.g>127.;if(arm?(p.y<.955||p.y>1.29):(p.y<.262||p.y>.675))return false;
 int s=p.x>0.?0:9,a=arm?8:3,b=arm?9:5;mat4 A=uB[a+s],L=uB[b+s];vec3 c=arm?vec3(${D.c0[9].join()}):vec3(${D.c0[5].join()});if(s>0)c.x*=-1.;
 vec3 u=transpose(mat3(A))*L[1].xyz;float t=acos(clamp(u.y,-1.,1.)),l=length(u.xz);if(t<.12||l<1e-3)return false;be_=t;vec3 f=vec3(-u.x,0.,-u.z)/l,d=p-c;ax_=normalize(mat3(A)*f+mat3(L)*f);
 float r0=dot(d,f),h=d.y,H=abs(h),T=tan(min(t,2.5)*.5),far=1.-(arm?smoothstep(.075,.165,H):smoothstep(.095,.205,H));w=smoothstep(-.004,.040,r0)*smoothstep(.12,.60,t)*far;if(w<=0.)return true;
 float r=r0,x=max(r,0.)*min(T,arm?1.2:.95),g=pow(H*H*H+x*x*x,1./3.),k=smoothstep(.5,1.7,t);g=mix(H,g,far);
 r+=(arm?.0022:.0030)*k*exp(-pow((g-x-.012)/.012,2.));float lim=g/max(T,1e-3);r=mix(r,-log(exp(-r*260.)+exp(-lim*260.))/260.,step(1.,T)*smoothstep(1.,1.25,T));
 o=c+(d-f*r0-vec3(0.,h,0.))+f*r+vec3(0.,h<0.?-g:g,0.);
 if(arm){ivec4 J=ivec4(aJ+.5);float q=dot(aW,vec4(equal(J,ivec4(9+s)))),e=dot(aW,vec4(equal(J,ivec4(10+s))));vec3 x_=${FAX};if(s>0)x_.x*=-1.;if(q+e>.004)L=L*twist(c,x_,e/max(q+e,.3)*uTw[s>0?1:0]);}
 {float e=mix(.024,arm?.0060:.0105,smoothstep(.0,.036,r0));M=L+(A-L)*smoothstep(-e,e,h);}return true;}
vec3 hinge(vec3 p,vec3 q){vec3 o,b;mat4 M;float w,t;if(!hingeP(p,o,M,w,b,t))return q;q=mix(q,(M*vec4(o,1.)).xyz,w);
 if(aC.g>127.){vec3 d=vec3(abs(p.x),p.yz)-vec3(.2055,1.128,-.040);float k=1./cos(min(t,2.1)*.5)-1.;q-=b*min(k*.024,.0125)*(exp(-dot(d*d,vec3(3300.,2600.,1900.)))+.35*exp(-dot(d*d,vec3(900.,1500.,900.))));}return q;}
vec3 norH(){vec3 n=mat3(skinM())*nor(),o,b;mat4 M;float w,t;if(!hingeP(position*1e-4,o,M,w,b,t))return n;return normalize(mix(normalize(n),normalize(mat3(M)*nor()),w));}
`;
// how far each joint is bent right now""")
r("if(vRest.y>=.60)transformed=keep(vRest,transformed);}`","if(vRest.y>=.60)transformed=keep(vRest,transformed);transformed=hinge(vRest+normal*((vRest.y<.60||aC.g>127.&&vRest.y<1.20)?form(vRest,normal,aC.g/255.,be):0.),transformed);}`")
r("+BENDV.replace('BENDOUT',wear[2]?'':'vNr=normal;vBend=be;'));","+BENDV.replace('BENDOUT',wear[2]?'':'vNr=normal;vBend=be;')).replaceAll('(mat3(skinM())*nor())','norH()').replace('void main() {',HINGE+'void main() {');")
# shade inside the fold
r(" vec3 lt=vec3(softL("," as*=1.-.55*vBend.x*(arm>.5?smoothstep(.0,.6,vNr.z)*exp(-pow((vRest.y-1.122)/.0085,2.)):smoothstep(.0,.6,-vNr.z)*exp(-pow((vRest.y-.4685)/.0100,2.)));\n vec3 lt=vec3(softL(")
# back of the hand: the tendons run side by side under the wrist instead of meeting in one point
r("vec2 s=vec2(.258,.890);h+=dr*smoothstep(.790,.806,q.y)*.0012*(c2(g,s,vec2(.293,.812),.0027)+c2(g,s,vec2(.271,.810),.0027)+c2(g,s,vec2(.248,.810),.0027)+.8*c2(g,s,vec2(.226,.810),.0025));","h+=dr*smoothstep(.790,.806,q.y)*(1.-smoothstep(.846,.878,q.y))*.0011*max(max(c2(g,vec2(.272,.888),vec2(.293,.812),.0029),c2(g,vec2(.263,.888),vec2(.271,.810),.0029)),max(c2(g,vec2(.254,.888),vec2(.248,.810),.0029),.8*c2(g,vec2(.245,.888),vec2(.226,.810),.0027)));")
# the bend itself makes the crease now: the lines once painted there would be stretched across it
r("F+=front*((.16+.95*k)*(ln(s+w,.0011,px)+.6*ln(s-.0085-w,.0008,px))+k*.5*exp(-s*s/(.018*.018))*folds(s,.0046,.0007,13.,px));","F+=front*(1.-smoothstep(.10,.45,k))*(.16+.6*k)*(ln(s+w,.0011,px)+.6*ln(s-.0085-w,.0008,px));")
r("F+=back*e*k*(folds(s+.006*cos((ax-.078)*40.),.0125,.0016,3.,px)*1.15+folds(s,.0052,.0007,9.,px)*.35);","F+=back*e*k*(1.-smoothstep(.15,.55,k))*(folds(s+.006*cos((ax-.078)*40.),.0125,.0016,3.,px)*1.15+folds(s,.0052,.0007,9.,px)*.35);")
# bare arm is never hidden under the shirt
r("!(abs(vRest.x)>.20&&vRest.y<1.16)","!(vTint.g>.5&&vRest.y<1.175)")
open(O+'app.js','w').write(s)
