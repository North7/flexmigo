// 把正確的姿勢改成做錯的樣子：直接改當下這一格的骨架（P：每根骨頭的位置和方向），男女共用，不需要另外的動作檔。
// 原則：只改那個錯法真的會動到的關節；手、腳、膝蓋碰著東西的就留在原位，中間的關節重算。由 finder.js 在 FX.bend 裡呼叫。
const FX=window.FX,{T,B}=FX,V=()=>new T.Vector3,X=new T.Vector3(1,0,0);
const UP=['clavL','scapL','clavR','scapR'],ARM=s=>['hum','ulna','rad','hand'].map(n=>B[n+s]),LEG=s=>['thigh','pat','shank','foot','toe'].map(n=>B[n+s]);
const q=new T.Quaternion,d=V(),e=V(),f=V();
const spin=(P,L,o,r)=>L.forEach(i=>{P[i].p.sub(o).applyQuaternion(r).add(o);P[i].q.premultiply(r)});
// 手掌留在 W、方向 hq，肩膀在現在的位置，手肘自己重算
const reach=(P,s,W,hq)=>{const[h,u,ra,w]=ARM(s).map(n=>P[n]),H=h.p.clone(),K0=u.p.clone(),W0=w.p.clone(),l1=H.distanceTo(K0),l2=K0.distanceTo(W0),a=W.clone().sub(H),n=Math.min(a.length(),(l1+l2)*.999);a.normalize();
  const c=(l1*l1-l2*l2+n*n)/(2*n),hh=Math.sqrt(Math.max(0,l1*l1-c*c)),po=K0.clone().sub(H);po.addScaledVector(a,-po.dot(a)).normalize();const K=H.clone().addScaledVector(a,c).addScaledVector(po,hh);
  q.setFromUnitVectors(d.copy(K0).sub(H).normalize(),e.copy(K).sub(H).normalize());h.q.premultiply(q);
  q.setFromUnitVectors(d.copy(W0).sub(K0).normalize(),e.copy(W).sub(K).normalize());ra.p.sub(K0).applyQuaternion(q).add(K);u.q.premultiply(q);ra.q.premultiply(q);u.p.copy(K);w.p.copy(W0).sub(K0).applyQuaternion(q).add(K);w.q.copy(hq)};
const hands=P=>['L','R'].map(s=>[P[B['hand'+s]].p.clone(),P[B['hand'+s]].q.clone()]),TRUNK=[B.thorax,B.head,...UP.map(n=>B[n])],ARMS=[...ARM('L'),...ARM('R')];
// a>0 腰往前挺（過度後彎），a<0 腰圓掉；弧度
export function lumbar(P,a){const H=hands(P),pe=P[B.pelvis],th=P[B.thorax];
  const M=V().addVectors(P[B.humL].p,P[B.humR].p).multiplyScalar(.5),sh=['L','R'].map(s=>P[B['hum'+s]].p.clone()),hd=P[B.head].q.clone(),hp=P[B.head].p.clone();
  const r=new T.Quaternion().setFromAxisAngle(X,a),o=pe.p.clone();
  pe.q.premultiply(r);const t0=th.p.clone(),t1=t0.clone().sub(o).applyQuaternion(r).add(o),mv=t1.clone().sub(t0);
  const up=[B.thorax,B.head,...UP.map(n=>B[n]),B.humL,B.humR];up.forEach(i=>P[i].p.add(mv));
  const m1=M.clone().add(mv).sub(t1).normalize(),m2=M.clone().sub(t1).normalize(),r2=new T.Quaternion().setFromUnitVectors(m1,m2);
  const hq=['L','R'].map(s=>P[B['hum'+s]].q.clone());spin(P,up,t1,r2);P[B.head].q.copy(hd);P[B.head].p.lerp(hp,.85);
  ['L','R'].forEach((s,i)=>{P[B['hum'+s]].q.copy(hq[i]);d.copy(P[B['hum'+s]].p).sub(sh[i]);ARM(s).slice(1).forEach(j=>P[j].p.add(d));reach(P,s,...H[i])})}
