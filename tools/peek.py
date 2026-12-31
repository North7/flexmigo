import zipfile,re,sys
for p in sys.argv[1:]:
    z=zipfile.ZipFile(p)
    print(p,[(i.filename,i.file_size) for i in z.infolist() if 'sheet' in i.filename or 'shared' in i.filename])
    wb=z.read('xl/workbook.xml').decode();print(re.findall(r'<sheet [^>]*name="([^"]+)"',wb))
    ss=[re.sub('<[^>]+>','',t) for t in re.findall(r'<si>(.*?)</si>',z.read('xl/sharedStrings.xml').decode('utf8'),re.S)]
    print(len(ss),ss[:260])
    for i in z.infolist():
        if re.match(r'xl/worksheets/sheet\d+\.xml',i.filename):
            with z.open(i) as f: b=f.read(2500).decode('utf8','ignore')
            print(i.filename,b[:1500])
