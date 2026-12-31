// ---------- her clothes: a fitted short-sleeved top and 9/10 leggings, as skin that is pushed out a few millimetres and coloured. Where a garment ends is one curve, used for the cloth and for the skin under it alike.
// Lengths are in metres of her own resting body (times FUP, because she is drawn as tall as the man): sleeve from the shoulder joint along the arm, neckline front and back (lowest point, half width, rise), hem of the top, waistband, trouser hem
const FUP=1.0833,FW=(u=>({sh:[.123*u,1.279*u,-.004*u],dir:[.1705,-.9845,-.0194],SL:.135*u,nf:1.262*u,nb:1.298*u,wf:.060*u,wb_:.056*u,nr:.07*u,lo:.992*u,wb:1.012*u,hem:.165*u,chest:[1.06*u,1.235*u,.02*u,.014*u],hip:[.66*u,.99*u,-9,.012*u]}))(FUP);
const FEMF=(()=>{const f=x=>x.toFixed(5),w=FW;return`uniform float uFem;varying vec3 vPf;
float dTee(vec3 p,float arm){float ax=abs(p.x),kk=smoothstep(${f(-.035*FUP)},${f(.015*FUP)},p.z),yn=mix(${f(w.nb)},${f(w.nf)},kk),wn=mix(${f(w.wb_)},${f(w.wf)},kk),d=1.;if(p.y>yn)d=ax-wn*sqrt(min(1.,(p.y-yn)/${f(w.nr)}));
 if(arm>.5)return min(d,${f(w.SL)}-((ax-${f(w.sh[0])})*${f(w.dir[0])}+(p.y-${f(w.sh[1])})*(${f(w.dir[1])})+(p.z-(${f(w.sh[2])}))*(${f(w.dir[2])})));return min(d,p.y-${f(w.lo)});}
float dLeg(vec3 p,float arm){return arm>.5?-1.:min(p.y-${f(w.hem)},${f(w.wb)}-p.y);}
`})();
