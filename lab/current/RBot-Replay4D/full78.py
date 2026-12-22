exec(open('info78.py').read().split('print(')[0])
models,textures,kits=json.load(open('pie78.json'))
original=read
levels={}
def read(n):
 return levels[n] if n in levels else original(n)
def building(f):
 if not f:return
 raw=original(f).decode()
 chunks=re.split(r'\bLEVEL\s+\d+\s+',raw)
 for i,chunk in enumerate(chunks[1:]):
  key=f+'-'+str(i)
  levels[key]=(chunks[0]+' LEVEL 1 '+chunk).encode()
  load(key)
  if i:
   for j in (0,1):models[f+'-0'][j].extend(models[key][j])
   del models[key]
 return f+'-0'
for k in json.load(open('names78.json')):
 d=stats('structure').get(k)
 if not d:continue
 f=d['structureModel'][-1 if 'Hardcrete' not in k else 0]
 w={}
 if 'weapons' in d:w=stats('weapons')[d['weapons'][0]]
 elif d.get('sensorID') in ('CCSensor','SensorTower2Mk1'):w=stats('sensor')[d['sensorID']]
 kits[k]=[building(f),building(d.get('baseModel')),load(w.get('mountModel')),load(w.get('model',w.get('sensorModel')))]
def encode(im):
 buf=io.BytesIO();im.save(buf,'WEBP',quality=93);return base64.b64encode(buf.getvalue()).decode()
ground={i:encode(Image.frombytes('RGBA',(1024,1024),pathlib.Path('g%d.raw'%i).read_bytes()).convert('RGB')) for i in [83,84,85]}
for i in [59,71]:ground[i]=encode(Image.open(io.BytesIO(base.read(f'texpages/tertilesc1hw-128/tile-{i}.png'))))
json.dump([models,textures,kits,tiles,ground],open('full78.json','w'))
