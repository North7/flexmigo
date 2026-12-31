// ---------- equipment: plain steel, rubber and vinyl, so the only bright colours left are the muscles
const PADB=.115,SEAT=[.285,-.27],HAND=[.315,.455,-.365],HDIR=[.616,.788];
const EQ=(()=>{const std=(day,night,o)=>{const m=new T.MeshStandardMaterial({roughness:.5,metalness:0,envMapIntensity:.8,...o});m.userData={day:new T.Color(day),night:new T.Color(night)};return m};
  const steel=std('#b9b7b1','#9a9893',{metalness:.75,roughness:.34}),dark=std('#45443f','#34332f',{roughness:.62}),rub=std('#33322f','#2a2927',{roughness:.82}),pad=std('#6d675d','#4d4942',{roughness:.7}),frameM=std('#d3cec3','#6f6b63',{roughness:.5}),line=new T.LineBasicMaterial({transparent:true});
  const mats=[steel,dark,rub,pad,frameM],ez=(g,p,q=22)=>{const e=new T.LineSegments(new T.EdgesGeometry(g,q),line);p.add(e)},mesh=(g,m,par,x=0,y=0,z=0)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;ez(g,o);par.add(o);return o};
  const rod=(a,b,r,m,par,n=20)=>{const A=new T.Vector3(...a),B=new T.Vector3(...b),d=B.clone().sub(A),o=mesh(new T.CylinderGeometry(r,r,d.length(),n),m,par);o.position.copy(A).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());return o};
  const bar=(a,b,w,h,m,par)=>{const A=new T.Vector3(...a),B=new T.Vector3(...b),d=B.clone().sub(A),o=mesh(new T.BoxGeometry(w,h,d.length()),m,par);o.position.copy(A).addScaledVector(d,.5);o.quaternion.setFromRotationMatrix(new T.Matrix4().lookAt(B,o.position,Math.abs(d.x)+Math.abs(d.z)<1e-6?new T.Vector3(0,0,1):o.up));return o};
  // a slab with rounded corners, thickness along z
  const slab=(w,h,t,r,b=.012)=>{const s=new T.Shape(),x=w/2-b,y=h/2-b;r=Math.min(r,x,y);s.moveTo(-x+r,-y);s.lineTo(x-r,-y);s.absarc(x-r,-y+r,r,-Math.PI/2,0);s.lineTo(x,y-r);s.absarc(x-r,y-r,r,0,Math.PI/2);s.lineTo(-x+r,y);s.absarc(-x+r,y-r,r,Math.PI/2,Math.PI);s.lineTo(-x,-y+r);s.absarc(-x+r,-y+r,r,Math.PI,Math.PI*1.5);
    const g=new T.ExtrudeGeometry(s,{depth:t-2*b,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelSegments:4,curveSegments:8});g.translate(0,0,-t/2+b);return g};
  // Olympic 20 kg disc: 45 cm across, raised rim and hub
  const disc=(par,x,R,t)=>{const s=Math.sign(x)||1,p=[[.026,-t/2],[.058,-t/2],[.062,-t*.30],[R*.80,-t*.30],[R*.84,-t/2],[R-.004,-t/2],[R,-t/2+.004],[R,t/2-.004],[R-.004,t/2],[R*.84,t/2],[R*.80,t*.30],[.062,t*.30],[.058,t/2],[.026,t/2]].map(q=>new T.Vector2(q[0],q[1]));const o=mesh(new T.LatheGeometry(p,56),rub,par,x);o.rotation.z=-Math.PI/2*s;const h=mesh(new T.CylinderGeometry(.034,.034,t*1.04,28),steel,par,x);h.rotation.z=Math.PI/2;return o};
  const G={};
  const barbell=()=>{const g=new T.Group();rod([-.655,0,0],[.655,0,0],.014,steel,g,24);for(const s of[-1,1]){rod([s*.655,0,0],[s*.685,0,0],.036,steel,g,28);rod([s*.685,0,0],[s*1.10,0,0],.025,steel,g,28);disc(g,s*.712,.225,.052);rod([s*.742,0,0],[s*.782,0,0],.038,dark,g,28)}return g};
  G.rdl=barbell();G.bsquat=barbell();
  const turn=(o,a)=>{o.rotation.x=a;return o};
  // hip thrust: the bar wears a foam sleeve, the upper back rests on the edge of a flat bench
  {const g=G.thrust=new T.Group(),b=G.tbar=barbell();rod([-.20,0,0],[.20,0,0],.046,rub,b,28);g.add(b);turn(mesh(slab(1.06,.34,.085,.05,.02),pad,g,0,.387,-.145),Math.PI/2);mesh(slab(.98,.26,.02,.02,.004),dark,g,0,.335,-.145).rotation.x=Math.PI/2;
    for(const s of[-1,1]){bar([s*.38,.33,-.145],[s*.38,.05,-.145],.05,.05,frameM,g);bar([s*.38,.03,-.36],[s*.38,.03,.07],.06,.05,frameM,g)}bar([-.38,.06,-.145],[.38,.06,-.145],.04,.04,frameM,g)}
  // calf raise: a low block, the balls of the feet on its edge
  {const g=G.calf=new T.Group();mesh(new T.BoxGeometry(.62,.120,.36),frameM,g,0,.058,.253);mesh(slab(.60,.34,.018,.012,.004),rub,g,0,.121,.253).rotation.x=Math.PI/2}
  // weight stack: guide rods, plates that wait and plates that ride up
  const stack=(par,x,z)=>{const g=new T.Group();g.position.set(x,0,z);par.add(g);for(const s of[-1,1]){bar([s*.19,.03,0],[s*.19,1.26,0],.05,.06,frameM,g);rod([s*.08,.05,0],[s*.08,1.24,0],.009,steel,g)}bar([-.21,1.26,0],[.21,1.26,0],.05,.06,frameM,g);bar([-.21,.03,0],[.21,.03,0],.05,.06,frameM,g);
    for(let i=0;i<7;i++)mesh(new T.BoxGeometry(.28,.033,.12),rub,g,0,.085+i*.037,0);const up=new T.Group();g.add(up);for(let i=0;i<5;i++)mesh(new T.BoxGeometry(.28,.033,.12),rub,up,0,.344+i*.037,0);rod([0,.51,0],[0,.60,0],.012,steel,up);return up};
  // seat of the sitting machines, sized around this body: hip at H, trunk leaning back by `lean`
  const seat=(g,H,lean,tilt)=>{const up=[Math.cos(lean),-Math.sin(lean)],bk=[-Math.sin(lean),-Math.cos(lean)],T_=(a,b)=>[H[1]+up[0]*a+bk[0]*b,H[2]+up[1]*a+bk[1]*b],P=(a,b,x=0)=>{const q=T_(a,b);return[x,q[0],q[1]]};
    turn(mesh(slab(.40,.70,.08,.06,.018),pad,g,...P(.36,PADB+.04)),-lean);turn(mesh(slab(.33,.64,.022,.03,.004),dark,g,...P(.36,PADB+.092)),-lean);bar(P(.12,PADB+.12),P(.60,PADB+.12),.05,.05,frameM,g);
    const c=Math.cos(tilt),s=Math.sin(tilt);turn(mesh(slab(.40,.40,.085,.05,.018),pad,g,0,H[1]-.140,H[2]+.115),-Math.PI/2-tilt);turn(mesh(slab(.33,.33,.022,.03,.004),dark,g,0,H[1]-.192,H[2]+.115),-Math.PI/2-tilt);
    bar([0,H[1]-.21,H[2]+.10],[0,.05,H[2]+.10],.07,.07,frameM,g);bar([0,H[1]-.23,H[2]+.24],[0,H[1]-.23,H[2]-.24],.05,.05,frameM,g);bar([0,H[1]-.23,H[2]-.22],P(.13,PADB+.12),.05,.05,frameM,g);
    bar([0,.03,.30],[0,.03,-1.02],.07,.06,frameM,g);bar([-.30,.03,.22],[.30,.03,.22],.06,.06,frameM,g);bar([-.30,.03,-.62],[.30,.03,-.62],.06,.06,frameM,g);
    // grips beside the seat
    const h=[.305,.545,-.20],d=[.208,.978];for(const s of[-1,1]){const a=[s*h[0],h[1]-d[0]*.075,h[2]-d[1]*.075],b=[s*h[0],h[1]+d[0]*.075,h[2]+d[1]*.075];rod(a,b,.0145,rub,g);rod(a,[s*h[0],h[1]-.23,h[2]-.05],.011,steel,g);rod(b,[s*h[0],h[1]-.23,h[2]+.05],.011,steel,g);bar([s*(h[0]+.012),h[1]-.235,h[2]],[0,h[1]-.235,h[2]],.04,.04,frameM,g)}};
  const RD=Math.PI/180;
  {const g=G.legext=new T.Group(),H=[0,.56,-.22];seat(g,H,20*RD,4*RD);G.lestack=stack(g,0,-1.0);
    const K=[H[1]+.42*Math.sin(3*RD),H[2]+.42*Math.cos(3*RD)],a=G.learm=new T.Group();a.position.set(0,K[0],K[1]);g.add(a);
    for(const s of[-1,1]){const w=mesh(new T.CylinderGeometry(.045,.045,.03,28),dark,a,s*.215,0,0);w.rotation.z=Math.PI/2;bar([s*.215,0,0],[s*.215,-.33,.085],.03,.045,frameM,a);bar([s*.215,K[0],K[1]],[s*.215,H[1]-.20,H[2]+.24],.035,.05,frameM,g);bar([s*.215,H[1]-.20,H[2]+.24],[0,H[1]-.20,H[2]+.24],.04,.04,frameM,g)}
    rod([-.215,-.33,.088],[.215,-.33,.088],.013,steel,a);rod([-.165,-.33,.088],[.165,-.33,.088],.047,pad,a,32)}
  {const g=G.legcurl=new T.Group(),H=[0,.74,-.02],v=(a,l,n)=>[H[1]+Math.cos(a)*l-Math.sin(a)*n,H[2]+Math.sin(a)*l+Math.cos(a)*n];
    // trunk pad under chest and belly, thigh pad under the front of the thighs
    {const q=v(95*RD,.30,.158);turn(mesh(slab(.40,.62,.08,.05,.018),pad,g,0,...q),95*RD);const r=v(95*RD,.30,.21);turn(mesh(slab(.33,.56,.022,.03,.004),dark,g,0,...r),95*RD)}
    {const q=v(78*RD,-.175,.140);turn(mesh(slab(.40,.32,.08,.05,.018),pad,g,0,...q),78*RD);const r=v(78*RD,-.175,.192);turn(mesh(slab(.33,.26,.022,.03,.004),dark,g,0,...r),78*RD)}
    bar([0,.50,.50],[0,.49,-.36],.06,.06,frameM,g);bar([0,.48,.42],[0,.03,.42],.06,.06,frameM,g);bar([0,.47,-.24],[0,.03,-.24],.06,.06,frameM,g);bar([0,.03,1.14],[0,.03,-.62],.07,.06,frameM,g);for(const z of[-.58,.60])bar([-.30,.03,z],[.30,.03,z],.06,.06,frameM,g);G.lcstack=stack(g,0,1.12);
    const h=[.27,.30,.52],d=[.259,.966];for(const s of[-1,1]){rod([s*h[0],h[1]-d[0]*.075,h[2]-d[1]*.075],[s*h[0],h[1]+d[0]*.075,h[2]+d[1]*.075],.0145,rub,g);rod([s*h[0],h[1]-d[0]*.075,h[2]-d[1]*.075],[0,.27,.42],.012,steel,g)}
    const K=v(78*RD,-.42,-.0),a=G.lcarm=new T.Group();a.position.set(0,...K);g.add(a);for(const s of[-1,1]){const w=mesh(new T.CylinderGeometry(.045,.045,.03,28),dark,a,s*.215,0,0);w.rotation.z=Math.PI/2;bar([s*.215,0,0],[s*.215,-.335,-.10],.03,.045,frameM,a);bar([s*.215,...K],[s*.215,.47,-.30],.035,.05,frameM,g);bar([s*.215,.47,-.30],[0,.47,-.30],.04,.04,frameM,g)}
    rod([-.215,-.335,-.10],[.215,-.335,-.10],.013,steel,a);rod([-.165,-.335,-.10],[.165,-.335,-.10],.045,pad,a,32)}
  // sitting hip machines: one arm for each leg, turning about the hip; the pad outside the knee for opening, inside for closing
  for(const[k,out]of[['hipabd',1],['hipadd',-1]]){const g=G[k]=new T.Group(),H=[0,.56,-.22];seat(g,H,14*RD,0);G[k+'S']=stack(g,0,-.98);G[k+'A']=[1,-1].map(s=>{const a=new T.Group();a.position.set(s*.087,H[1],H[2]);g.add(a);const x=s*(out>0?.108:-.092);
      const p=mesh(slab(.24,.17,.05,.04,.014),pad,a,x,-.005,.345);p.rotation.y=Math.PI/2;const q=mesh(slab(.18,.12,.016,.02,.003),dark,a,x+s*out*.031,-.005,.345);q.rotation.y=Math.PI/2;
      const ox=x+s*out*.045;bar([ox,-.03,.345],[ox,-.265,.345],.035,.04,frameM,a);bar([ox,-.265,.345],[0,-.265,.02],.04,.045,frameM,a);const f=s*(out>0?.150:-.075);bar([ox,-.265,.345],[f,-.29,.42],.035,.04,frameM,a);bar([f,-.28,.42],[f,-.495,.44],.035,.035,frameM,a);const pg=mesh(slab(.13,.19,.02,.02,.004),rub,a,s*-.002,-.487,.475);pg.rotation.x=Math.PI/2;bar([f,-.503,.45],[s*-.03,-.503,.45],.03,.02,frameM,a);return a});
    for(const s of[-1,1]){const w=mesh(new T.CylinderGeometry(.04,.04,.10,28),dark,g,s*.087,H[1]-.265,H[2])}}
  // 45 degree leg press, sized around this body: hip at H, plate sliding along the rail
  {const g=G.press=new T.Group(),sl=G.sled=new T.Group(),q=Math.SQRT1_2,H=[.455,-.36];g.add(sl);
    const at=(u,v)=>[H[0]+(u+v)*q,H[1]+(u-v)*q];   // u along the rail (up and forward), v square to it (up and back)
    const P=(x,u,v)=>{const[y,z]=at(u,v);return[x,y,z]};
    for(const s of[-1,1]){bar(P(s*.33,-.02,-.20),P(s*.33,1.30,-.20),.05,.07,frameM,g);rod(P(s*.33,.10,-.145),P(s*.33,1.26,-.145),.016,steel,g);
      bar([s*.33,.035,-.98],[s*.33,.035,.80],.06,.07,frameM,g);bar([s*.33,.07,.62],[s*.33,at(1.22,-.24)[0],.62],.05,.05,frameM,g);bar([s*.33,.07,-.40],[s*.33,.31,-.40],.05,.05,frameM,g)}
    for(const z of[-.95,.77])bar([-.36,.035,z],[.36,.035,z],.06,.07,frameM,g);{const[y,z]=at(1.28,-.20);bar([-.355,y,z],[.355,y,z],.05,.07,frameM,g)}
    // seat and back pad, tilted with the trunk
    const lean=58*Math.PI/180,up=[Math.cos(lean),-Math.sin(lean)],bk=[-Math.sin(lean),-Math.cos(lean)],T_=(a,b)=>[H[0]+up[0]*a+bk[0]*b,H[1]+up[1]*a+bk[1]*b];
    {const[y,z]=T_(.36,PADB+.045),o=mesh(slab(.42,.80,.09,.06,.018),pad,g,0,y,z);o.rotation.x=-lean;const[y1,z1]=T_(.36,PADB+.105),b=mesh(slab(.34,.74,.025,.03,.004),dark,g,0,y1,z1);b.rotation.x=-lean;bar([-.33,T_(.18,PADB+.14)[0],T_(.18,PADB+.14)[1]],[.33,T_(.18,PADB+.14)[0],T_(.18,PADB+.14)[1]],.05,.05,frameM,g);const c=T_(.62,PADB+.13);bar([0,c[0],c[1]],[0,.06,c[1]-.02],.05,.05,frameM,g);bar([-.33,.035,c[1]-.02],[.33,.035,c[1]-.02],.05,.06,frameM,g)}
    {const o=mesh(slab(.42,.30,.085,.05,.018),pad,g,0,SEAT[0],SEAT[1]);o.rotation.x=-Math.PI/2-.42;const b=mesh(slab(.34,.24,.025,.03,.004),dark,g,0,SEAT[0]-.05,SEAT[1]+.02);b.rotation.x=o.rotation.x;bar([-.33,SEAT[0]-.085,SEAT[1]+.02],[.33,SEAT[0]-.085,SEAT[1]+.02],.05,.05,frameM,g)}
    // hand grips beside the seat
    for(const s of[-1,1]){const h=HAND,d=HDIR;rod([s*h[0],h[1]-d[0]*.075,h[2]-d[1]*.075],[s*h[0],h[1]+d[0]*.075,h[2]+d[1]*.075],.0145,rub,g);const e=[s*h[0],h[1]-d[0]*.075,h[2]-d[1]*.075];rod(e,[s*.33,.10,e[2]+.02],.012,steel,g)}
    // sled: foot plate, side arms on the rail, one disc on each side
    const pl=mesh(slab(.62,.50,.03,.03,.005),dark,sl,0,0,0);pl.rotation.x=-Math.PI/4;pl.position.set(0,(.087+.10)*q,(.087-.10)*q);G.plate=pl;
    for(let i=-3;i<=3;i++){const o=new T.Mesh(new T.BoxGeometry(.54,.004,.004),steel);o.position.set(0,i*.062,-.017);pl.add(o)}
    const S=(x,u,v)=>[x,(u+v)*q,(u-v)*q];for(const s of[-1,1]){bar(S(s*.30,.08,-.17),S(s*.30,.08,.30),.05,.05,frameM,sl);rod(S(s*.33,-.06,-.145),S(s*.33,.22,-.145),.030,dark,sl);rod(S(s*.30,.30,-.05),S(s*.60,.30,-.05),.024,steel,sl);const o=new T.Group();o.position.set(...S(0,.30,-.05));sl.add(o);disc(o,s*.44,.225,.05);bar(S(s*.30,.08,-.05),S(s*.30,.36,-.05),.05,.05,frameM,sl)}
    bar(S(-.30,.08,.27),S(.30,.08,.27),.05,.05,frameM,sl);bar(S(-.30,.08,-.10),S(.30,.08,-.10),.05,.05,frameM,sl)}
  const KEYS=['rdl','press','bsquat','thrust','calf','legext','legcurl','hipabd','hipadd'];for(const k of KEYS){G[k].visible=false;scene.add(G[k])}
  return{G,KEYS,mats,line,paint(d){for(const m of mats)m.color.copy(d?m.userData.day:m.userData.night);line.color.set(d?'#4a443b':'#0d0d0c')}}})();
