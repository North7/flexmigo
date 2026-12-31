import sys;sys.argv=['x','none']
src=open('mov2.py').read().split("if __name__")[0];exec(src)
import contextlib,io
def dev(b):return np.degrees(Ro.from_matrix(b.f['radL'][0].T@b.f['handL'][0]).as_rotvec()).round(),np.degrees(Ro.from_matrix(b.f['humL'][0].T@b.f['ulnaL'][0]).as_rotvec()).round()
def run(setup,pole):
    with contextlib.redirect_stdout(io.StringIO()):p=fit(setup,[0],pole)
    b,bar,Rh=setup(0);r,er=grip(b,'L',bar,Rh,pole(0),*p);return dev(b),round(er*1e3,1),p.round(2)
# squat, standing trunk
def sq(hx,tilt,yw):
    def st(i):
        b=Body();lean=rad(12);b.trunk(np.array([0,.88,0]),lean,lean,0);T,C=b.f['thorax'];return b,C+T@(RACK-c0['thorax'])+T@np.array([hx,0,0]),T@rx(rad(tilt))@rz(np.pi+rad(yw))
    return st
which=sys.argv
for hx in(.36,.44,.52):
    for px in(.3,.9):
        for tl in(-6,-25):print('squat',hx,px,tl,*run(sq(hx,tl,0),lambda i:rx(rad(12))@np.array([px,-1.,-.45])))
def cu(h,rh,pl):
    def st(i):b=Body();b.trunk(LIE,rad(86),rad(97),rad(84));return b,np.array(h),rh
    return run(st,lambda i:np.array(pl))
for h in([.29,.36,.60],[.27,.30,.52],[.25,.28,.62]):
    for t in(10,-15,-40):
        for pl in([.9,-.1,-.5],[.3,-.1,-1.]):print('curl',h,t,pl,*cu(h,rx(rad(t))@ry(-rad(92)),pl))
