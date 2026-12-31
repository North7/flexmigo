# the hand as numbers, the bend the page's shader does, and a solver that closes the fingers on a thing.
# The way of closing (each bone as near as it can, none deeper than the flesh gives, joint by joint with smaller steps) follows Karada Pose's model/grip.js (CC0), written again here for our bend.
import sys,json,pickle,numpy as np
J=pickle.load(open('v23/joints.pkl','rb'));z=np.load('v23/handw.npz');V,idx,A=z['V'],z['idx'],z['A']
D=np.pi/180;GIVE=.0015
def unit(a):return a/np.linalg.norm(a)
def rodr(p,c,ax,ang):
    # turn points p about the axis ax through c by ang (one angle per point)
    v=p-c;k=np.cos(ang)[:,None];s=np.sin(ang)[:,None];return c+v*k+np.cross(ax,v)*s+ax*(v@ax)[:,None]*(1-k)
LIM={0:([-25,-20,-10,-15],[45,45,55,80])}
def build(side):
    S='lr'[side];hand=[]
    for d,j in enumerate(J[S]):
        p=[np.array(x) for x in j['p']];loc=j['loc'];palm=unit(j['palm']);f=j['f']
        if f==1:
            # thumb: the rig's x is the flexing axis, its z the axis that lifts the thumb off the palm
            a=unit(loc[0][2]);b=unit(loc[0][0]);c=unit(loc[1][0])
            tip=p[3];mid=np.array(J[S][4]['p'][0])     # towards the little finger's knuckle = flexing
            for ax_,k in((b,0),(c,1)):
                t=rodr(tip[None],p[k],ax_,np.array([.2]))[0]
                if np.linalg.norm(t-mid)>np.linalg.norm(tip-mid):ax_*=-1
            t=rodr(tip[None],p[0],a,np.array([.2]))[0]
            if (t-tip)@palm<0:a*=-1
            low,high=LIM[0]
        else:
            b=unit(loc[0][0]);c=unit(loc[1][0]);a=unit(loc[0][2]);ax=unit(j['ax'])
            if b@ax<0:b*=-1
            if c@ax<0:c*=-1
            idxk=np.array(J[S][1]['p'][0])-np.array(J[S][4]['p'][0]);t=rodr(p[3][None],p[0],a,np.array([.2]))[0]
            if (t-p[3])@idxk<0:a*=-1
            b1,b2,b3=j['base'];low=[-20,-b1-25,-b2-3,-b3-12];high=[20,92-b1,108-b2,80-b3]
        m=A[:,3]==side*5+d+1;vi=idx[m];w=A[m,:3]/255.
        part=w.argmax(1);t=np.zeros(len(vi))
        for k in range(3):
            e=p[k+1]-p[k];tk=(V[vi]-p[k])@e/(e@e);t=np.where(part==k,tk,t)
        pad=(t>(.35,.30,.30)[0])&(t<.92);pad=np.where(part==2,(t>.40)&(t<.80),np.where(part==1,(t>.35)&(t<.70),(t>.45)&(t<.80)))
        hand.append(dict(p=p,a=a,b=b,c=c,low=np.array(low,float),high=np.array(high,float),vi=vi,S=V[vi],w=w,part=part,pad=pad,f=f,palm=palm))
    return hand
def bend(d,x,P=None,w=None):
    P=d['S'] if P is None else P;w=d['w'] if w is None else w;x=np.asarray(x)*D
    s3=w[:,2];s2=s3+w[:,1];s1=s2+w[:,0];p=d['p']
    q=rodr(P,p[2],d['c'],x[3]*s3);q=rodr(q,p[1],d['c'],x[2]*s2);q=rodr(q,p[0],d['b'],x[1]*s1);return rodr(q,p[0],d['a'],x[0]*s1)
def joints(d,x):
    P=np.array(d['p']);w=np.array([[1,0,0],[1,1,0],[1,1,1],[1,1,1]],float);w=np.c_[w[:,0]-w[:,1],w[:,1]-w[:,2],w[:,2]];return bend(d,x,P,w)
def rod(c,a,r):
    c=np.array(c,float);a=unit(np.array(a,float))
    def depth(P):v=P-c;u=v@a;return np.sqrt(np.maximum((v*v).sum(1)-u*u,0))-r
    return depth
def plane(n,o):
    n=unit(np.array(n,float));o=np.array(o,float);return lambda P:(P-o)@n
