import zipfile,json,pathlib
base,mp=[zipfile.ZipFile(pathlib.Path.home()/'Downloads'/f) for f in ['base.wz','mp.wz']]
def stats(n):return json.loads(mp.read('stats/'+n+'.json'))
import io,base64,gzip,re
from PIL import Image,ImageChops,ImageColor
files={n.split('/')[-1].lower():(z,n) for z in [base,mp] for n in z.namelist()}
def read(n):
 z,f=files[n.lower()];return z.read(f)
models={};textures={}
def load(n):
 if not n or n in models:return n
 a=read(n).decode().split()
 def rows(key):
  if key not in a:return []
  b=a.index(key)+1;return [list(map(float,a[i:i+3])) for i in range(b+1,b+1+3*int(a[b]),3)]
 pts=rows('POINTS');cc=rows('CONNECTORS');tex=a[a.index('TEXTURE')+2]
 b=a.index('POLYGONS')+1;i=b+1;pos=[];uv=[]
 for j in range(int(a[b])):
  flags=int(a[i],16);count=int(a[i+1]);i+=2
  assert count==3
  for v in a[i:i+3]:pos.extend(pts[int(v)])
  i+=3
  if flags&0x4000:i+=4
  uv.extend([float(x)/(256 if a[1]=='2' else 1) for x in a[i:i+6]]);i+=6
 models[n]=[pos,uv,tex,cc]
 print(n,tex,cc[:1],min(x[0] for x in pts),max(x[0] for x in pts))
 if tex not in textures:
  pic=Image.open(io.BytesIO(read(tex))).convert('RGBA')
  mask=re.match('page-[0-9]+',tex)[0]+'_tcmask.png'
  textures[tex]=[]
  for color in ['#25ead7','#ff772d']:
   rgb=pic.convert('RGB')
   if mask in files:
    m=Image.open(io.BytesIO(read(mask))).convert('RGBA').getchannel('A')
    tint=ImageChops.add(rgb,Image.new('RGB',pic.size,color),1,-109)
    rgb=Image.composite(tint,rgb,m)
   rgb.putalpha(pic.getchannel('A'))
   buf=io.BytesIO();rgb.save(buf,'WEBP',quality=93);textures[tex].append(base64.b64encode(buf.getvalue()).decode())
 return n
data=json.loads(gzip.decompress(base64.b64decode(open('test78.b64','rb').read())))[0]
kits={}
for p,s,n,m,k,i,*rest in data:
 if s:continue
 body,drive=rest[:2];key=body+drive+n
 if key in kits:continue
 d=stats('body')[body];w=stats('weapons')[n] if n!='none' else stats('construction')['CyborgSpade' if drive=='CyborgLegs' else 'Spade1Mk1']
 kits[key]=[load(d['model']),load(d.get('propulsionExtraModels',{}).get(drive,{}).get('left')),load(w.get('mountModel')),load(w.get('model',w.get('sensorModel')))]
json.dump([models,textures,kits],open('pie78.json','w'))
