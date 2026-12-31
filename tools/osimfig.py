import json,sys
from PIL import Image,ImageDraw,ImageFont
d=json.load(open('fig.json'));K=2;f='/System/Library/Fonts/STHeiti Medium.ttc';F=lambda s:ImageFont.truetype(f,s*K)
BG,INK,MUT,GR=(244,241,234),(33,31,28),(110,105,97),(217,212,201);M,A,B=(184,79,34),(37,99,190),(31,154,138)
W,H=1600,1080;im=Image.new('RGB',(W*K,H*K),BG);q=ImageDraw.Draw(im);T=lambda x,y,s,z,c=INK,a='la':q.text((x*K,y*K),s,font=F(z),fill=c,anchor=a)
T(60,48,'OpenSim 推不準深蹲，兩個模型都合格的只有股內側肌',42)
T(60,112,'每塊肌肉一次深蹲裡的用力起伏，各自以最高點為滿格。左邊站直，中間蹲到最低，右邊站回來。',25,MUT)
x=60
for c,l,w in((M,'實測肌電',6),(A,'推算：模型一（授權不明）',4),(B,'推算：模型二（可商用）',4)):
    q.line([(x*K,184*K),((x+44)*K,184*K)],fill=c,width=w*K);T(x+56,184,l,25,INK,'lm');x+=90+25*len(l)+10
N=[('vm','股內側肌'),('vl','股外側肌'),('rf','股直肌'),('ta','脛前肌'),('bf','股二頭肌'),('st','半腱肌'),('gx','臀大肌'),('gm','臀中肌'),('gas','腓腸肌'),('sol','比目魚肌')]
pw,ph=272,190;gx=30
for i,(g,n) in enumerate(N):
    x0=60+(i%5)*(pw+gx);y0=300+(i//5)*390;e=d[g];T(x0,y0-52,n,28)
    if g in('vm','ta'):T(x0+pw,y0-50,{'vm':'都合格','ta':'模型一合格'}[g],23,INK,'ra')
    for v in(0,.5,1):q.line([(x0*K,(y0+ph*(1-v))*K),((x0+pw)*K,(y0+ph*(1-v))*K)],fill=GR,width=K)
    for k,c,w in(('b',B,3),('a',A,3),('m',M,5)):q.line([((x0+pw*j/59)*K,(y0+ph*(1-v))*K) for j,v in enumerate(e[k])],fill=c,width=w*K,joint='curve')
    m='無資料' if e['p'] is None else '%.0f%%'%e['p'];T(x0,y0+ph+14,'最高：實測 '+m,23,MUT);T(x0,y0+ph+46,'推算 %.0f%%、%.0f%%'%(e['pa'],e['pb']),23,MUT)
T(60,1026,'實測：GaitAtlas 彙整的公開資料（CC BY 4.0），9–47 人。推算用我們自己的深蹲動作，腳底受力是估的。',22,MUT)
im.resize((W,H),Image.LANCZOS).save(sys.argv[1])