// 髖移動 v，腳不動，膝蓋跟著
export function hips(P,v){const H=hands(P),L=[B.pelvis,B.thorax,B.head,...UP.map(n=>B[n]),...ARM('L'),...ARM('R')];
  const keep=P[B.thorax].p.clone(),sh=V().addVectors(P[B.humL].p,P[B.humR].p).multiplyScalar(.5);
  P[B.pelvis].p.add(v);
  for(const s of'LR'){const[h,p,k,a]=LEG(s).map(i=>P[i]),H0=h.p.clone(),K0=k.p.clone(),H=H0.clone().add(v),A=a.p,l1=H0.distanceTo(K0),l2=K0.distanceTo(A);
    const u=A.clone().sub(H),n=Math.min(u.length(),(l1+l2)*.9995);u.normalize();const c=(l1*l1-l2*l2+n*n)/(2*n),hh=Math.sqrt(Math.max(0,l1*l1-c*c)),po=K0.clone().sub(H);po.addScaledVector(u,-po.dot(u)).normalize();
    const K=H.clone().addScaledVector(u,c).addScaledVector(po,hh);
    q.setFromUnitVectors(d.copy(K0).sub(H0).normalize(),e.copy(K).sub(H).normalize());h.q.premultiply(q);p.q.premultiply(q);p.p.sub(K0).applyQuaternion(q).add(K);
    q.setFromUnitVectors(d.copy(A).sub(K0).normalize(),e.copy(A).sub(K).normalize());k.q.premultiply(q);h.p.copy(H);k.p.copy(K)}
  // 上身繞著肩膀轉，讓腰接得上
  const r=new T.Quaternion().setFromUnitVectors(d.copy(keep).sub(sh).normalize(),e.copy(keep).add(v).sub(sh).normalize());
  const qs=['L','R'].map(s=>P[B['hum'+s]].q.clone()),ps=['L','R'].map(s=>P[B['hum'+s]].p.clone()),hq=P[B.head].q.clone(),hp=P[B.head].p.clone();
  const up=[B.thorax,B.head,...UP.map(n=>B[n]),B.humL,B.humR];spin(P,up,sh,r);P[B.head].q.copy(hq);P[B.head].p.lerp(hp,.85);
  ['L','R'].forEach((s,i)=>{P[B['hum'+s]].q.copy(qs[i]);d.copy(P[B['hum'+s]].p).sub(ps[i]);ARM(s).slice(1).forEach(j=>P[j].p.add(d));reach(P,s,...H[i])})}
// 整條腿、整隻手再抬高
export const swing=(P,s,a,leg=1)=>{const L=leg?LEG(s):ARM(s);spin(P,L,P[L[0]].p.clone(),new T.Quaternion().setFromAxisAngle(X,a))};
// 上半身繞著腰往後翻 b 弧度；arms=1 時手掌留在原地，手肘自己伸直
export function arch(P,b,arms){const o=P[B.pelvis].p.clone().lerp(P[B.thorax].p,.7),H=hands(P);spin(P,[...TRUNK,...ARMS],o,new T.Quaternion().setFromAxisAngle(X,-b));if(arms)['L','R'].forEach((s,i)=>reach(P,s,...H[i]))}
// 跪著：大腿繞膝蓋轉 a 弧度（a>0 屁股往後坐、a<0 往前上方抬），膝蓋和小腿不動；整個上身跟著髖走，再繞髖轉 b 弧度（b>0 胸口往下），手掌不動
export function kneel(P,a,b=0){const H=hands(P),c0=P[B.thighL].p.clone().add(P[B.thighR].p).multiplyScalar(.5),r=new T.Quaternion().setFromAxisAngle(X,-a);
  for(const s of'LR'){const[h,p,k]=LEG(s).map(i=>P[i]),K=k.p.clone();for(const o of[h,p]){o.p.sub(K).applyQuaternion(r).add(K);o.q.premultiply(r)}}
  const c1=P[B.thighL].p.clone().add(P[B.thighR].p).multiplyScalar(.5),mv=c1.clone().sub(c0),all=[B.pelvis,...TRUNK,...ARMS];all.forEach(i=>P[i].p.add(mv));if(b)spin(P,all,c1,new T.Quaternion().setFromAxisAngle(X,b));
  ['L','R'].forEach((s,i)=>reach(P,s,...H[i]))}

