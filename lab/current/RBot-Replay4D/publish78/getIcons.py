import json,base64,urllib.request,concurrent.futures,zipfile
rows={r['nativeId']:r for r in json.load(open('iconSource.json',encoding='utf8'))['records'] if 'multiplayer' in r['modes']}
ids=json.load(open('actualNames.json',encoding='utf8'))
stats=json.loads(zipfile.ZipFile('C:/Users/punke/Downloads/mp.wz').read('stats/research.json'))
paths={i:rows[i]['image'] or rows[stats[i]['statID']]['image'] for i in ids}
def fetch(path):
 b=urllib.request.urlopen('https://wz2100.uk'+path,timeout=12).read()
 assert b[8:12]==b'WEBP'
 return path,'data:image/webp;base64,'+base64.b64encode(b).decode()
with concurrent.futures.ThreadPoolExecutor(4) as pool: imgs=dict(pool.map(fetch,set(paths.values())))
print(len(imgs),len(ids))
json.dump({i:imgs[p] for i,p in paths.items()},open('iconMap.json','w'))
