import json,numpy as np
LEFT='lunge birddog deadbug climber dbrow sideplank splitsquat'.split();MAXS=('twist','pallof')
def curve(m,g,src='v16/out/'):
    z=np.load(src+m+'.npz')
    if 'g_'+g+'_L' not in z:return None
    a,b=z['g_'+g+'_L'],z['g_'+g+'_R'];v=a if m in LEFT else np.maximum(a,b) if m in MAXS else (a+b)/2
    n=len(v);w=np.interp(np.arange(60)/60*n,np.arange(n+1),np.r_[v,v[0]]);F=np.fft.rfft(w);F[max(3,n//2):]=0;return np.clip(np.fft.irfft(F,60),.005,1)
