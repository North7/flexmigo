import sys,subprocess
# join pngs side by side as jpg with ../emg/px venv pillow
from PIL import Image
im=[Image.open(p).convert('RGB') for p in sys.argv[2:]];w=sum(i.width for i in im);h=max(i.height for i in im);o=Image.new('RGB',(w,h),'white');x=0
for i in im:o.paste(i,(x,0));x+=i.width
o.thumbnail((2000,1400));o.save(sys.argv[1])
