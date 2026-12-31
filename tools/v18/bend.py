# cleaner inside of the elbow: the two sides are told apart sharply, and the bend takes over from blended bones more gradually. python v18/bend.py <walker>
import sys
O=sys.argv[1].rstrip('/')+'/';s=open('v18/app_online.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
r("w=smoothstep(-.004,.040,r0)*smoothstep(.12,.60,t)*far;","w=smoothstep(arm?0.:-.004,.055,r0)*smoothstep(.12,.60,t)*far;")
r("g=pow(H*H*H+x*x*x,1./3.),k=","g=length(vec2(H,x)),k=")
r("{float e=mix(.024,arm?.0060:.0105,smoothstep(.0,.036,r0));","{float e=mix(.024,.0003,smoothstep(.0,.015,r0));")
r("lim=g/max(T,1e-3);r=mix(r,-log(exp(-r*260.)+exp(-lim*260.))/260.,","lim=g/max(T,1e-3)+(arm?.0010:0.),sk=arm?420.:260.;r=mix(r,min(r,lim)-log(1.+exp(-abs(r-lim)*sk))/sk,")
r("as*=1.-.55*vBend.x*(arm>.5?","as*=1.-(arm>.5?.72*smoothstep(.35,.8,vBend.x)*smoothstep(.1,.6,vNr.z)*exp(-pow((vRest.y-1.122)/.0032,2.)):0.);as*=1.-.55*vBend.x*(arm>.5?")
# the tendon drawn across the front of a straight elbow goes slack as it bends; left standing it pushed through the fold
r("h+=.0020*(.4+k)*cp(q,vec3(.207,1.175,.046),vec3(.212,1.122,.041),.0060)-.0024*bp(","h+=(1.-smoothstep(.15,.5,k))*(.0014*cp(q,vec3(.207,1.175,.046),vec3(.212,1.122,.041),.0060)-.0024*bp(")
r("vec3(.209,1.114,.041),vec3(.014,.012,.014));}","vec3(.209,1.114,.041),vec3(.014,.012,.014)));}")
# bumps of the relief fade beside the crease of a bent joint, so none carries a point across it
r("const BENDV=`{","const BENDV=`{float fz=1.;")
r(" if(vRest.y<.60||aC.g>127.&&vRest.y<1.20)transformed="," fz=aC.g>127.?1.-smoothstep(.15,.5,be.x)*smoothstep(-.012,.004,vRest.z)*(1.-smoothstep(.012,.040,abs(vRest.y-1.122))):1.-smoothstep(.15,.5,be.x)*smoothstep(-.010,-.024,vRest.z)*(1.-smoothstep(.012,.040,abs(vRest.y-.4685)));\n if(vRest.y<.60||aC.g>127.&&vRest.y<1.20)transformed=")
r("+normal*form(vRest,normal,aC.g/255.,be),1.)","+normal*fz*form(vRest,normal,aC.g/255.,be),1.)")
r("transformed=hinge(vRest+normal*((vRest.y<.60","transformed=hinge(vRest+normal*fz*((vRest.y<.60")
open(O+'app.js','w').write(s)