def both(*t):return lambda P:np.min([f(P) for f in t],0)
def caps(d,x,r=(.0085,.0075,.0068)):
    q=joints(d,x)
    def depth(P):
        m=np.full(len(P),1.)
        for i in range(3):
            a,b=q[i],q[i+1];u=b-a;t=np.clip((P-a)@u/(u@u),0,1);m=np.minimum(m,np.linalg.norm(P-a-t[:,None]*u,axis=1)-r[i])
        return m
    return depth
def gaps(d,x,thing,pads=False):
    h=thing(bend(d,x));m=d['pad'] if pads else True;return np.array([h[(d['part']==k)&m].min() for k in range(3)])
def search(cost,x,low,high,first=16):
    x=np.clip(np.array(x,float),low,high);best=cost(x);step=first
    while step>.2:
        for n in range(12):
            moved=False
            for i in range(len(x)):
                for s in(step,-step):
                    v=min(high[i],max(low[i],x[i]+s))
                    if v==x[i]:continue
                    y=x.copy();y[i]=v;c=cost(y)
                    if c<best-1e-9:best=c;x=y;moved=True;break
            if not moved:break
        step/=2
    return x,best
def close(d,thing,want=(1,1,1),starts=((0,20,40,25),),ease=None,free=(.02,0,0,0),low=None,high=None,pair=.004):
    low=d['low'] if low is None else np.array(low,float);high=d['high'] if high is None else np.array(high,float);rest=np.zeros(4) if ease is None else np.array(ease,float)
    def cost(x):
        h=thing(bend(d,x))*1000;c=0
        for i in range(3):
            m=d['part']==i;gp=h[m&d['pad']].min();g=h[m].min()
            if gp>0:c+=want[i]*min(gp,12+gp*.2)**2
            deep=-g-GIVE*700
            if deep>0:c+=60*deep*deep+20*deep
        c+=sum(free[i]*(x[i]-rest[i])**2 for i in range(4));odd=x[3]-.6*x[2];return c+pair*odd*odd
    best=None
    for f in starts:
        r=search(cost,f,low,high)
        if best is None or r[1]<best[1]:best=r
    x=best[0]
    for n in range(80):
        g=gaps(d,x,thing);k=np.where(g<-GIVE)[0]
        if not len(k):break
        i=(1,2,3)[k[0]];x[i]=max(low[i],x[i]-.5)
        if x[i]==low[i]:
            if k[0] and x[1]>low[1]:x[1]-=.5
            else:break
    return x,gaps(d,x,thing)
if __name__=='__main__':
    for side in(0,1):
        H=build(side)
        for d in H:print(side,d['f'],'verts',len(d['vi']),'a',d['a'].round(2),'b',d['b'].round(2),'c',d['c'].round(2),'bones mm',[round(float(np.linalg.norm(d['p'][k+1]-d['p'][k])*1000)) for k in range(3)])

def together(H,lean=(0,3,0,-3,-7)):
    # sideways turn of each finger that lays it beside the middle one (lean = degrees left over, towards the middle finger at the tips)
    mid=H[2];pn=mid['palm'];ref=joints(mid,[0,0,0,0]);rd=ref[1]-ref[0];rd=unit(rd-pn*(rd@pn));out=[0.]
    for k,d in enumerate(H[1:],1):
        best=(9,0)
        for a in np.arange(d['low'][0],d['high'][0]+.01,.5):
            q=joints(d,[a,0,0,0]);v=q[1]-q[0];v=unit(v-pn*(v@pn));ang=np.degrees(np.arctan2(np.cross(rd,v)@pn,rd@v))
            sgn=np.sign(np.cross(rd,unit(joints(d,[5,0,0,0])[1]-q[0]*0-joints(d,[5,0,0,0])[0]))@pn-np.cross(rd,unit(joints(d,[0,0,0,0])[1]-joints(d,[0,0,0,0])[0]))@pn) or 1
            e=abs(ang-lean[k]*sgn*0)
            if e<best[0]:best=(e,a)
        out.append(best[1])
    return out
def wrap(d,thing,x0=0.,give=.003,step=1.):
    # closes one finger joint by joint, as a hand does: each joint bends until the pad of its own bone touches, or flesh anywhere beyond it is pressed give deep
    x=np.array([x0,d['low'][1],max(d['low'][2],-5),max(d['low'][3],-5)],float)
    for i in(1,2,3):
        m=d['part']>=i-1;pad=(d['part']==i-1)&d['pad']
        def bad(x):h=thing(bend(d,x));return h[m].min()<-give
        def touch(x):return thing(bend(d,x))[pad].min()<=0
        while x[i]+step<=d['high'][i] and not touch(x):
            x[i]+=step
            if bad(x):x[i]-=step;break
        for s_ in(.5,.25):
            if x[i]+s_<=d['high'][i] and not touch(x):
                x[i]+=s_
                if bad(x):x[i]-=s_
    return x

