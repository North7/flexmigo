# list equipment shapes that move with each movement
import re,glob
R=glob.glob('$FLEXMIGO')[0]
L=open(R).read().split('\n')
for i in range(424,582):print(i+1,L[i][:420])
