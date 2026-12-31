// paste into the console of the new shell on localhost (it needs window.__w and a small receiver on 8799 that saves the posted picture)
const w=window.__w,R=FX.R,cam=FX.cam,c=R.domElement,S=480,cols=8,rows=9,tile=240,T=FX.T;
window.mkSheet=async(day,name)=>{const M=document.createElement('canvas');M.width=cols*tile;M.height=rows*tile;const g=M.getContext('2d');FX.theme(day);FX.lay('all');FX.look(2);
 for(const[i,m]of FX.MV.entries()){await w.show(m.id,0);w.pause();const ix=FX.IX[m.id]||{},lead=Object.keys(ix).filter(k=>ix[k][0]===1).sort((a,b)=>ix[b][1]-ix[a][1])[0];let t=.12;const d=lead&&FX.D.groups[FX.G_(lead)][m.id];if(d?.c){let b=-1;for(let p=0;p<60;p++){const v=FX.at(d.c,p/60);if(v>b+1e-6){b=v;t=p/60}}}if(m.T>=7)t=FX.partOf(m.id)===6?.5:.25;m.t=t;m.rate=0;
  for(let j=0;j<50;j++){m.t=t;w.step(.033)}
  R.setPixelRatio(1);R.setSize(S,S,false);cam.clearViewOffset();cam.aspect=1;cam.updateProjectionMatrix();const az=m.az??.72,el=m.el||.16,tan=Math.tan(cam.fov*Math.PI/360),h=1.86*(m.k||1)*1.02,dd=Math.max(h/2/tan,m.w*.98/2/tan),to=new T.Vector3(0,m.y||.86,m.z||0);
  cam.up.set(0,1,0);cam.position.set(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el)).multiplyScalar(dd).add(to);cam.lookAt(to);cam.updateMatrixWorld();w.draw();g.drawImage(c,0,0,c.width,c.height,(i%cols)*tile,Math.floor(i/cols)*tile,tile,tile)}
 const b=await new Promise(r=>M.toBlob(r,'image/jpeg',.86));await fetch('http://127.0.0.1:8799/'+name,{method:'POST',mode:'no-cors',body:b});FX.refit();return b.size};
// await mkSheet(false,'thd'); await mkSheet(true,'thl')
