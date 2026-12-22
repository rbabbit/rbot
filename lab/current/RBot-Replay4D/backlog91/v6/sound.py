exec(open('bank.py').read().split('sounds=set')[0])
bank=json.load(open('audio1/battle2.json'))
for s in ('cybgrnd.ogg','hevlsr.ogg','lrgexpl.ogg'):
 bank['fx'][s]=base64.b64encode(base.read(files.get(s,'audio/multi/'+s))).decode()
for k,v in w.items():
 if v.get('weaponWav') in bank['fx']:bank['guns'][k]=v['weaponWav']
bank['impacts']={k:v['explosionWav'] for k,v in w.items() if v.get('explosionWav')=='lrgexpl.ogg'}
assert 'atnkexpl.ogg' not in bank['fx']
json.dump(bank,open('v6/bank.json','w'))
