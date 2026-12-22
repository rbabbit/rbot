from pathlib import Path
import json,gzip,struct
extra=[['Sys-SensoTower01'],['Body11ABT','hover01','Cannon1Mk1'],['Body11ABT','hover01','Cannon4AUTOMk1']]
for path in [*Path('../publish78').glob('*.r4'),*Path('audit').glob('*.r4'),*Path('.').glob('*.r4')]:
 data=gzip.decompress(path.read_bytes())
 for p,b,w,h,k,j,body,*_ in json.loads(data[-4-int.from_bytes(data[-4:],'little'):-4]):
  if not b and w=='none' and k in (1,8,11,13):extra.append([body,_[0],'role'+str(k)])
json.dump(json.load(open('missing.json'))+[list(k) for k in set(map(tuple,extra))],open('v6/missing.json','w'))
src=Path('models.py').read_text().replace('backlog91/missing','backlog91/v6/missing').replace('backlog91/more','backlog91/v6/assets').replace('exec(code)',"""code=code.replace('w=W[n] if', 'w=SN["SensorTurret1Mk1"] if n=="role1" else stats("repair")["LightRepair1"] if n=="role8" else stats("repair")["CyborgRepair"] if n=="role11" else {} if n=="role13" else W[n] if')
exec(code)""")
exec(src)

