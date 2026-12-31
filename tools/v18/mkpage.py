import sys,re
s=open(sys.argv[1]+'/app.js').read();m=open('v18/cloth.meta').read();s,n=re.subn(r'const CLO=\{.*?\};\n',lambda _:'const CLO='+m+';\n',s,count=1,flags=re.S);print(n);open('v18/page/app.js','w').write(s);open('v18/page/cloth.bin','wb').write(open('v18/cloth.bin','rb').read())
