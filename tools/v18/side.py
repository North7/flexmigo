from PIL import Image,ImageDraw,ImageFont
import sys
S='$WORK/shots/';F=lambda s:ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',s)
def go(o,n,out,lab):
    a,b=Image.open(S+o),Image.open(S+n);w,h=a.size;top=64;I=Image.new('RGB',(w,2*(h+top)),(19,19,17));d=ImageDraw.Draw(I)
    for k,(im,t) in enumerate(((a,'現在線上的衣服'),(b,'新的：GarmentCode 真版型'))):
        y=k*(h+top);I.paste(im,(0,y+top));d.rectangle((0,y+top,w,y+top+26),fill=(19,19,17));d.text((20,y+14),t,font=F(34),fill=(237,237,232))
        for i,l in enumerate(lab):d.text((i*w//4+w//4-20,y+26),l,font=F(22),fill=(160,160,152),anchor='ra')
    I.save(out,quality=92);print(I.size)
R=sys.argv[1]
go('olda.jpg','newd.jpg',R+'/衣服比較-深蹲.jpg',['','蹲到底，前','蹲到底，側','蹲到底，後']);go('oldw.jpg','neww.jpg',R+'/衣服比較-走路.jpg',['','斜前方','側面','背面'])
