# name and logo into the page. python v19/brand.py <index.html> <app.js> <A|B|C>
import sys,re
sys.path.insert(0,sys.argv[4]);from make import M,W;from dots import dots
H,J,k=sys.argv[1:4];h=open(H).read();dot=k=='DOTS';M['DOTS']=dots(4)
svg=lambda c,x='':'<svg class="%s" viewBox="0 0 64 64" aria-hidden="true">%s</svg>'%(c,x or M[k])
name=W.replace('<svg ','<svg role="img" ')
h=re.sub(r'<title>.*?</title>','<title>Flexmigo</title>',h,1)
h=re.sub(r'<link rel="icon"[^>]*>\n','',h);h=re.sub(r'/\*brand\*/.*?/\*end\*/\n','',h,flags=re.S);h=re.sub(r'<p class="brand">.*?</p>','',h,flags=re.S)
ic=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 88 88" color="#ede9e2"><rect x="-12" y="-12" width="88" height="88" rx="21" fill="#131312"/>'+M[k].replace('var(--hot)','#ff8a3d').replace('var(--cut)','#131312')+'</svg>').replace('"',"'").replace('#','%23').replace('<','%3C').replace('>','%3E')
h=h.replace('<style>','<link rel="icon" href="data:image/svg+xml,%s">\n<style>'%ic,1)
css='''/*brand*/.brand{--cut:var(--bg);display:flex;align-items:center;gap:7px;margin:0 0 10px;font-size:15px;line-height:1;font-weight:700;letter-spacing:-.01em;color:var(--ink)}.brand .lg{width:26px;height:26px;flex:none}
#load .brand{flex-direction:column;gap:16px;font-size:22px;margin:0 0 6px}#load .brand .lg{width:92px;height:92px;overflow:visible}#load .lg circle{transform-box:fill-box;transform-origin:center;animation:swell 1.5s cubic-bezier(.45,0,.3,1) infinite;animation-delay:calc(var(--i)*.09s - 1.5s)}@keyframes swell{0%,60%,100%{transform:none}30%{transform:scale(.45)}}#load.off circle{animation:none}#load .brand span{display:flex;align-items:center;gap:10px}.brand .wm{height:20px;margin-top:2px}#load .brand .wm{height:31px}
@media(max-width:760px){header .brand{margin:0 0 7px;font-size:14px}header .brand .lg{width:23px;height:23px}header{top:calc(12px + env(safe-area-inset-top))}#look{top:calc(96px + env(safe-area-inset-top))}#leg{top:calc(144px + env(safe-area-inset-top))}}/*end*/
'''
h=h.replace('</style></head>',css+'</style></head>',1)
h=h.replace('#load svg{','#load>svg{').replace('#load path{','#load #lp{')   # these were meant for the progress line only
h=h.replace('<header>','<header><p class="brand">%s%s</p>'%(svg('lg'),name),1)
h=h.replace('<div id="load">','<div id="load"><p class="brand">%s<span>%s</span></p>'%(svg('lg',dots(7,True) if dot else ''),name),1)
assert h.count('class="brand"')==2;open(H,'w').write(h)
