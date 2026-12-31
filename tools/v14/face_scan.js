// 量每個動作、每塊肌肉從哪一側看得到（開發頁的主控台貼上執行，要 localhost 的 __w）。
// 做法：16 個方位各畫一次肌肉編號圖，器械用黑色蓋上，數那塊肌肉有幾個像素；預設視角看不到最多時的 55% 才記一個新方位，外層看不到、深層看得到就記 1。
// 結果貼進 face.json。加新動作後要重跑，沒有的動作會用預設視角。
(async()=>{const w=__w,{R,LAYERS,MV,IX,D,U}=w,ps=LAYERS[0].pick.parent,RTC=U.uId.value.renderTarget.constructor;w.pause();const S=200,rt=new RTC(S,S),black=new(LAYERS[0].pick.material.constructor)({color:0}),px=new Uint8Array(S*S*4),cam=w.cam.clone();cam.clearViewOffset();cam.aspect=1;cam.fov=30;cam.updateProjectionMatrix();
const ids=D.names.map(n=>n[1]>1?(n[1]>>1)-1:-1),AZ=Array.from({length:16},(_,i)=>i*Math.PI/8),cuts={all:[-.5,-.5,-.5],deep:[-.5,-.5,.42]},F={},dist=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)));
for(const m of MV){if(!IX[m.id])continue;const base=m.az??.72,az=[base,...AZ],el=m.el||.16,res={};
 for(const t of[.06,.46]){await w.show(m.id,t);w.pause();w.pose();w.equip();for(const L in cuts){LAYERS.forEach((l,i)=>{l.cut.value=cuts[L][i];l.pick.visible=cuts[L][i]<.34});
  az.forEach((a,ai)=>{const y=m.y||.86,r=4.6*Math.max(1,(m.w||1.6)/1.9);cam.position.set(Math.sin(a)*Math.cos(el)*r,Math.sin(el)*r+y,Math.cos(a)*Math.cos(el)*r+m.z);cam.up.set(0,1,0);cam.lookAt(0,y,m.z);cam.updateMatrixWorld();
   R.setClearColor(0,0);R.setRenderTarget(rt);R.autoClear=true;R.clear();const su=R.shadowMap.autoUpdate;R.shadowMap.autoUpdate=false;R.render(ps,cam);R.autoClear=false;const sc=w.scene,bg=sc.background,ly=cam.layers.mask;sc.background=null;sc.overrideMaterial=black;cam.layers.set(1);R.render(sc,cam);cam.layers.mask=ly;sc.overrideMaterial=null;sc.background=bg;R.autoClear=true;R.shadowMap.autoUpdate=su;
   R.readRenderTargetPixels(rt,0,0,S,S,px);R.setRenderTarget(null);const c={};for(let i=0;i<px.length;i+=4){const id=px[i]+px[i+1]*256-1;if(id>=0&&ids[id]>=0)c[ids[id]]=(c[ids[id]]||0)+1}for(const k in IX[m.id])((res[k]||={})[L]||=Array(17).fill(0))[ai]+=c[w.G_(k)]||0})}}
 for(const k in res){let L='all',c=res[k].all,mx=Math.max(...c);const dm=Math.max(...res[k].deep);if(mx<90&&dm>mx*1.5){L='deep';c=res[k].deep;mx=dm}let a=null;if(c[0]<.55*mx){let b=-1,bd=9;c.forEach((v,i)=>{if(i&&v>=.75*mx&&dist(az[i],base)<bd){bd=dist(az[i],base);b=i}});a=+az[b].toFixed(2)}if(a!==null||L==='deep')(F[m.id]||={})[k]=L==='deep'?[a,1]:[a]}}
console.log(JSON.stringify(F))})()
