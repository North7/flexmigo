# engine for the new shell: the shipped walker/app.js with a handful of hooks, so the old controls stay in a hidden block and the new interface drives it. python3 mkengine.py
import re
s=open('../walker/app.js').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a));s=s.replace(a,b)
rep("function freeBox(){","function freeBox(){if(window.FXbox)return window.FXbox();")
rep("const f=freeBox(),cx=f.w/2,","const f=freeBox(),cx=f.x+f.w/2,")
m=re.search(r"\$\('ax'\)\.innerHTML=\((\{.*?\})\[m\.id\]\|\|\['站直','最低點','站直'\]\)",s,re.S);assert m
s=s.replace(m.group(0),"$('ax').innerHTML=(AXL[m.id]||['站直','最低點','站直'])");s=s.replace("function cardText(){","const AXL="+m.group(1)+";\nfunction cardText(){FX.hooks.change?.();",1)
rep("function ui(){","function ui(){FX.hooks.frame?.();")
rep("if(location.hostname==='localhost')window.__w=","window.__w=")
rep("// ---------- interaction state\n","// ---------- interaction state\nconst FX=window.FX={hooks:{}};\n")
api="""Object.defineProperties(FX,Object.getOwnPropertyDescriptors({T,R,scene,cam,ctl,D,MV,mv,TOOL,PART,GRP,IX,AIM,FACE,SAY,AXL,BAND,band,dat,amp,lvl,at,say,find,short,G_,LAYERS,U,SKIN,srcText,partOf,
 get mode(){return mode},get want(){return want},get playing(){return playing},get speed(){return speed},set speed(v){speed=v},get sel(){return sel},get side(){return selSide},get day(){return day},get dressed(){return dressed},get phase(){return mod(mode.t)},
 go(id){face=null;setMot(id);choose(id)},jump(id,k){chosen=1;jump(id,k)},toggle,theme,pick(i,s){chosen=1;pick(i,s)},lay(v){setLay(v)},look(v){lkTo=+(v===1);tnTo=+(v===2);relook()},get lookNow(){return tnTo?2:lkTo?1:0},view(k){if(k!=='q')face=null;setView(k);goView(k)},get viewNow(){return view},refit(){size();if(view)goView(view)},
 hold(on){if(on){FX._was=playing;playing=false;mode.rate=0;icon()}else if(FX._was){playing=true;icon()}},seek(x){const m=mode;m.t=m===mv.walk?Math.max(0,Math.floor(m.t)+x):mod(x);if(m===mv.walk)start=Math.floor(m.t*2)-9}}));
"""
rep("setLook(1,0);await R.compileAsync(scene,cam);",api+"setLook(1,0);await R.compileAsync(scene,cam);")
rep("$('load').classList.add('off');","$('load').classList.add('off');FX.hooks.ready?.();")
rep("chosen=1,pick((n[1]>>1)-1,n[1]&1,n[0])});","chosen=1,pick((n[1]>>1)-1,n[1]&1,n[0]),FX.hooks.tap?.()});")
rep("$('now').innerHTML='這個動作沒載到，檢查網路後再點一次'","$('now').innerHTML='這個動作沒載到，檢查網路後再點一次';FX.hooks.fail?.()")
rep("hold(on){","free(){fly=null;view='';setView('')},get flying(){return!!fly},hold(on){")
open('app.js','w').write(s);print('ok',len(s))
