# her bust under the top into fem.bin (after everything else in it: per point index/32768, index%32768, dx, dy, dz in 0.1 mm) and its count into fem.json "bust":  python v32/putbra.py <walker> <npz>
import sys,json,numpy as np
D=sys.argv[1].rstrip('/')+'/';J=json.load(open(D+'fem.json'));z=np.load(sys.argv[2]);b=np.frombuffer(open(D+'fem.bin','rb').read(),'<i2')[:sum(J['n'])*3]
i=z['ix'];x=np.c_[i//32768,i%32768,np.round(z['d']*1e4)].astype('<i2');J['bust']=len(i);open(D+'fem.bin','wb').write(b.tobytes()+x.tobytes());json.dump(J,open(D+'fem.json','w'),separators=(',',':'));print('bust points',len(i))
