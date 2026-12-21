import host, json, struct, zipfile
maps = {}
for k, (_,_,name,*_) in host.MODES.items():
    z=zipfile.ZipFile(name)
    tiles=z.read('game.map')
    v,w,h=struct.unpack_from('<III',tiles,4)
    assert v==40
    cells=[struct.unpack_from('<HH',tiles,16+i*4) for i in range(w*h)]
    structures=json.loads(z.read('struct.json'))['structures']
    bases=[[s['position'][1]/128,w-s['position'][0]/128,s['startpos']] for s in structures if s['name']=='A0CommandCentre' and 'startpos' in s]
    print(k,w,h,bases)
    maps[k]=dict(w=h,h=w,bases=bases,terrain=[cells[y*w+x][1] for x in reversed(range(w)) for y in range(h)])
(host.APP/'panel/maps.json').write_text(json.dumps(maps,separators=(',',':')))
