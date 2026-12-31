# merge packed cloth into the page copy. python v19/put.py <walker> <move>...
import sys,json,re,os
W=sys.argv[1];P='v19/page/'
if sys.argv[2:]==['base']:
    s=open(W+'/app.js').read();m=open('v19/cloth.meta').read();s,n=re.subn(r'const CLO=\{.*?\};\n',lambda _:'const CLO='+m+';\n',s,count=1,flags=re.S);assert n==1;i=s.index('把一件棉質上衣和短褲穿在這個人體上');j=s.index('皮膚模式只看動作，不顯示用力')
    s=s[:i]+"上衣和短褲的版型用 ${L_('https://github.com/maria-korosteleva/GarmentCode','GarmentCode')}（© 2024 Maria Korosteleva，MIT）照這個人體的尺寸打版，縫起來穿上，再照每個動作一格一格算重力、拉扯和摩擦。布料軟硬是我們設定的，不是量某一件真的衣服。髖部彎得很深的動作，短褲是跟著身體走，再另外修整過，不是純模擬。"+s[j:];open(P+'app.js','w').write(s);open(P+'cloth.bin','wb').write(open('v19/cloth.bin','rb').read());sys.exit()
for m in sys.argv[2:]:
    d=json.load(open(W+'/%s.json'%m));a='v19/arm/%s.json'%m;d.update(frames=json.load(open(a))['frames']) if os.path.exists(a) else None;d['cloth']=json.load(open('v19/mov/%s.cloth.json'%m));json.dump(d,open(P+m+'.json','w'),ensure_ascii=False,separators=(',',':'));open(P+m+'.bin','wb').write(open('v19/mov/%s.bin'%m,'rb').read())
