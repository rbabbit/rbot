import urllib.request as u,urllib.error as e,json
base='https://wz2100.uk/bot/'
feed=json.load(u.urlopen(base+'results.json'))
idx=json.load(u.urlopen(base+'archive/index.json'))
json.dump(idx,open('filtered-battle-index.json','w'))
assert len(feed)==len(idx) and all(idx[str(g['date'])]['duration']>=600 for g in feed)
print(len(feed),min(v['duration'] for v in idx.values()),[v['id'] for v in idx.values() if not v['view']])
for i in [29,40,42,59,98,99,101]:
 for ext in ['json.gz','zip','r4']:
  try:
   with u.urlopen(u.Request(base+f'archive/{i}.{ext}',method='HEAD')) as r:print('unexpected',i,ext,r.status)
  except e.HTTPError as ex:assert ex.code==404,(i,ext,ex.code)
print('checked 21 hidden links')
