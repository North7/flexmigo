import glob,sys
from PIL import Image,ImageDraw,ImageFont
T=glob.glob('$TMP/')[0];g=lambda k:Image.open(glob.glob(T+f'*{k}.*')[0]).convert('RGB')
A,B=g('dsd2ht'),g('j38qhp');F=lambda s:ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',s);s=A.width/1259;w,h=314.75*s,282*s
C=[(0,0,'膝蓋伸直'),(1,0,'膝蓋彎曲'),(2,0,'手肘'),(3,0,'手背'),(1,1,'腳踝')];Z=300;Hh=round(Z*h/w);W=44*2+150+len(C)*Z+(len(C)-1)*14;im=Image.new('RGB',(W,120+Hh*2+14+40),(244,241,234));d=ImageDraw.Draw(im)
for i,(c,r,t) in enumerate(C):
    x=44+150+i*(Z+14);d.text((x,66),t,font=F(28),fill=(33,31,28))
    for k,q in enumerate((A,B)):im.paste(q.crop((round(c*w)+2,round(r*h)+2,round((c+1)*w)-2,round((r+1)*h)-2)).resize((Z,Hh),Image.LANCZOS),(x,112+k*(Hh+14)))
for k,t in enumerate(('之前','現在')):d.text((44,112+k*(Hh+14)+Hh//2-18),t,font=F(34),fill=(184,79,34) if k else (110,105,97))
im.save(sys.argv[1]);print(im.size)
