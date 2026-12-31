# the dot mark. n=7 is the original drawing; fewer, larger dots sample the same swelling for small sizes
import math,sys
from make import R,W
def dots(n=7,anim=False):
    o='';c=math.cos(math.radians(38));s=math.sin(math.radians(38));f_=6/(n-1);p=8.7*f_*{7:1,5:.985,4:.96,3:.93}[n];big=4.15*f_*{7:1,5:.97,4:.95,3:.92}[n]
    for i in range(n):
        for j in range(n):
            x,y=(i-(n-1)/2),(j-(n-1)/2);X,Y=x*f_,y*f_;u,v=X*c+Y*s,-X*s+Y*c;f=1-(u/4.3)**2;w=2.55*max(f,0)**.8+.15;h=max(0,1-(abs(v)/(w+.9))**2);r=big*h**.55
            if r<1.1*f_:continue
            hot=v>.35 and abs(u)<2.6
            o+='<circle%s cx="%s" cy="%s" r="%s" fill="%s"/>'%(' style="--i:%s"'%R(u+4.3) if anim else '',R(32+x*p),R(32+y*p),R(r),'var(--hot)' if hot else 'currentColor')
    return o
if __name__=='__main__':
    H='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" color="#ede9e2">%s</svg>';fx=lambda v:v.replace('var(--hot)','#ff8a3d')
    open('logo.svg','w').write(H%fx(dots(7)));open('logo-small.svg','w').write(H%fx(dots(5)));open('logo-tiny.svg','w').write(H%fx(dots(4)))
    g=lambda n,px:'<svg style="width:%dpx;height:%dpx" viewBox="0 0 64 64">%s</svg>'%(px,px,dots(n))
    s='''<!doctype html><meta charset=utf-8><style>body{margin:0;width:1200px;font:700 26px "Inter Tight","PingFang TC",sans-serif;display:grid;grid-template-columns:600px 600px}.a{height:660px;display:grid;place-content:center;justify-items:center;gap:44px;background:#131312;color:#ede9e2;--hot:#ff8a3d}.b{background:#ece8df;color:#24211d;--hot:#c8480c}.w{display:flex;align-items:center;gap:14px}.w .wm{height:44px;margin-top:4px}.k{display:flex;align-items:center;gap:34px}.ic{width:96px;height:96px;border-radius:23px;background:#131312;color:#ede9e2;--hot:#ff8a3d;display:grid;place-items:center}.a:not(.b) .ic{background:#24231f}.h{display:flex;align-items:center;gap:8px;font-size:16px}.h .wm{height:21px;margin-top:2px}</style>'''
    p=g(7,260)+'<div class=w>練伴'+W+'</div><div class=k><div class=ic>'+g(5,62)+'</div><div class=h>'+g(4,26)+'練伴'+W+'</div>'+g(4,18)+'</div>'
    open('compare.html','w').write(s+'<div class=a>'+p+'</div><div class="a b">'+p+'</div>')
