# label.py <in.png> <out.png> <title> <row names,> : left half online, right half the solver
import sys;from PIL import Image,ImageDraw,ImageFont
i,o,t,r=sys.argv[1:5];im=Image.open(i).convert('RGB');w,h=im.size;r=r.split(',');H=96;c=Image.new('RGB',(w,h+H),(19,19,18));c.paste(im,(0,H));d=ImageDraw.Draw(c);f=lambda s:ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',s)
d.text((28,24),t+'｜線上版（參照）',font=f(40),fill=(237,237,232));d.text((w//2+28,24),'物理計算試作',font=f(40),fill=(237,237,232));d.line((w//2,0,w//2,h+H),fill=(90,90,86),width=3)
for k,n in enumerate(r):d.text((28,H+(k+1)*h//len(r)-50),n,font=f(28),fill=(170,170,164))
c.save(o)
