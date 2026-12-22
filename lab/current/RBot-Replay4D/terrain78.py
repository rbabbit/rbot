exec(open('pie78.py').read().split('data=json')[0])
z=zipfile.ZipFile('map78.wz')
for n in z.namelist():
 if n.endswith(('.map','level.json','.lev','struct.json')):print(n,z.read(n)[:350])
for k in json.load(open('names78.json')):
 d=stats('structure').get(k)
 if d:
  for f in [d.get('baseModel'),d['structureModel'][-1 if 'Hardcrete' not in k else 0]]:
   if f:
    a=read(f).decode().split();print(f,a[:9],a[a.index('LEVELS')+1],a[a.index('CONNECTORS'):][:5] if 'CONNECTORS' in a else '')
print(stats('sensor')['SensorTower2Mk1'])
