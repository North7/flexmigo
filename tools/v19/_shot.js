// montage: list of [move,t,bone,[bind point],az,el,dist] , az/el in world unless frame='b'
const w=window.__w;let M;
export async function shots(list,{cols=3,W=520,H=420,name='x',skin=1,light}={}){
  document.querySelector(`#lay [data-v=${skin?'skin':'all'}]`).click();const c=w.R.domElement;w.R.setPixelRatio(1);w.R.setSize(W,H,false);
  M=document.createElement('canvas');M.width=cols*W;M.height=Math.ceil(list.length/cols)*H;const g=M.getContext('2d');w.pause();w.theme(!!light);
  let i=0;for(const [id,t,b,p,az,el,d,fr] of list){await w.show(id,t);w.pause();w.SKIN.x=skin;const m=w.mv[id];for(let k=0;k<400&&skin&&!(m.cloth&&m.cloth.tex);k++){w.step(0);await new Promise(r=>setTimeout(r,15))}
    m.t=t;m.rate=0;w.step(0);w.SKIN.x=skin;w.step(0);const B=w.U.uB.value[b],v=w.cam.position.clone().set(...p).applyMatrix4(B);let dir=w.cam.position.clone().set(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el)),up=w.cam.position.clone().set(0,1,0);
    if(fr){dir.transformDirection(B);up.transformDirection(B)}
    w.cam.clearViewOffset();w.cam.aspect=W/H;w.cam.updateProjectionMatrix();w.cam.up.copy(up);w.cam.position.copy(v).addScaledVector(dir,d);w.cam.lookAt(v);w.cam.updateMatrixWorld();w.draw();g.drawImage(c,0,0,W,H,(i%cols)*W,Math.floor(i/cols)*H,W,H);g.fillStyle='#fff';g.font='14px sans-serif';g.fillText(`${id} ${t} az${az} el${el}`,(i%cols)*W+8,Math.floor(i/cols)*H+18);i++}
  const b=await new Promise(r=>M.toBlob(r,'image/jpeg',.88));await fetch('http://127.0.0.1:8799/'+name,{method:'POST',mode:'no-cors',body:b});return b.size}