// each piece follows the same numbers as the body: the bar sits in the hands, the plate under the feet
const RIDE={
  rdl:(g,at,e,v)=>{const b=at(e.bar);g.position.set(0,b[0]-(1-v)*.10,b[1])},
  bsquat:(g,at,e,v)=>{const b=at(e.bar);g.position.set(0,b[0]+(1-v)*.10,b[1])},
  thrust:(g,at,e)=>{const b=at(e.bar);EQ.G.tbar.position.set(0,b[0],b[1])},
  press:(g,at,e)=>{const t=at(e.sled),q=Math.SQRT1_2;EQ.G.sled.position.set(0,e.hip[1]+t*q,e.hip[2]+t*q)},
  legext:(g,at,e)=>{const k=at(e.knee);EQ.G.learm.rotation.x=k-93*Math.PI/180;EQ.G.lestack.position.y=(1.745-k)*.24},
  legcurl:(g,at,e)=>{const k=at(e.knee);EQ.G.lcarm.rotation.x=k+78*Math.PI/180;EQ.G.lcstack.position.y=(k-.157)*.24},
  hipabd:(g,at,e)=>{const a=at(e.open);EQ.G.hipabdA.forEach((o,i)=>o.rotation.y=i?-a:a);EQ.G.hipabdS.position.y=(a-.087)*.5},
  hipadd:(g,at,e)=>{const a=at(e.open);EQ.G.hipaddA.forEach((o,i)=>o.rotation.y=i?-a:a);EQ.G.hipaddS.position.y=(.646-a)*.5}};
function equip(){let any=0,wide=0;for(const k of EQ.KEYS){const m=mv[k],g=EQ.G[k],s=share(m),v=s>=1?1:clamp((s-.35)/.6);g.visible=v>.002&&!!m.eq;if(!g.visible)continue;any=Math.max(any,v);if(k!=='calf')wide=1;const at=a=>{const x=mod(m.t)*a.length,i=Math.floor(x),f=x-i,p=a[i%a.length],q=a[(i+1)%a.length];return Array.isArray(p)?p.map((u,j)=>u+(q[j]-u)*f):p+(q-p)*f};
    for(const q of EQ.mats)if(q.alphaHash!==v<1){q.alphaHash=v<1;q.needsUpdate=true}for(const q of EQ.mats)q.opacity=v;EQ.line.opacity=v*tn*.75;EQ.line.visible=tn>.01;g.position.set(0,0,0);RIDE[k]?.(g,at,m.eq,v);g.position.y+=lift}
  const c=key.shadow.camera,w=any>.01&&wide?1.75:1.1;if(c.right!==w){c.left=-w;c.right=w;c.top=w+.2;c.bottom=-w-.2;c.updateProjectionMatrix()}}
