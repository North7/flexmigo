// 什麼時候吸氣、吐氣（B10）。每個字母對一段 SAY：i 吸、o 吐、h 自然呼吸、- 不標（出處沒講就不標）
// 出處：T＝和一句提示同一頁；G＝用力吐、放回吸的通則；S＝伸展通則；其他寫在 REF
const REF={
G:['Healthline：放下前吸、用力時吐','https://www.healthline.com/health/fitness-exercise/when-to-inhale-and-exhale-during-exercise'],
S:['Harvard Health：伸展時自然呼吸，不要憋氣','https://health.harvard.edu/healthy-aging-and-longevity/six-tips-for-safe-stretches'],
K:['StrongFirst：甩出去時吐、往後擺時吸','https://www.strongfirst.com/how-to-sync-your-breathing-for-more-kettlebell-power/'],
D:['Nike：伸出去時吸、收回來時吐','https://www.nike.com/a/perfect-deadbug-form'],
R:['Peloton：轉的時候保持穩定呼吸','https://www.onepeloton.com/blog/russian-twist'],
B:['Peloton：坐高時吸、膝蓋放下時吐','https://www.onepeloton.com/blog/butterfly-stretch'],
C:['Yoga Journal：拱背時吐、塌背時吸','https://www.yogajournal.com/poses/cat-pose/'],
V:['Yoga Journal：胸口抬起時吸','https://www.yogajournal.com/practice/beginners/how-to/cobra-stretch'],
L:['Yoga Journal：上身起來時吸、放下時吐','https://www.yogajournal.com/poses/low-lunge/']};
const HEAVY='重量很重時，有經驗的人會先吸一口氣憋住，站起來才吐。';
const BR={
// 先放下、再用力
squat:'iiiooi T',bsquat:'iiiooi G*',frontsquat:'iiiooi G',goblet:'iiiooi G',splitsquat:'iiioi G',lunge:'iiiiooiiiiooi G',press:'iiioi G',
rdl:'iiiooi G',deadlift:'iiiiooi G*',sumo:'iiiiooi G*',goodmorning:'iiiioi G',backext:'iiioi G',
bench:'iiioi G',incline:'iiioi G',dbbench:'iiioi G',incdb:'iiioi G',cgbench:'iiioi G',pushup:'iiioi G',fly:'iiioi G',dip:'iiioi G',skull:'iiioi G',abwheel:'iiioi G',
// 先用力、再放回
thrust:'iooii G',bridge:'iooii G',calf:'iooii G',seatcalf:'iooii G',legext:'iooii G',legcurl:'iooii T',hipabd:'iooii G',hipadd:'iooii G',
pullup:'iooii T',chinup:'iooii T',pulldown:'iooii G',row:'iooii G',bentrow:'iooii G',dbrow:'iooii G',invrow:'iooii G',sapulldown:'iooii G',facepull:'iooii G',revfly:'iooii T',shrug:'iooii T',uprow:'iooii G',
ohp:'iooii G',dbpress:'iooii T',latraise:'iooii T',frontraise:'iooii T',siderot:'iooii G',cablefly:'iooii G',
curl:'iooii G',bbcurl:'iooii G',hammer:'iooii T',pushdown:'iooii G',ohext:'iooii T',wristcurl:'iooii G',revwrist:'iooii G',forearmrot:'oooiiio T',
crunch:'iooii T',situp:'ioooii G',legraise:'ioooii T',pallof:'iooii G',kbswing:'ioooii K',
// 左右輪流、撐住
birddog:'iooiiooi G',deadbug:'iiioiiio D',climber:'hhhhhh G',twist:'hhhhh R',plank:'--h-- T',sideplank:'--h-- G',
// 瑜伽
chair:'iohi- T',tree:'--h-- T',warrior1:'-ih-- T',warrior2:'--hi- T',downdog:'-oho- T',cobra:'-ih-- V',lowlunge:'-iho- L',highlunge:'--h-- T',triangle:'-ohi- T',sideangle:'--hi- T',
chaturanga:'-oh-- T',boat:'-oh-- T',pigeon:'----h-- T',seatedfold:'iohi- T',camel:'-ih-- T',mountain:'--h-- T',forwardfold:'-oiohi- T',butterfly:'ioh-- B',seatedtwist:'ioho- T',savasana:'--h-- T',
// 拉伸
catcow:'-ooii- C',child:'-oh-- T',hipflexor:'---h-- S',hamstring:'---h-- S',figure4:'--h-- S',plantar:'--h-- S',wristflex:'----h-- S',crossarm:'----h-- S',triover:'-----h-- S',sidebend:'---h-- S',
shinstand:'---h-- S',quadstand:'----h-- S',calfwall:'--h-- S',doorway:'--h-- S',neckside:'--h--- S'};
const memo={};
// 這一刻該怎麼呼吸：k 是哪一種，f 是這口氣走到哪（0→1），前後同一種的段落算同一口氣，頭尾也接起來
export function breath(id,say,p){
  const e=BR[id];if(!e)return null;
  let S=memo[id];if(!S){const c=e.split(' ')[0];S=memo[id]=say.map((z,i)=>{const n=say.length,len=j=>Math.min(1,say[j][0])-(j?say[j-1][0]:0);let a=i,b=i,w=len(i),t=0;
    while(t<n&&c[(a+n-1)%n]===c[i]){a=(a+n-1)%n;if(a===i)break;w+=len(a);t++}
    while(t<n-1&&c[(b+1)%n]===c[i]&&(b+1)%n!==a){b=(b+1)%n;w+=len(b);t++}
    return{k:c[i],s:a?say[a-1][0]:0,w}})}
  const z=S[say.findIndex(q=>p<q[0])];return z&&z.k!=='-'?{k:z.k,f:Math.min(1,((p-z.s+1)%1)/z.w)}:null}
// 前面已經寫了吸氣、吐氣，句子裡就不再重複
export const trim=(t,k)=>k?t.replace(/^[吸吐]氣[：，]/,'').replace(/，(正常|自然|慢慢)呼吸$/,''):t;
export const WORD={i:'吸氣',o:'吐氣',h:'自然呼吸'};
export function breathSrc(id,tip){const e=BR[id];if(!e)return'';const s=e.split(' ')[1],r=s[0]==='T'?[tip[1],tip[2]]:REF[s[0]];
  return `<br><b>呼吸</b>依據 <a href="${r[1]}" target="_blank" rel="noopener">${r[0]}</a>。${s[1]?HEAVY+`（<a href="https://www.strongerbyscience.com/how-to-${id==='bsquat'?'squat':'deadlift'}/" target="_blank" rel="noopener">Stronger by Science</a>）`:''}`}
