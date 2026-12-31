# index.html for the new shell: the template plus the brand marks and the old controls (kept hidden as the engine's sockets) taken from walker/index.html. python3 build.py
import re,subprocess,sys
subprocess.run([sys.executable,'mkengine.py'],check=True)
w=open('../walker/index.html').read();t=open('index.tpl.html').read()
icon=re.search(r'<link rel="icon"[^>]*>',w)[0];hb=re.search(r'<header><p class="brand">(.*?)</p>',w,re.S)[1];lb=re.search(r'<div id="load">(<p class="brand">.*?</p>)',w,re.S)[1]
leg=re.search(r'<header>.*?(?=<div id="load">)',w,re.S)[0];leg=re.sub(r'<p class="brand">.*?</p>','',leg,flags=re.S)
t=t.replace('{{ICON}}',icon).replace('{{BRAND}}','<p class="brand">'+hb+'</p>').replace('{{LOADBRAND}}',lb).replace('{{LEGACY}}',leg);assert '{{' not in t
open('index.html','w').write(t);print('index',len(t))
