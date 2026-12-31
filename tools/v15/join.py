import sys
from PIL import Image
S=[Image.open(f) for f in sys.argv[2:]];S=[i.resize((i.width*2//3,i.height*2//3)) for i in S];o=Image.new('RGB',(max(i.width for i in S),sum(i.height for i in S)));y=0
for i in S:o.paste(i,(0,y));y+=i.height
o.save(sys.argv[1])
