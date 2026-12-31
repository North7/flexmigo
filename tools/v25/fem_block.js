// ---------- the woman's body (fem.bin, fem.json: research/build-scripts/v25/fem.py). She is drawn as tall as the man and lives in his resting space:
// each bone gets one more scale and her joint centre, each point a small shift (aF). Her pose is his pose stood on her own bone lengths, then moved so that what carries her (feet, hands or seat) stays where his is; a bar follows her hands.
const FEM={on:false,geo:null,wear:[],S:[],C1:[],db:V3(),pm:Array.from({length:NB},V3),a:V3(),b:V3(),da:V3(),dz:V3(),
  hang:new Set('pullup chinup dip legraise invrow pushup plank climber birddog sideplank'.split(' ')),
  seat:new Set('press legext legcurl hipabd hipadd bench fly dbbench incline incdb cgbench skull crunch situp deadbug twist pulldown sapulldown row dbpress wristcurl revwrist forearmrot backext'.split(' ')),
  nobar:new Set('press legext legcurl hipabd hipadd calf'.split(' ')),
  tree:[[1,0],[2,1],[3,0],[5,3],[6,5],[7,6],[12,0],[14,12],[15,14],[16,15],[21,1],[22,21],[8,22],[9,8],[10,9],[11,10],[23,1],[24,23],[17,24],[18,17],[19,18],[20,19]],
  G:[new T.Vector3(.26,.812,.0805),new T.Vector3(-.26,.812,.0805)],
  kind(m){return this.hang.has(m.id)?1:this.seat.has(m.id)?2:0},
  // how far she has to move so that what carries her meets what carries him: 0 feet (the lower one counts), 1 hands, 2 seat (nothing)
  delta(P,k,o){const{pm,a,C1,S}=this;o.set(0,0,0);
    if(k===0){const w=clamp(.5+(pm[15].y-pm[6].y)/.08);o.copy(pm[6]).sub(P[6].p).multiplyScalar(w).add(a.copy(pm[15]).sub(P[15].p).multiplyScalar(1-w));o.y+=C1[6].y-C0[6].y}
    else if(k===1)for(const i of[0,1]){const h=i?20:11;o.add(a.copy(this.G[i]).sub(C0[h]).multiplyScalar(1-S[h].x).applyQuaternion(P[h].q).add(pm[h]).sub(P[h].p).multiplyScalar(.5))}
    return o},
  pose(P){const{pm,a,b,C1,S,da,dz}=this;for(let i=0;i<NB;i++)pm[i].copy(P[i].p);
    for(const[i,p]of this.tree)P[i].p.copy(C1[i]).sub(C1[p]).applyQuaternion(P[p].q).add(P[p].p);
    // the kneecap slides on the thigh: his slide, at her size
    for(const[i,p]of[[4,3],[13,12]]){a.copy(C0[i]).sub(C0[p]).applyQuaternion(P[p].q).add(pm[p]);b.copy(pm[i]).sub(a).multiplyScalar(S[p].x);P[i].p.copy(C1[i]).sub(C1[p]).applyQuaternion(P[p].q).add(P[p].p).add(b)}
    this.delta(P,this.kind(A),da);if(Z&&blend>0)da.lerp(this.delta(P,this.kind(Z),dz),ease(blend));for(let i=0;i<NB;i++)P[i].p.add(da);
    this.db.set(0,0,0);for(const i of[0,1]){const h=i?20:11;this.db.add(a.copy(this.G[i]).sub(C0[h]).multiplyScalar(S[h].x-1).applyQuaternion(P[h].q).add(P[h].p).sub(pm[h]).multiplyScalar(.5))}},
  async set(on){if(on&&!this.geo)await this.load();this.on=!!on;U.uFem.value=on?1:0;if(this.geo){const nb=SKIN.mesh[0].geometry.attributes.normal.data;nb.array.set(this.nrm[on?1:0]);nb.needsUpdate=true}},
  async load(){const[j,buf]=await Promise.all([fetch('fem.json').then(r=>r.json()),fetch('fem.bin').then(r=>r.arrayBuffer())]),raw=new Int16Array(buf),s=j.s,c1=j.c1,c0=D.c0;
    if(Math.abs(j.up-FUP)>2e-4)console.warn('fem.json was made for another height factor',j.up,FUP);
    this.C1=c1.map(c=>new T.Vector3(...c));this.S=s.map(x=>new T.Vector3(x,x,x));
    // what is left of her shape once the bones are scaled, per point, in his resting space
    const res=(g,o)=>{const pa=g.attributes.position,P=pa.data?pa.data.array:pa.array,st=pa.data?pa.data.stride:3,J=g.attributes.aJ.array,W=g.attributes.aW.array,n=pa.count,F=new Int16Array(n*3),sb=new Float32Array(n);
      for(let i=0;i<n;i++){let ss=0,tx=0,ty=0,tz=0,ws=0;for(let q=0;q<4;q++){const w=W[i*4+q];if(!w)continue;const b=J[i*4+q],k=s[b];ws+=w;ss+=w*k;tx+=w*(c1[b][0]-k*c0[b][0]);ty+=w*(c1[b][1]-k*c0[b][1]);tz+=w*(c1[b][2]-k*c0[b][2])}
        ss/=ws;sb[i]=ss;F[i*3]=Math.round((raw[o+i*3]-tx/ws*1e4)/ss-P[i*st]);F[i*3+1]=Math.round((raw[o+i*3+1]-ty/ws*1e4)/ss-P[i*st+1]);F[i*3+2]=Math.round((raw[o+i*3+2]-tz/ws*1e4)/ss-P[i*st+2])}
      g.setAttribute('aF',new T.BufferAttribute(F,3));return{F,sb}};
    const geos=[SKIN.mesh[0].geometry,...LAYERS.map(l=>l.mesh.geometry),SKIN.shell[0].geometry],done=new Set;let o=0,R=null;
    for(const n of j.n){const g=geos.find(g=>g.attributes.position.count===n&&!done.has(g));if(g){done.add(g);const r=res(g,o);if(g===geos[0])R=r}else console.warn('fem.bin: no shape with',n,'points');o+=n*3}
    const g=geos[0],n=g.attributes.position.count,X=new Float32Array(n*3),ix=g.index.array,arm=g.attributes.aC.array,u=FUP,sm=t=>t*t*(3-2*t);for(let i=0;i<n*3;i++)X[i]=raw[i]*1e-4;
    g.setAttribute('aPf',new T.BufferAttribute(raw.slice(0,n*3),3));
    const vnorm=(P,ix,n)=>{const N=new Float32Array(n*3);for(let f=0;f<ix.length;f+=3){const a=ix[f]*3,b=ix[f+1]*3,c=ix[f+2]*3,ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2],vx=P[c]-P[a],vy=P[c+1]-P[a+1],vz=P[c+2]-P[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const q of[a,b,c]){N[q]+=x;N[q+1]+=y;N[q+2]+=z}}
      for(let i=0;i<n;i++){const l=Math.hypot(N[i*3],N[i*3+1],N[i*3+2])||1;N[i*3]/=l;N[i*3+1]/=l;N[i*3+2]/=l}return N};
    const N=vnorm(X,ix,n),nb=g.attributes.normal.data.array,m0=nb.slice(),m1=nb.slice();for(let i=0;i<n;i++)for(let k=0;k<3;k++)m1[i*4+k]=Math.round(N[i*3+k]*127);this.nrm=[m0,m1];
    // the garments (tried out in research/build-scripts/v24/wear_mock.js). No smoothing along the mesh: it shrinks coarse and fine parts by different amounts. Chest and hips are evened out by distance instead
    const{sh,dir,SL,nf,nb:nbk,wf,wb_:wbk,nr,lo,wb,hem}=FW;
    const tee=(x,y,z,e,ar)=>{const ax=Math.abs(x),kk=sm(clamp((z+.035*u)/(.05*u))),yn=nbk+(nf-nbk)*kk,wn=wbk+(wf-wbk)*kk;if(y>yn-e&&ax<wn*Math.sqrt(clamp((y-yn+e)/nr))+e)return false;if(ar>.5)return(ax-sh[0])*dir[0]+(y-sh[1])*dir[1]+(z-sh[2])*dir[2]<SL-e;return y>=lo+e};
    const bot=(x,y,z,e,ar)=>ar<.5&&y>hem+e&&y<wb-e;
    const wearGeo=(kind,off0,C)=>{const test=kind?tee:bot,keep=[],used=new Uint8Array(n),ar=i=>kind?(arm[i*4+1]>127?1:0):arm[i*4+1]/255;
      for(let f=0;f<ix.length;f+=3){const a=ix[f],b=ix[f+1],c=ix[f+2];if(!kind&&(arm[a*4+1]+arm[b*4+1]+arm[c*4+1])/765>.75)continue;let any=false;for(const v of[a,b,c])if(test(X[v*3],X[v*3+1],X[v*3+2],-.02*u,kind?ar(v):0))any=true;if(any){keep.push(a,b,c);used[a]=used[b]=used[c]=1}}
      const p=X.slice(),ch=new Uint8Array(n);for(let i=0;i<n;i++)ch[i]=used[i]&&arm[i*4+1]<77&&X[i*3+1]>C[0]&&X[i*3+1]<C[1]&&X[i*3+2]>C[2]?1:0;
      {const sig=C[3],cell=sig*2,area=new Float32Array(n);for(let f=0;f<keep.length;f+=3){const a=keep[f],b=keep[f+1],c=keep[f+2],ux=X[b*3]-X[a*3],uy=X[b*3+1]-X[a*3+1],uz=X[b*3+2]-X[a*3+2],vx=X[c*3]-X[a*3],vy=X[c*3+1]-X[a*3+1],vz=X[c*3+2]-X[a*3+2],q=Math.hypot(uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx)/6;area[a]+=q;area[b]+=q;area[c]+=q}
       const grid=new Map,K=(x,y,z)=>(Math.floor(x/cell)+512)+(Math.floor(y/cell)+512)*1024+(Math.floor(z/cell)+512)*1048576;
       for(let i=0;i<n;i++)if(used[i]&&arm[i*4+1]<128){const k=K(X[i*3],X[i*3+1],X[i*3+2]);let L=grid.get(k);if(!L)grid.set(k,L=[]);L.push(i)}
       for(let i=0;i<n;i++){if(!ch[i])continue;const x=X[i*3],y=X[i*3+1],z=X[i*3+2];let sx=0,sy=0,sz=0,sw=0;
        for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++)for(let c=-2;c<=2;c++){const L=grid.get(K(x+a*cell,y+b*cell,z+c*cell));if(!L)continue;for(const j of L){const dx=X[j*3]-x,dy=X[j*3+1]-y,dz=X[j*3+2]-z,d2=dx*dx+dy*dy+dz*dz;if(d2>9*sig*sig)continue;
          // on the hips only skin that faces the same way counts, so the two thighs do not pull toward each other
          const w=area[j]*Math.exp(-d2/(2*sig*sig))*(kind?1:Math.max(0,N[i*3]*N[j*3]+N[i*3+1]*N[j*3+1]+N[i*3+2]*N[j*3+2]));sx+=w*X[j*3];sy+=w*X[j*3+1];sz+=w*X[j*3+2];sw+=w}}
        if(sw>0){const t=sm(clamp(Math.min(y-C[0],C[1]-y)/(.03*u)));p[i*3]=x+(sx/sw-x)*t;p[i*3+1]=y+(sy/sw-y)*t;p[i*3+2]=z+(sz/sw-z)*t}}}
      // cloth lies closer to the skin at its edges (not at the bottom of the top, which lies over the waistband)
      const F=R.F.slice(),P2=new Float32Array(n*3);
      for(let i=0;i<n;i++){if(!used[i])continue;const x=X[i*3],y=X[i*3+1],z=X[i*3+2],a=ar(i);let ed=0;for(let e=.002*u;e<=.0201*u;e+=.002*u){if(test(x,kind&&a<.5?Math.max(y,lo+.03*u):y,z,e,a))ed=e;else break}
        const off=off0*(.22+.78*sm(Math.min(1,ed/(.02*u))));for(let k=0;k<3;k++){P2[i*3+k]=p[i*3+k]+N[i*3+k]*off;F[i*3+k]=R.F[i*3+k]+Math.round((P2[i*3+k]-X[i*3+k])/R.sb[i]*1e4)}}
      const wg=new T.BufferGeometry;for(const k in g.attributes)wg.setAttribute(k,g.attributes[k]);wg.setAttribute('aF',new T.BufferAttribute(F,3));wg.setAttribute('aBelly',new T.BufferAttribute(new Float32Array(n),1));wg.setIndex(keep);   // no swelling over a working muscle: on skin it is 3 mm with a hard edge where the muscle ends, which showed on the leggings as a step above the knee
      wg.setAttribute('normal',new T.BufferAttribute(vnorm(P2,keep,n),3));return wg};
    const cut={value:-9};
    for(const[name,kind,off,C,ord]of[['fleg',0,.004*u,FW.hip,6],['ftee',1,.0055*u,FW.chest,8]]){const wg=wearGeo(kind,off,C);for(const pre of[1,0]){const m=new T.Mesh(wg,patch(new T.MeshBasicMaterial(pre?{colorWrite:false,transparent:true,forceSinglePass:true,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:8}:{transparent:true,depthWrite:false,forceSinglePass:true}),cut,name+(pre?'pre':'')));m.frustumCulled=false;m.renderOrder=ord+(pre?0:1);m.visible=false;scene.add(m);this.wear.push(m)}}
    this.geo=geos}};