def fit(d,thing,x0=0.,want=(1,1,1),give=.0025,ease=None,free=.004,grid=7.,keep=None,lim=None,pair=.004):
    # tries every bend of the three joints on a coarse grid and then refines: pads as near as they can come, nothing pressed deeper than give
    lo,hi=(d['low'].copy(),d['high'].copy()) if lim is None else (np.array(lim[0],float),np.array(lim[1],float));lo[0]=hi[0]=x0;P=[(d['part']==i) for i in range(3)];pads=[m&d['pad'] for m in P];rest=np.zeros(4) if ease is None else np.asarray(ease,float)
    def cost(x):
        h=thing(bend(d,x))*1000;c=0
        for i in range(3):
            gp=h[pads[i]].min();g=h[P[i]].min()
            if gp>0:c+=want[i]*min(gp,12+gp*.2)**2
            deep=-g-give*1000
            if deep>0:c+=60*deep*deep+20*deep
        odd=x[3]-.6*x[2];c+=pair*odd*odd+free*((x[1:]-rest[1:])**2).sum()
        if keep is not None:c+=keep(x)
        return c
    best=None
    for a in np.arange(lo[1],hi[1]+.1,grid):
        for b in np.arange(lo[2] if lim is not None else max(lo[2],-5),hi[2]+.1,grid):
            for c_ in np.arange(lo[3] if lim is not None else max(lo[3],-5),hi[3]+.1,grid):
                x=np.array([x0,a,b,c_]);c=cost(x)
                if best is None or c<best[1]:best=(x,c)
    x,c=search(cost,best[0],lo,hi,first=4);return x,c,gaps(d,x,thing,True)

def fit_thumb(d,thing,want=(0,.3,1),give=.0025,ease=(20,10,15,20),free=(.01,.01,.004,.004),grid=10.,far=None):
    lo,hi=d['low'],d['high'];P=[(d['part']==i) for i in range(3)];pads=[m&d['pad'] for m in P];rest=np.asarray(ease,float)
    def cost(x):
        h=thing(bend(d,x))*1000;c=0
        for i in range(3):
            gp=h[pads[i]].min();g=h[P[i]].min()
            if gp>0:c+=want[i]*min(gp,12+gp*.2)**2
            deep=-g-give*1000
            if deep>0:c+=60*deep*deep+20*deep
        c+=sum(free[i]*(x[i]-rest[i])**2 for i in range(4))
        if far is not None:c+=far(joints(d,x)[3])
        return c
    best=None;import itertools
    for x in itertools.product(*[np.arange(lo[i],hi[i]+.1,grid) for i in range(4)]):
        x=np.array(x);c=cost(x)
        if best is None or c<best[1]:best=(x,c)
    x,c=search(cost,best[0],lo,hi,first=5);return x,c,gaps(d,x,thing,True)
def grasp(H,thing,lean=None,verbose=False,far=None,tease=(20,10,15,20)):
    ab=together(H);last=None;out=[None]
    for k,d in enumerate(H[1:],1):
        x,c,g=fit(d,thing,ab[k],ease=last,free=.004 if last is not None else 0);last=x;out.append(x)
        if verbose:print('   ',d['f'],x.round(0),'pad gaps',(g*1e3).round(1),'cost %.1f'%c)
    wall=both(thing,*[caps(d,x) for d,x in zip(H[1:],out[1:])]);x,c,g=fit_thumb(H[0],wall,far=far,ease=tease);out[0]=x
    if verbose:print('    thumb',x.round(0),'pad gaps',(g*1e3).round(1),'cost %.1f'%c)
    return out

def fit_thumb2(d,wall,target,give=.0025,ease=(20,15,15,20),free=.002,grid=10.):
    # the thumb's last pad goes to a place (on the fingers that came round), as near as bones and flesh let it
    lo,hi=d['low'],d['high'];pad=(d['part']==2)&d['pad'];rest=np.asarray(ease,float);import itertools
    def cost(x):
        P=bend(d,x);h=wall(P)*1000;deep=-h.min()-give*1000;c=(60*deep*deep+20*deep) if deep>0 else 0
        e=(P[pad].mean(0)-target)*1000;return c+e@e+free*((x-rest)**2).sum()
    best=None
    for x in itertools.product(*[np.arange(lo[i],hi[i]+.1,grid) for i in range(4)]):
        x=np.array(x);c=cost(x)
        if best is None or c<best[1]:best=(x,c)
    x,c=search(cost,best[0],lo,hi,first=5);P=bend(d,x);return x,c,np.linalg.norm(P[pad].mean(0)-target)*1000,wall(P).min()*1000