// ---------- 肩頸
// 聳肩：鎖骨繞著胸口那端往上抬 a、往前帶 f（弧度），肩胛和整隻手跟著走；hold=1 時手握著固定的東西，手掌不動
export function shrug(P,a,f=0,hold=0,S='LR'){const H=hands(P),tq=P[B.thorax].q,Z=d.set(0,0,1).applyQuaternion(tq).clone(),Y=d.set(0,1,0).applyQuaternion(tq).clone(),I=new T.Quaternion;
  for(const s of S){const g=s==='L'?1:-1,c=P[B['clav'+s]],b=P[B['scap'+s]],r=new T.Quaternion().setFromAxisAngle(Z,a*g).multiply(q.setFromAxisAngle(Y,-f*g)),v=b.p.clone().sub(c.p).applyQuaternion(r).add(c.p).sub(b.p);
    c.q.premultiply(r);b.q.premultiply(I.identity().slerp(r,.4));b.p.add(v);ARM(s).forEach(i=>P[i].p.add(v));if(hold)reach(P,s,...H[s==='L'?0:1])}}
// 前臂撐地時聳肩：手肘和前臂不動，上臂往頭的方向倒，肩膀擠到耳朵旁
export function sink(P,a){for(const s of'LR'){const h=P[B['hum'+s]],K=P[B['ulna'+s]].p,p0=h.p.clone(),up=d.copy(P[B.head].p).sub(P[B.thorax].p).normalize().clone(),ax=e.copy(p0).sub(K).cross(up).normalize().clone();
    spin(P,[B['hum'+s]],K,q.setFromAxisAngle(ax,a).clone());const v=h.p.clone().sub(p0);P[B['scap'+s]].p.add(v);const c=P[B['clav'+s]],b=P[B['scap'+s]];c.q.premultiply(q.setFromUnitVectors(d.copy(b.p).sub(v).sub(c.p).normalize(),e.copy(b.p).sub(c.p).normalize()))}}
// 坐著或靠著時整個上身繞髖往後倒 a（a<0 往前），手掌不動
export function rock(P,a){const H=hands(P),o=P[B.thighL].p.clone().add(P[B.thighR].p).multiplyScalar(.5);spin(P,[B.pelvis,...TRUNK,...ARMS],o,new T.Quaternion().setFromAxisAngle(X,-a));['L','R'].forEach((s,i)=>reach(P,s,...H[i]))}

// ---------- 膝蓋
// 膝蓋內夾：髖和腳踝不動，膝蓋繞著「髖到腳踝」這條線往身體中間轉 a；骨頭長度不變
export function knees(P,a,S='LR'){const m=P[B.thighR].p.clone().sub(P[B.thighL].p);
  for(const s of S){const[h,p,k,f]=LEG(s),u=P[f].p.clone().sub(P[h].p).normalize(),g=Math.sign(e.copy(u).cross(d.copy(P[k].p).sub(P[h].p)).dot(m))*(s==='L'?1:-1);spin(P,[h,p,k],P[h].p.clone(),new T.Quaternion().setFromAxisAngle(u,a*g))}}
// 髖到 H、腳踝到 A，膝蓋自己重算（A0：腳踝原本的位置）
const legTo=(P,s,H,A,A0)=>{const[h,p,k]=LEG(s).map(i=>P[i]),H0=h.p.clone(),K0=k.p.clone(),l1=H0.distanceTo(K0),l2=K0.distanceTo(A0),u=A.clone().sub(H),n=Math.min(u.length(),(l1+l2)*.9995);u.normalize();
  const c=(l1*l1-l2*l2+n*n)/(2*n),hh=Math.sqrt(Math.max(0,l1*l1-c*c)),po=K0.clone().sub(H0);po.addScaledVector(u,-po.dot(u)).normalize();const K=H.clone().addScaledVector(u,c).addScaledVector(po,hh);
  q.setFromUnitVectors(d.copy(K0).sub(H0).normalize(),e.copy(K).sub(H).normalize());h.q.premultiply(q);p.q.premultiply(q);p.p.sub(K0).applyQuaternion(q).add(K);
  q.setFromUnitVectors(d.copy(A0).sub(K0).normalize(),e.copy(A).sub(K).normalize());k.q.premultiply(q);h.p.copy(H);k.p.copy(K)};
