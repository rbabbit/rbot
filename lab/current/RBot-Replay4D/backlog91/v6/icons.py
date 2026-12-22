import json,zipfile,pathlib,base64
p=pathlib.Path.home()/'Downloads'
b=zipfile.ZipFile(p/'base.wz')
m=zipfile.ZipFile(p/'mp.wz')
icons=json.load(open('../publish78/iconMap.json'))
for k,v in json.loads(m.read('stats/research.json')).items():
 f='images/intfac/'+v.get('iconID','').lower()+'.png'
 if k not in icons and f in b.namelist():icons[k]='data:image/png;base64,'+base64.b64encode(b.read(f)).decode()
c=json.load(open('audit/catalog.json'))
c['art']=icons
json.dump(c,open('v6/catalog.json','w'))

