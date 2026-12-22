exec(open('terrain78.py').read().split('for n in z')[0])
import struct,collections
tiles=list(struct.iter_unpack('<HH',z.read('game.map')[16:22216]))
print(collections.Counter(tiles).most_common(30));print(tiles[37*12:37*13])
print([n for n in base.namelist() if 'tertilesc1hw-128/' in n][:4])
for f in ['blfact2.pie','blderik.pie','blbpower.pie']:
 a=read(f).decode();print(a[:260],a.split('POLYGONS')[1][:120],a.split('LEVEL 2')[-1][:120])
print([x for x in json.loads(z.read('struct.json'))['structures'] if x['name']=='A0LightFactory'][:2])
print([n for n in base.namelist() if 'page-34' in n])
