# new frames (and bar line) into the page's movement files; muscle data and cloth stay until they are worked out again.  python v31/put.py move...
import json,sys
W='$FLEXMIGO/walker/'
for m in sys.argv[1:]:
    d=json.load(open(W+m+'.json'));n=json.load(open('v31/mov/%s.json'%m))
    for k in n:d[k]=n[k]
    json.dump(d,open(W+m+'.json','w'),ensure_ascii=False,separators=(',',':'));print(m,sorted(n))
