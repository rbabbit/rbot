import glob,json
out={}
for id in (54,78):
 f=glob.glob('/home/punkech/motion78/regen/%s/home/logs/gamelog*'%id)[0]
 rows=[]
 for l in open(f):
  if l.startswith('__REPORT'):
   x=json.JSONDecoder().raw_decode(l[l.index('{'):])[0]
   rows.append([x['gameTime'],*[p['kills'] for p in sorted(x['playerData'],key=lambda p:p['index'])[:2]]])
 print(id,rows[:2],rows[-3:])
 out[id]=rows
print(json.dumps(out))
