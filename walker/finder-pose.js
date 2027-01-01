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
