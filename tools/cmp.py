import sys,glob
from PIL import Image,ImageDraw,ImageFont
T=glob.glob('$TMP/')[0]
g=lambda k:Image.open(glob.glob(T+f'*{k}.*')[0]).convert('RGB')
f=next(p for p in('/System/Library/Fonts/PingFang.ttc','/System/Library/Fonts/STHeiti Medium.ttc','/System/Library/Fonts/Hiragino Sans GB.ttc') if glob.glob(p));print(f)
F=lambda s:ImageFont.truetype(f,s)
rows=[('走路','1epz2v','y35vdj',(440,62,860,792)),('深蹲','1l76nz','8qd7wm',(350,90,830,792)),('深蹲時的肌肉','oe6iuh','8fnlf0',(180,150,720,790))]
H=620;gap=16;pad=44;cols=[]
ims=[[g(k).crop(b).resize((round((b[2]-b[0])*H/(b[3]-b[1])),H),Image.LANCZOS) for k in(a,c)] for _,a,c,b in rows]
W=pad*2+sum(p[0].width*2+gap for p in ims)+56*2;im=Image.new('RGB',(W,H+pad+118),(236,233,225));d=ImageDraw.Draw(im);x=pad
for (t,*_),p in zip(rows,ims):
    d.text((x,pad-12),t,font=F(30),fill=(33,31,28))
    for i,(q,l) in enumerate(zip(p,('之前','現在'))):
        im.paste(q,(x,pad+68));d.text((x+4,pad+34),l,font=F(22),fill=(184,79,34) if i else (120,115,106));x+=q.width+gap
    x+=56-gap
im.save(sys.argv[1]);print(im.size)
