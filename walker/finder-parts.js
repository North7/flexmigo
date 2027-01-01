// 從身體找動作：每個部位一張表，要加部位就在這裡加一張。流程和畫面在 finder.js，怎麼把姿勢改成錯的在 finder-pose.js。
// 一張表：dot 身體上的點和 ring 圈的位置（掛在哪根骨頭、靜止時的座標，z 的正負是它在正面還是背面），any 從哪一面看動作都畫圈；cam 清單頁的鏡頭 [高度,方向,高,寬]；set 一整套；num 小圖下面那行；
// ask 兩頁警訊題（er 急診、now 今天看醫生、doc 先看醫生）；M 每個動作在這個部位看的錯法。同一個動作在不同部位可以看不同的錯
import{lumbar,hips,swing,arch,kneel,shrug,sink,rock,knees,heel,flex,lean,roll}from './finder-pose.js';
const FX=window.FX,{T}=FX,V=(x,y,z)=>new T.Vector3(x,y,z),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
export const A=(u,t)=>`<a href="${u}" target="_blank" rel="noopener">${t}</a>`;
const NHS2=A('https://www.nhs.uk/live-well/exercise/physical-activity-guidelines-for-adults-aged-19-to-64/','NHS'),hs=u=>'https://www.nhs.uk/'+u;
// 每個動作：key 最看得清楚的時刻；env 一次動作裡哪一段錯得最多；bad 怎麼錯；no／ok 一句話；src 這個錯法的出處；lo 只做前面這一段（蹲淺）；其餘是鏡頭
// 出處的細節在 research/健身動作標準要點.md、research/拉伸標準要點.md、research/瑜伽標準要點.md
const NASM='https://www.nasm.org/resource-center/exercise-library/',ACE='https://www.acefitness.org/resources/everyone/exercise-library/',NSCA=['NSCA','https://wiu.edu/coehs/healthwellness/documents/exercise_science/lift.pdf'];
const up=t=>sm(.1,.42,t)*(1-sm(.58,.9,t)),low=t=>sm(.16,.46,t)*(1-sm(.54,.84,t));
// 產品裡這塊肌肉的數字：沒有實測的只寫等級
const pct=(id,key,name)=>{const d=FX.D.groups.find(g=>g.key===key)[id];return!d?'':d.lv?name+d.lv:d.uv?name+'很低':d.m?`${name} ${Math.round(d.m)}%`:''},str=t=>`<em>${t}</em>`;
export const PARTS=[
// ==================== 肩頸：會痠不換動作，同一組拿輕的（研究裡的人做的就是這幾個）
{name:'肩頸',days:'fxNeckDays',dot:['thorax',0,1.45,-.1],ring:()=>[['thorax',0,1.45,-.05]],any:1,rad:.15,cam:[1.22,2.72,1.1,.6],
 set:(home)=>[['鬆開',['neckside','doorway']],['練穩',['plank']],['練強',home?['frontraise','latraise','revfly','shrug']:['row','facepull','latraise','shrug']]],
 num:id=>({neckside:str('拉長頸側'),doorway:str('拉長胸口')})[id]||(id==='plank'?pct(id,'sa','前鋸'):pct(id,/row|facepull|revfly/.test(id)?'tzm':'tz','斜方')),
 sub:sore=>sore?'今天拿輕的':'',
 foot:(home,sore)=>sore?'更痛就停，去看醫生。':home?'在家這組要一對啞鈴。':'練強每週至少 2 天。',
 askT:'肩頸痠的同時，有這些嗎？',
 ask:[[['走路突然不穩，或大小便憋不住','er'],['手突然變笨，拿不好東西','er'],['臉歪一邊、手舉不住，或說話不清','er'],['脖子很僵，而且怕光','er'],['胸口痛，傳到手臂、脖子或下巴','er']],
  [['突然很痛，或很快變嚴重','now'],['手或腳沉重、沒力','now'],['脖子或手臂痛，還會發麻','now'],['兩片肩胛骨中間會痛','now'],['痛了幾週沒好','doc'],['吃了止痛藥也沒用','doc']]],
 er:'馬上打 119，別自己開車。',
 nhs:'英國 NHS '+[['symptoms/neck-pain-and-stiff-neck/','脖子痛'],['conditions/cervical-spondylosis/','頸椎退化'],['conditions/meningitis/symptoms/','腦膜炎'],['conditions/heart-attack/symptoms/','心臟病發']].map(x=>A(hs(x[0]),x[1])).join('、'),
 why:`<p>「斜方」是斜方肌出力佔全力多少：聳肩、側平舉、前平舉看上段，划船、臉拉、反向飛鳥看中段。全力是另外測的，所以會超過 100%。沒有實測的只寫等級。</p><p>每週至少練強 2 天：${NHS2}。</p><p>長期脖子痛的人練肩頸和手臂，可能有幫助；只做伸展可能不夠，剛開始痛的還沒有研究：${A('https://pmc.ncbi.nlm.nih.gov/articles/PMC9508492/','27 個試驗、2,485 人')}。</p><p>前平舉、側平舉、反向飛鳥、聳肩是研究用過的啞鈴動作，每週共 1 小時、做 20 週：${A('https://pmc.ncbi.nlm.nih.gov/articles/PMC6093121/','研究回顧')}。會痠時拿輕的，是我們排的。</p>`,
 M:{
 neckside:{key:.5,env:t=>sm(.1,.35,t)*(1-sm(.7,.92,t)),dim:.6,bad(P,k){shrug(P,.4*k,0,0,'L')},no:'肩膀跟著聳起來，脖子沒拉開',ok:'肩膀放低不動，頭慢慢倒向另一邊',src:['ColumbiaDoctors','https://www.columbiadoctors.org/health-library/multimedia/upper-trapezius-stretch/'],az:0,el:.05,w:1,h:1,y:1.05},
 doorway:{key:.5,env:t=>sm(.1,.35,t)*(1-sm(.7,.92,t)),dim:.5,bad(P,k){shrug(P,.34*k,0,1)},no:'肩膀聳起來，擠在耳朵旁',ok:'肩膀放低，胸口往前送',src:['Harvard Health','https://www.harvardhealth.org/staying-healthy/4-stretches-to-keep-your-shoulders-in-shape'],az:.5,el:.05,w:1.1,h:1.1,y:1.25},
 plank:{key:.5,env:()=>1,bad(P,k){sink(P,.36*k)},no:'肩膀擠到耳朵旁，脖子縮起來',ok:'肩膀在手肘正上方，離耳朵遠遠的',src:['ACE',ACE+'32/front-plank/'],az:1.5,el:.1,w:1.5,z:1.15},
 row:{key:.5,env:up,bad(P,k){rock(P,.42*k)},no:'身體往後倒，用體重在拉',ok:'身體坐直不晃，手肘往後拉',src:NSCA,az:1.5,el:.08,w:2.2,h:1.6,y:.75,z:.12},
 facepull:{key:.5,env:up,bad(P,k){shrug(P,.46*k,0,1)},no:'拉的時候聳肩，脖子在用力',ok:'肩膀往後往下，再把繩子拉向臉',src:['NASM',NASM+'face-pull'],az:2.75,el:.06,w:1.2,h:1.1,y:1.3,z:-.15},
 frontraise:{key:.5,env:up,bad(P,k){arch(P,.34*k)},no:'身體往後仰，用腰把手甩上去',ok:'身體站直，只有手往前抬到肩膀高',src:['ACE',ACE+'54/front-raise/'],az:1.4,el:.05,w:1.6,h:1.95},
 latraise:{key:.5,env:up,bad(P,k){shrug(P,.5*k)},no:'手抬起來時，肩膀也聳上去',ok:'肩膀放低，手抬到肩膀高就停',src:['ACE',ACE+'26/lateral-raise/'],az:.25,el:.05,w:1.75,h:1.1,y:1.3},
 revfly:{key:.5,env:()=>1,bad(P,k){lumbar(P,-.42*k)},no:'背拱起來，重量跑到腰',ok:'背打直不動，手往兩側打開',src:['ACE',ACE+'34/incline-reverse-fly/'],az:1.35,el:.1,w:1.6,h:1.6,y:.85},
 shrug:{key:.36,env:()=>1,bad(P,k,t){shrug(P,0,.5*k*Math.sin(2*Math.PI*t))},no:'肩膀往前繞圈',ok:'直直往上提，直直放下',src:['ACE',ACE+'75/standing-shrug/'],az:1.2,el:.1,w:1.1,h:1.1,y:1.25}}},
// ==================== 腰：會痠，背蹲換腿推、傳統硬舉換橋式（下背出力小很多）。在家都是徒手，會痠不痠同一組
{name:'腰',days:'fxBackDays',dot:['thorax',0,1.06,-.11],ring:()=>[['thorax',0,1.06,-.06]],rad:.18,cam:[1.06,2.72,1.48,.6],
 set:(home,sore)=>[['鬆開',['catcow','cobra','child']],['練穩',['birddog','deadbug']],['練強',home?['lunge','bridge','sideplank']:sore?['press','bridge']:['bsquat','deadlift','rdl','backext']]],
 // 被拉長的只寫「拉長背」，出力的寫產品裡的數字
 num:id=>FX.STX[id]?.ers?str('拉長背'):pct(id,'ers','下背'),
 foot:(home,sore)=>sore?'更痛就停，去看醫生。':home?'在家這組比較輕：下背最多 29%，傳統硬舉 80%。':'練強每週至少 2 天。',
 askT:'腰痠的同時，有這些嗎？',
 ask:[['兩腿都痛、麻，或沒力','下體或肛門周圍沒感覺','大小便或性功能突然變了','胸口也痛','剛出過嚴重意外，例如車禍'].map(q=>[q,'er']),
  ['發冷發熱，整個人不舒服','突然很痛，或很快變嚴重','晚上更痛，休息也沒比較好','咳嗽、打噴嚏、上大號時更痛','體重莫名變輕','背上有腫塊，或背的形狀變了','痛了幾週沒好，或影響日常生活'].map((q,i)=>[q,i<2?'now':'doc'])],
 er:'別自己開車，請人載你，或打 119。',
 nhs:A(hs('conditions/back-pain/'),'英國 NHS 背痛頁'),
 why:`<p>下背的數字是肌肉出力佔全力多少，不是腰椎受的壓力。「拉長背」是照骨架算的，不寫數字。</p><p>每週至少練強 2 天，徒手也算：${NHS2}。在家這組下背最多 29%，傳統硬舉是 80%。</p><p>長期腰痛的人練背和臀，減痛比一般運動多一點，練滿 12–16 週的比較明顯：${A('https://pmc.ncbi.nlm.nih.gov/articles/PMC7940464/','8 個試驗、408 人')}。</p>`,
 M:{
 catcow:{key:.35,env:t=>sm(.06,.3,t)*(1-sm(.82,.98,t)),bad(P,k){kneel(P,.42*k);lumbar(P,.16*k)},no:'整個人往後坐，只有屁股在動',ok:'手和膝蓋不動，只讓背拱起、塌下',src:['UMass','https://www.ummhealth.org/health-library/back-exercises-cat-and-cow'],az:1.5,el:.08,w:1.7,z:.2},
 cobra:{key:.5,env:t=>sm(.08,.32,t)*(1-sm(.7,.93,t)),bad(P,k){arch(P,.42*k,1)},no:'手硬撐太高，腰被擠住',ok:'用背把胸口抬起來，手輕輕扶',src:['Yoga Journal','https://www.yogajournal.com/poses/cobra-pose-2/'],az:1.45,el:.1,w:1.9,z:0},
 child:{key:.5,env:t=>sm(.12,.4,t)*(1-sm(.66,.9,t)),dim:.8,bad(P,k){kneel(P,-.5*k,.2*k)},no:'屁股沒坐到腳跟，腰沒拉開',ok:'屁股往後坐到腳跟，背放鬆拉長',src:['Cleveland Clinic','https://health.clevelandclinic.org/childs-pose'],az:1.5,el:.1,w:1.8,z:.15},
 birddog:{key:.25,env:t=>Math.sin(2*Math.PI*t)**2,bad(P,k,t){lumbar(P,.36*k);const r=t<.5;swing(P,r?'R':'L',.34*k);swing(P,r?'L':'R',-.3*k,0)},no:'手腳抬太高，腰塌下去',ok:'手腳抬到和背一樣高，腰不動',src:['ACE',ACE+'14/bird-dog/'],az:1.5,el:.1,w:2.5,z:.14},
 deadbug:{key:.25,env:t=>Math.sin(2*Math.PI*t)**2,bad(P,k){lumbar(P,.6*k)},no:'腰離開地面，拱起來',ok:'腰貼著地，貼不住就別再放低',src:['NASM',NASM+'dead-bug'],az:1.55,el:.03,w:1.45,z:-.3},
 bsquat:{key:.5,env:t=>sm(.22,.48,t)*(1-sm(.52,.78,t)),bad(P,k){lumbar(P,-.46*k)},no:'蹲到底時，腰圓掉了',ok:'背打直；腰快圓就停，不用蹲更低',src:['Stronger by Science','https://www.strongerbyscience.com/how-to-squat/'],az:2.15,el:.06,w:1.5,h:1.95},
 deadlift:{key:.5,env:t=>sm(.12,.44,t)*(1-sm(.56,.85,t)),bad(P,k){lumbar(P,-.46*k)},no:'拉起來前，腰就圓了',ok:'先把背打直，再用腳踩地拉起來',src:['Stronger by Science','https://www.strongerbyscience.com/how-to-deadlift/'],az:1.5,el:.06,w:1.5,h:1.95,y:.7},
 rdl:{key:.5,env:t=>sm(.12,.44,t)*(1-sm(.56,.85,t)),bad(P,k){lumbar(P,-.42*k)},no:'彎下去時，腰圓掉了',ok:'背打直，屁股往後推；腰快圓就停',src:['ACE','https://www.acefitness.org/continuing-education/certified/may-2025/8865/the-ace-do-it-better-series-the-romanian-deadlift/'],az:1.5,el:.06,w:1.5,h:1.95,y:.7},
 backext:{key:.985,env:t=>sm(.72,.97,t)+1-sm(0,.2,t),bad(P,k){arch(P,.48*k)},no:'抬過頭，腰往後折',ok:'身體成一直線就停',src:['UNMC','https://www.unmc.edu/cfhl/_documents/back_extensions_transcript.txt'],az:1.5,el:.08,w:2,h:1.85,y:.84},
 press:{key:.5,env:t=>sm(.2,.48,t)*(1-sm(.54,.8,t)),bad(P,k){hips(P,V(0,.06*k,.045*k));lumbar(P,-.5*k)},no:'放太低，屁股離開椅墊，腰圓掉',ok:'腰和屁股貼著椅墊，貼不住就停',src:NSCA,az:1.45,el:.08,w:1.75,z:-.35},
 bridge:{key:.5,env:t=>sm(.1,.45,t)*(1-sm(.6,.9,t)),bad(P,k){hips(P,V(0,.055*k,0));lumbar(P,.34*k)},no:'屁股頂太高，腰往後折',ok:'肩、髖、膝成一直線就停',src:['NASM',NASM+'floor-bridge'],az:1.45,el:.1,w:1.75,z:-.62},
 lunge:{key:.25,env:t=>Math.sin(2*Math.PI*t)**2,bad(P,k){arch(P,-.5*k)},no:'蹲下去時，上身往前倒',ok:'上身直直往下，不往前倒',src:NSCA,az:1.5,el:.06,w:1.7,h:1.95},
 sideplank:{key:.5,env:()=>1,bad(P,k){hips(P,V(0,-.11*k,0))},no:'腰沒撐住，屁股往下掉',ok:'頭到腳一直線，撐不住就休息',src:['NASM',NASM+'side-plank'],az:0,el:.1,w:2.1}}},
// ==================== 臀部：會痠，不拉臀、不側躺、不拿重的，只留橋式和蹲淺的徒手深蹲（試驗和醫院的課表都有這兩種）
{name:'臀部',days:'fxHipDays',dot:['pelvis',-.085,.9,-.12],ring:()=>[['pelvis',0,.9,-.08]],any:1,rad:.2,cam:[.9,2.72,1.4,.6],
 set:(home,sore)=>sore?[['練強',['bridge','squat']]]:[['鬆開',['figure4','hipflexor']],['練穩',['birddog','sideplank']],['練強',home?['lunge','bridge']:['thrust','rdl','hipabd']]],
 num:id=>({figure4:str('拉長臀'),hipflexor:str('拉長髖前'),squat:'蹲淺一點'})[id]||(/sideplank|hipabd/.test(id)?pct(id,'gm','臀側'):pct(id,'gx','臀')),
 sub:sore=>sore?'今天不拉臀，不拿重的':'',
 foot:(home,sore)=>sore?'更痛就停，去看醫生。先別翹腳，睡覺別壓著痠的那邊。':home?'在家這兩個比較輕：臀最多 31%，臀推 78%。':'練強每週至少 2 天。',
 askT:'臀或髖痠的同時，有這些嗎？',
 ask:[[['跌倒或受傷後很痛','er'],['不能走，或腳不能踩地','er'],['受傷後，腿發麻或沒感覺','er'],['兩腿都痛、麻，或沒力','er'],['下體或肛門周圍沒感覺，或大小便突然變了','er']],
  [['沒受傷，卻突然很痛','now'],['髖又腫又熱，或皮膚變色','now'],['發燒，整個人不舒服','now'],['早上僵硬超過半小時','doc'],['痛了兩週沒好，或一直復發','doc'],['影響日常生活或睡覺','doc']]],
 er:'別自己開車，請人載你，或打 119。',
 nhs:'英國 NHS '+[['symptoms/hip-pain/','髖痛'],['conditions/sciatica/','坐骨神經痛']].map(x=>A(hs(x[0]),x[1])).join('、'),
 why:`<p>數字是肌肉出力佔全力多少，不是髖關節受的壓力。「臀」是臀大肌，「臀側」是臀中肌。「拉長」是照骨架算的，不寫數字。</p><p>每週至少練強 2 天，徒手也算：${NHS2}。</p><p>髖外側長期痛、確診臀肌腱病變的人，物理治療師帶著練 8 週，77% 覺得明顯變好，沒處理的是 29%：${A('https://pmc.ncbi.nlm.nih.gov/articles/PMC5930290/','204 人的試驗')}。自己照著練，不一定有同樣效果。</p><p>髖退化性關節炎的人運動後，疼痛平均少 7 分（滿分 100），平常可能感覺不出來：${A('https://www.cochrane.org/evidence/CD007912_exercise-osteoarthritis-hip','10 個試驗、494 人')}。久坐的臀痠，還沒找到夠好的研究。</p><p>會痠時不拉臀、不翹腳、不壓著痠的那邊，照的是${A('https://www.cuh.nhs.uk/patient-information/gluteal-tendinopathy/','英國劍橋大學醫院的臀肌腱衛教')}；不拿重的，照的是 NHS 髖痛頁。不放側棒式和蹲淺一點，是我們排的。</p>`,
 M:{
 figure4:{key:.5,env:t=>sm(.1,.35,t)*(1-sm(.7,.92,t)),dim:.6,bad(P,k){lumbar(P,-.68*k)},no:'背駝起來，臀沒拉到',ok:'坐直，從髖往前傾',src:['英國 South Tees 醫院','https://www.southtees.nhs.uk/resources/gluteal-stretch-in-sitting/'],az:1.3,el:.06,w:1.3,h:1.5,y:.7},
 hipflexor:{key:.5,env:t=>sm(.1,.35,t)*(1-sm(.7,.92,t)),dim:.6,bad(P,k){arch(P,.36*k,1)},no:'腰往後彎，髖前側沒拉到',ok:'骨盆往後捲，背打直，再往前移',src:['美國特種外科醫院','https://www.hss.edu/health-library/move-better/hip-flexor-stretch'],az:1.5,el:.06,w:1.6,h:1.6,y:.7},
 birddog:{key:.25,env:t=>Math.sin(2*Math.PI*t)**2,bad(P,k,t){roll(P,t<.5?'R':'L',.42*k)},no:'抬腿時，屁股往一邊翻開',ok:'兩邊屁股一樣高，都朝著天花板',src:['ACE',ACE+'14/bird-dog/'],az:2.5,el:.22,w:1.7,z:-.1},
 sideplank:{key:.5,env:()=>1,bad(P,k){hips(P,V(0,-.11*k,0))},no:'屁股往下掉，臀側沒撐住',ok:'頭到腳一直線，撐不住就休息',src:['NASM',NASM+'side-plank'],az:0,el:.1,w:2.1},
 thrust:{key:.5,env:t=>sm(.15,.45,t)*(1-sm(.58,.88,t)),bad(P,k){lumbar(P,.75*k)},no:'頂到最高時，腰往後折',ok:'身體和地面平行就停，用臀頂，不用腰',src:['Contreras 2011','https://www.lookgreatnaked.com/articles/barbell_hip_thrust.pdf'],az:1.5,el:.42,w:1.5,h:1.1,y:.55},
 rdl:{key:.5,env:t=>sm(.12,.44,t)*(1-sm(.56,.85,t)),bad(P,k){hips(P,V(0,-.13*k,.07*k))},no:'膝蓋彎太多，變成深蹲',ok:'膝蓋微彎，屁股往後推',src:['ACE','https://www.acefitness.org/continuing-education/certified/may-2025/8865/the-ace-do-it-better-series-the-romanian-deadlift/'],az:1.5,el:.06,w:1.5,h:1.95,y:.7},
 hipabd:{key:.5,env:up,bad(P,k){rock(P,-.4*k)},no:'身體跟著往前晃，借力推開',ok:'背貼著椅墊，只有膝蓋往外推',src:['PureGym','https://www.puregym.com/exercises/legs/inner-outer-thigh/seated-hip-abduction/'],az:.7,el:.12,w:1.4,h:1.5,y:.7},
 lunge:{key:.25,env:t=>Math.sin(2*Math.PI*t)**2,bad(P,k,t){knees(P,.4*k,t<.5?'L':'R')},no:'蹲下去時，前腳膝蓋往內夾',ok:'膝蓋、小腿、腳踝對齊',src:['Cleveland Clinic','https://health.clevelandclinic.org/lunges-muscles-worked'],az:.2,el:.06,w:1.5,h:1.95},
 bridge:{key:.5,env:t=>sm(.1,.45,t)*(1-sm(.6,.9,t)),bad(P,k){hips(P,V(0,-.14*k,0))},no:'屁股抬不夠高，臀沒用到力',ok:'抬到肩、髖、膝成一直線',src:['NASM',NASM+'floor-bridge'],az:1.45,el:.1,w:1.75,z:-.62},
 squat:{key:.29,lo:.29,env:t=>sm(.04,.26,t),bad(P,k){knees(P,.4*k)},no:'膝蓋往內夾',ok:'膝蓋對準腳尖，蹲淺一點就站起來',src:['Stronger by Science','https://www.strongerbyscience.com/how-to-squat/'],az:.3,el:.06,w:1.4,h:1.95}}},
// ==================== 膝蓋：會痠，蹲淺一點，多練臀和髖外側；股四頭肌還是要練
{name:'膝蓋',days:'fxKneeDays',dot:['shankL',.072,.47,.05],ring:id=>(/splitsquat|tree|calfwall|hamstring|quadstand/.test(id)?'L':'LR').split('').map(s=>['shank'+s,s==='L'?.072:-.072,.475,.03]),any:1,rad:.11,cam:[.62,-.42,1.2,.6],
 set:(home,sore)=>[['鬆開',['calfwall','hamstring','quadstand']],['練穩',['tree','sideplank']],['練強',home?sore?['bridge']:['splitsquat','bridge']:sore?['press','hipabd']:['bsquat','splitsquat','hipabd']]],
 num:id=>({calfwall:str('拉長小腿'),hamstring:str('拉長腿後'),quadstand:str('拉長腿前'),press:'放到一半'})[id]||(/sideplank|hipabd/.test(id)?pct(id,'gm','臀側'):id==='bridge'?pct(id,'gx','臀'):pct(id,'vl','腿前')),
 foot:(home,sore)=>sore?'更痛就停，去看醫生。':home?'後腳放在不會滑的椅子上。':'練強每週至少 2 天。',
 askT:'膝蓋痠的同時，有這些嗎？',
 ask:[[['腿又腫又痛，還會喘或胸口痛','er'],['很痛，或完全不能踩','now'],['很腫，或形狀變了','now'],['發燒，膝蓋又紅又熱','now'],['單邊小腿或大腿抽痛、腫起來','now']],
  [['膝蓋卡住，彎不了或伸不直','now'],['走路時突然軟腳','now'],['喀一聲，而且會痛','now'],['痛了幾週沒好','doc']]],
 er:'馬上打 119，別自己開車。',
 nhs:'英國 NHS '+[['symptoms/knee-pain/','膝蓋痛'],['conditions/deep-vein-thrombosis-dvt/','腿部血栓']].map(x=>A(hs(x[0]),x[1])).join('、'),
 why:`<p>數字是肌肉出力佔全力多少，不是膝蓋受的壓力。「腿前」是大腿前側的股外側肌，「臀側」是臀中肌，「臀」是臀大肌。</p><p>每週至少練強 2 天，徒手也算：${NHS2}。</p><p>膝蓋前側痛的人，髖和膝一起練，減痛比只練膝多：${A('https://pubmed.ncbi.nlm.nih.gov/29475098/','14 個試驗、673 人')}。力氣沒有明顯變大，所以不能說是練強才不痛。</p><p>膝退化性關節炎的人運動後，疼痛平均少 12 分（滿分 100）：${A('https://pubmed.ncbi.nlm.nih.gov/26405113/','44 個試驗')}。</p><p>會痠時放淺一點是我們排的，參考${A('https://www.orthoinfo.org/en/recovery/knee-conditioning-program/','美國骨科醫學會的膝蓋課表')}：半蹲只往下約 25 公分。</p>`,
 M:{
 calfwall:{key:.5,env:t=>sm(.1,.35,t)*(1-sm(.7,.92,t)),dim:.8,bad(P,k){heel(P,'L',.5*k)},no:'後腳跟離地，小腿沒拉到',ok:'後腳跟踩住地，膝蓋伸直',src:['英國皇家骨科醫院','https://roh.nhs.uk/services-information/foot-and-ankle/calf-stretching'],az:1.25,el:.06,w:1.6,h:1.95},
 hamstring:{key:.5,env:t=>sm(.1,.35,t)*(1-sm(.7,.92,t)),dim:.8,bad(P,k){flex(P,'L',.95*k)},no:'膝蓋彎掉，大腿後側沒拉到',ok:'抬起的腿伸直，手拉大腿，不拉膝蓋',src:['NHS',hs('live-well/exercise/how-to-stretch-after-exercising/')],az:1.5,el:.08,w:2.1,h:1.2,z:-.42},
 quadstand:{key:.5,env:t=>sm(.2,.4,t)*(1-sm(.62,.8,t)),dim:.7,bad(P,k){arch(P,.36*k,1)},no:'腰往後彎，大腿前側沒拉到',ok:'身體站直，腳跟慢慢拉向屁股',src:['美國骨科醫學會','https://www.orthoinfo.org/en/recovery/knee-conditioning-program/'],az:1.45,el:.06,w:1.5,h:1.95},
 tree:{key:.5,env:t=>sm(.16,.34,t)*(1-sm(.66,.84,t)),bad(P,k){lean(P,'L',.13*k,.24*k)},no:'屁股往外頂，骨盆歪一邊',ok:'骨盆擺平，站直的腿踩穩',src:['Yoga Journal','https://www.yogajournal.com/poses/tree-pose-2/'],az:0,el:.05,w:1.3,h:2.05,y:.98},
 sideplank:{key:.5,env:()=>1,bad(P,k){hips(P,V(0,-.11*k,0))},no:'屁股往下掉，髖外側沒撐住',ok:'頭到腳一直線，撐不住就休息',src:['NASM',NASM+'side-plank'],az:0,el:.1,w:2.1},
 bsquat:{key:.5,env:low,bad(P,k){knees(P,.35*k)},no:'蹲下去時，膝蓋往內夾',ok:'膝蓋對準腳尖的方向',src:['Stronger by Science','https://www.strongerbyscience.com/how-to-squat/'],az:.2,el:.08,w:1.4,h:1.95},
 splitsquat:{key:.5,env:low,bad(P,k){knees(P,.34*k,'L')},no:'前腳的膝蓋往內夾',ok:'膝蓋對準腳尖，直直往下',src:['NASM',NASM+'bulgarian-split-squat'],az:.2,el:.08,w:1.4,h:1.95,y:.72},
 press:{key:.27,lo:.27,env:t=>sm(.04,.24,t),bad(P,k){knees(P,.5*k)},no:'膝蓋往內夾',ok:'膝蓋對準腳尖，放到一半就推回去',src:NSCA,az:2.75,el:.55,w:1.85,z:-.2},
 hipabd:{key:.5,env:up,bad(P,k){rock(P,-.4*k)},no:'身體跟著往前晃，借力推開',ok:'背貼著椅墊，只有膝蓋往外推',src:['PureGym','https://www.puregym.com/exercises/legs/inner-outer-thigh/seated-hip-abduction/'],az:.7,el:.12,w:1.4,h:1.5,y:.7},
 bridge:{key:.5,env:t=>sm(.1,.45,t)*(1-sm(.6,.9,t)),bad(P,k){hips(P,V(0,-.14*k,0))},no:'屁股抬不夠高，臀沒用到力',ok:'抬到肩、髖、膝成一直線',src:['NASM',NASM+'floor-bridge'],az:1.45,el:.1,w:1.75,z:-.62}}}];
