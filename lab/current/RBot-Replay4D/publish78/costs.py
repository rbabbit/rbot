import zipfile,json,gzip
z=zipfile.ZipFile('C:/Users/punke/Downloads/mp.wz')
stats=[json.loads(z.read('stats/'+n+'.json')) for n in ['body','propulsion','weapons']]
out={}
for i in [54,78]:
 b=gzip.open(str(i)+'.r4').read();m=json.loads(b[-4-int.from_bytes(b[-4:],'little'):-4])
 out[i]=[0 if a[1] or a[2]=='none' else stats[0][a[6]]['buildPower']*(100+stats[1][a[7]]['buildPower'])//100+stats[2][a[2]]['buildPower'] for a in m]
 print(set(out[i]))
json.dump(out,open('costs.json','w'))
