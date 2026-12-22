import zipfile,json,pathlib
base,mp=[zipfile.ZipFile(pathlib.Path.home()/'Downloads'/f) for f in ['base.wz','mp.wz']]
def stats(n):return json.loads(mp.read('stats/'+n+'.json'))
for k in json.load(open('names78.json')):
 if k in stats('weapons'): print(k,{a:b for a,b in stats('weapons')[k].items() if 'model' in a.lower() or 'mount' in a.lower()})
 if k in stats('body'):
  d=stats('body')[k];print(k,d.get('model'),d.get('propulsionExtraModels',{}).get('HalfTrack'))
for n in base.namelist():
 if any(x in n for x in ['drhbod11.pie','trhvcan2.pie','gnhvcan2.pie','prhhtr3.pie']):
  s=base.read(n).decode();print(n,s[:100],s.split('POLYGONS')[1][:110],s[-92:])
print([n for n in base.namelist() if 'page-14-' in n])
for z in [mp,base]:
 for n in z.namelist():
  if 'hvcan2' in n.lower() or 'tr lcan'.replace(' ','') in n.lower():
   s=z.read(n).decode(); print(n,s[:230],s[-100:])
 print([n for n in z.namelist() if ('tcmask' in n or 'page-16-' in n)][:24])
print(stats('body')['Body1REC']['propulsionExtraModels']['wheeled01'])
print(str(stats('construct'))[:500])
