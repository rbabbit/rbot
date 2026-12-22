import os
os.chdir('..')
exec(open('full78.py').read().split('for k in json.load')[0])
models,textures,kits,_,_=json.load(open('full78.json'))
names=json.load(open('names78.json'))
S,W,B,D,SN=[stats(n) for n in ('structure','weapons','body','propulsion','sensor')]
for db in [S,W,B,D]:
 for key,v in db.items():names[key]=v.get('name',key)
for key in json.load(open('publish78/missing.json')):
 try:
  if len(key)==1:
   d=S[key[0]];w=W[d['weapons'][0]] if d.get('weapons') else SN.get(d.get('sensorID'),{})
   kit=[building(d['structureModel'][-1 if 'Factory' in key[0] else 0]),building(d.get('baseModel')),load(w.get('mountModel')),load(w.get('model',w.get('sensorModel')))]
  else:
   body,drive,n=key;d=B[body];w=W[n] if n!='none' else stats('construction')['Spade1Mk1']
   kit=[load(d['model']),load(d.get('propulsionExtraModels',{}).get(drive,{}).get('left')),load(w.get('mountModel')),load(w.get('model',w.get('sensorModel')))]
  kits[''.join(key)]=kit
 except Exception as e:print('ERR',key,repr(e))
_,_,_,tiles,g=json.load(open('full78.json'))
print(len(kits),len(models),len(textures))
json.dump([models,textures,kits,tiles,g,names],open('publish78/models.json','w'),separators=(',',':'))

