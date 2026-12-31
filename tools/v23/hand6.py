# finger weights of the anatomical layers and the see-through shell -> walker/handb.bin (one block per layer, the shell last)
import sys,numpy as np;sys.path.insert(0,'v23');import hand5
n=len(hand5.OFF)-1;idx=[[] for _ in range(n)];A=[[] for _ in range(n)]
for side in(0,1):
    for d,D_ in enumerate(hand5.build(side)):
        q=np.round(np.clip(D_['w'],0,1)*255).astype(int);over=q.sum(1)-255;q[np.arange(len(q)),q.argmax(1)]-=np.maximum(over,0);code=11+side*5+d
        lay=np.searchsorted(hand5.OFF,D_['vi'],side='right')-1
        for l in range(n):
            m=lay==l;idx[l].append(D_['vi'][m]-hand5.OFF[l]);A[l].append(np.c_[q[m],np.full(m.sum(),code)])
blob=np.array([n],'<u4').tobytes()
for l in range(n):
    i=np.concatenate(idx[l]);a=np.concatenate(A[l]).astype('u1');blob+=np.array([len(i)],'<u4').tobytes()+i.astype('<u4').tobytes()+a.tobytes();print('layer',l,'points',len(i))
open(hand5.RD+'handb.bin','wb').write(blob);print('handb.bin',len(blob))
