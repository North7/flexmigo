# the arms solved by rackfix.py go into the page's file for that movement: python v25/putmov.py <walker> <move> [solved file]
import sys,json
RD=sys.argv[1].rstrip('/')+'/';m=sys.argv[2];s=json.load(open(sys.argv[3] if len(sys.argv)>3 else 'v25/mov/%s.json'%m));d=json.load(open(RD+m+'.json'))
d['frames']=s['frames'];d['bar']=s['bar'];json.dump(d,open(RD+m+'.json','w'),separators=(',',':'));print(m,len(d['frames']),'bones; grip axis in the hand',s['grip']['axis'])