// 腳跟離地 a：腳繞著前腳掌轉，膝蓋跟著彎
export function heel(P,s,a){const[h,,,f,t]=LEG(s),A0=P[f].p.clone();spin(P,[f],P[t].p.clone(),new T.Quaternion().setFromAxisAngle(X,a));legTo(P,s,P[h].p.clone(),P[f].p.clone(),A0)}
// 只彎膝蓋：大腿不動，小腿繞膝蓋轉 a
export const flex=(P,s,a)=>{const[,,k,f,t]=LEG(s);spin(P,[k,f,t],P[k].p.clone(),new T.Quaternion().setFromAxisAngle(X,a))};
// 單腳站（s 是站著的腳）：屁股往外頂 a，骨盆另一側往下掉 b；另一隻腳踩在大腿上，跟著大腿走，上身保持直立
export function lean(P,s,a,b){const o=s==='L'?'R':'L',g=s==='L'?1:-1,Z=new T.Vector3(0,0,1),[h,p,k,f]=LEG(s),[h2,,,f2,t2]=LEG(o),h0=P[h].p.clone(),r=new T.Quaternion().setFromAxisAngle(Z,-a*g),r2=new T.Quaternion().setFromAxisAngle(Z,b*g);
  const A0=P[f2].p.clone(),foot=P[f].p.clone();spin(P,[h,p,k,f2,t2],foot,r);const v=P[h].p.clone().sub(h0),pe=P[B.pelvis],H2=P[h2].p.clone().add(v).sub(P[h].p).applyQuaternion(r2).add(P[h].p),t0=P[B.thorax].p.clone(),j=pe.p.clone().lerp(t0,.5);
  const w=j.clone().add(v).sub(P[h].p).applyQuaternion(r2).add(P[h].p).sub(j);pe.p.add(v);spin(P,[B.pelvis],P[h].p.clone(),r2);[...TRUNK,...ARMS].forEach(i=>P[i].p.add(w));legTo(P,o,H2,P[f2].p.clone(),A0)}


// ---------- 臀部
// 四足跪姿抬腿（s 是抬起的那隻）：骨盆繞著撐地那邊的髖往上翻開 a，抬起的腿跟著走；胸口跟一半，手掌和撐地的膝蓋不動
export function roll(P,s,a){const o=P[B['thigh'+(s==='L'?'R':'L')]].p.clone(),g=s==='L'?1:-1,Z=new T.Vector3(0,0,1),H=hands(P),pe=P[B.pelvis],p0=pe.p.clone();spin(P,[B.pelvis,...LEG(s)],o,new T.Quaternion().setFromAxisAngle(Z,a*g));
  const v=pe.p.clone().sub(p0).multiplyScalar(.5),c=P[B.thorax].p.clone(),hq=P[B.head].q.clone(),up=[...TRUNK,...ARMS];up.forEach(i=>P[i].p.add(v));spin(P,up,c.add(v),new T.Quaternion().setFromAxisAngle(Z,a*g*.3));P[B.head].q.copy(hq);
  ['L','R'].forEach((x,i)=>reach(P,x,...H[i]))}

// ---------- 肩膀
// 側躺時身體往後倒 a：骨盆、上身和手一起繞著身體的長軸翻，腳留在原地
export function tip(P,a){const pe=P[B.pelvis],o=pe.p.clone(),u=P[B.thorax].p.clone().sub(o).normalize(),F=new T.Vector3(0,0,1).applyQuaternion(P[B.thorax].q),g=Math.sign(u.clone().cross(F).y)||1,r=new T.Quaternion().setFromAxisAngle(u,a*g);
  const H=['L','R'].map(s=>P[B['thigh'+s]].p.clone().sub(o).applyQuaternion(r).add(o));spin(P,[B.pelvis,...TRUNK,...ARMS],o,r);['L','R'].forEach((s,i)=>{const A=P[B['foot'+s]].p.clone();legTo(P,s,H[i],A,A)})}

// ---------- 小腿
// 腳趾沒往後彎：腳趾繞著根部轉回去 a，扳著腳趾的那隻手跟著退到腳掌
export function toes(P,s,a){const t=P[B['toe'+s]],f=P[B['foot'+s]],X1=new T.Vector3(1,0,0).applyQuaternion(f.q),h=P[B['hand'+s]],W=f.p.clone().sub(t.p).normalize().multiplyScalar(.06*a).add(h.p);spin(P,[B['toe'+s]],t.p.clone(),new T.Quaternion().setFromAxisAngle(X1,a));reach(P,s,W,h.q.clone())}
