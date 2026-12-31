# c.py <P> <tag> <frames,> <out.json> : body with clothes from four sides
import sys,json,numpy as np;P,tag,fr,o=sys.argv[1:5];O=P+'/dl/root/out/';sk,sh,te=[.80,.52,.38],[.16,.20,.29],[.72,.72,.70];S=[]
top=float(sys.argv[5]) if len(sys.argv)>5 else 1.25
for f in map(int,fr.split(',')):
    for cam in([20,8,3.0,0,top,0],[150,10,3.0,0,top,0],[60,-15,1.7,.16,top+.08,0],[35,40,1.7,.16,top+.17,0]):S.append(dict(parts=[dict(v=O+'%s_%s.npy'%(tag,k),f=f,t=O+'tri_%s.npy'%k,c=c) for k,c in(('body',sk),('shorts',sh),('shirt',te))],cam=cam))
json.dump(S,open(o,'w'))
