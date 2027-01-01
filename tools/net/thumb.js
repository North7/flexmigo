await import('./cap.js');const w=window.__w,R=FX.R,cam=FX.cam,c=R.domElement,T=FX.T,S=96,tile=96;
const mk=async(day,name,id='latraise',t=.5)=>{FX.theme(day);const m=FX.mv[id];await w.show(id,t);w.pause();FX.lay('all');FX.look(2);await FX.net(true);requestAnimationFrame=()=>0;for(let n=0;n<160;n++){m.t=t;w.step(.033)}
 FX.scene.background=new T.Color(day?'#ebe7e0':'#151513');FX.scene.traverse(o=>{if(o.geometry?.type==='PlaneGeometry')o.layers.mask=0});
 for(const[q,dd,ex,up]of[['a',.95,0,.19],['b',.8,0,.18],['c',.68,0,.18]]){const M=document.createElement('canvas');M.width=M.height=c.width||288;M.width=M.height=288;const g=M.getContext('2d');g.imageSmoothingQuality='high';
 const th=w.B.thorax,c0=FX.D.c0[th],to=new T.Vector3(c0[0]+ex,c0[1]+up,c0[2]).applyMatrix4(FX.U.uB.value[th]),az=.42,el=.1,d=dd;R.setPixelRatio(3);R.setSize(S,S,false);cam.clearViewOffset();cam.aspect=1;cam.updateProjectionMatrix();cam.up.set(0,1,0);cam.position.set(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el)).multiplyScalar(d).add(to);cam.lookAt(to);cam.updateMatrixWorld();w.draw();g.drawImage(c,0,0,c.width,c.height,0,0,288,288);
 const b=await new Promise(r=>M.toBlob(r,'image/png'));await fetch('/'+name+q+'.png',{method:'POST',body:b})}FX.net(false)};
window.shoot=()=>job(async()=>{await mk(false,'lkd');await mk(true,'lkl')});
