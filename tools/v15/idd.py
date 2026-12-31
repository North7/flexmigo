import pickle,sys
from PIL import Image,ImageDraw
S=[]
for sh,I,L in pickle.load(open(sys.argv[1]+'.pkl','rb')):
    im=Image.frombytes("RGB",(sh[1],sh[0]),I).resize((sh[1]*2,sh[0]*2),0);d=ImageDraw.Draw(im)
    for x,y,t in L:d.text((x*2-6,y*2-5),t,fill='white',stroke_width=2,stroke_fill='black')
    S.append(im)
o=Image.new('RGB',(sum(i.width+8 for i in S),max(i.height for i in S)));x=0
for i in S:o.paste(i,(x,0));x+=i.width+8
o.save(sys.argv[1]);print(o.size)