def grasp2(H,thing,axis_pt,axis,verbose=False,on=(1,2),out_=.017):
    ab=together(H);last=None;out=[None]
    for k,d in enumerate(H[1:],1):
        x,c,g=fit(d,thing,ab[k],ease=last,free=.004 if last is not None else 0);last=x;out.append(x)
        if verbose:print('   ',d['f'],x.round(0),'pad gaps',(g*1e3).round(1),'cost %.1f'%c)
    wall=both(thing,*[caps(d,x) for d,x in zip(H[1:],out[1:])])
    # target: over the last bones of the index and middle fingers, on their outer side as seen from the handle's axis
    pts=[]
    for k in on:
        q=joints(H[k],out[k]);pts.append((q[2]+q[3])/2)
    m=np.mean(pts,0);v=m-axis_pt;v=v-axis*(v@axis);tgt=m+unit(v)*out_
    x,c,e,dp=fit_thumb2(H[0],wall,tgt);out[0]=x
    if verbose:print('    thumb',x.round(0),'pad from target mm %.1f'%e,'deepest %.1f'%dp)
    return out

def fit_thumb3(d,touch,wall,want=(0,.6,1),give=.0025,ease=(15,20,20,25),free=(.004,.004,.002,.002),grid=10.,across=None):
    # the thumb lies on the handle itself (touch), beside the fingers, and stays out of everything in wall
    lo,hi=d['low'],d['high'];P_=[(d['part']==i) for i in range(3)];pads=[m&d['pad'] for m in P_];rest=np.asarray(ease,float);import itertools
    def cost(x):
        P=bend(d,x);h=touch(P)*1000;c=0
        for i in range(3):
            gp=h[pads[i]].min()
            if gp>0:c+=want[i]*min(gp,12+gp*.2)**2
        deep=-wall(P).min()*1000-give*1000
        if deep>0:c+=60*deep*deep+20*deep
        if across is not None:c+=across(joints(d,x))
        return c+sum(free[i]*(x[i]-rest[i])**2 for i in range(4))
    best=None
    for x in itertools.product(*[np.arange(lo[i],hi[i]+.1,grid) for i in range(4)]):
        x=np.array(x);c=cost(x)
        if best is None or c<best[1]:best=(x,c)
    x,c=search(cost,best[0],lo,hi,first=5);P=bend(d,x);return x,c,gaps(d,x,touch,True)*1000,wall(P).min()*1000
def grasp3(H,bar,stop,verbose=False):
    # stop = something the thumb must stay clear of besides handle and fingers (the weight at the handle's end)
    ab=together(H);last=None;out=[None]
    for k,d in enumerate(H[1:],1):
        x,c,g=fit(d,bar,ab[k],ease=last,free=.004 if last is not None else 0);last=x;out.append(x)
        if verbose:print('   ',d['f'],x.round(0),'pad gaps',(g*1e3).round(1),'cost %.1f'%c)
    wall=both(bar,stop,*[caps(d,x) for d,x in zip(H[1:],out[1:])]);x,c,g,dp=fit_thumb3(H[0],bar,wall);out[0]=x
    if verbose:print('    thumb',x.round(0),'pad gaps',g.round(1),'deepest %.1f'%dp,'cost %.1f'%c,'tip',joints(H[0],x)[3].round(3))
    return out

def beside(H,X):
    # the sideways turn of each finger that lays it along the middle one when the fingers are bent as in X (a list of four angles per finger)
    mid=H[2];pn=mid['palm'];q=joints(mid,X[2]);rd=q[3]-q[0];rd=unit(rd-pn*(rd@pn));out=[0.]
    for k,d in enumerate(H[1:],1):
        best=(9,0.)
        for a in np.arange(d['low'][0],d['high'][0]+.01,.5):
            x=np.array(X[k],float);x[0]=a;q=joints(d,x);v=q[3]-q[0];v=unit(v-pn*(v@pn));e=abs(np.degrees(np.arctan2(np.cross(rd,v)@pn,rd@v)))
            if e<best[0]:best=(e,a)
        out.append(best[1])
    return out
