# the version that is online now, at the same moments: old.py <P> <move> f1,f2..
import sys;sys.path[:0]=['v11'];import numpy as np;from kp import posed
P,m,fr=sys.argv[1:4];fr=list(map(int,fr.split(',')));O=P+'/dl/root/out/';z=np.load('v11/body.npz');V,J,W_=z['V'].astype(float),z['J'].astype(int),z['W'].astype(float);M=np.load('v19/sim/track_%s.npz'%m)['M'];n0=int(np.load('v19/hang.npz')['n0'])
C=np.memmap('v19/sim/%s.out'%m,'<f4','r').reshape(-1,21004,3);print(m,len(M),len(C))
keep=~((V[:,1]>1.485));F=z['F'];np.save(O+'tri_old.npy',F)
np.save(O+'old_%s_body.npy'%m,np.array([posed(M[f],V,J,W_) for f in fr],'f4'));np.save(O+'old_%s_shorts.npy'%m,np.array(C[fr][:,:n0]));np.save(O+'old_%s_shirt.npy'%m,np.array(C[fr][:,n0:]))
