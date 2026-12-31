# a regenerated movement's bones and bar path go into the page's file: python v25/inmov.py <walker> <move> <dir with move.json>
import json,sys
R,m,v=sys.argv[1:4];n=json.load(open('%s/%s.json'%(v,m)));d=json.load(open(R+'/%s.json'%m));d['frames']=n['frames']
if 'bar' in n:d['bar']=n['bar']
json.dump(d,open(R+'/%s.json'%m,'w'),ensure_ascii=False,separators=(',',':'));print(m,'frames in')
