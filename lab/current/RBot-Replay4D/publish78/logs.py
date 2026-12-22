import json,pathlib,glob
out={}
for i in [54,78]:
 f=glob.glob('/home/punkech/motion78/regen/%d/home/logs/gamelog*'%i)[0]
 x=json.JSONDecoder().raw_decode(open(f).read().split('__REPORTextended__')[-1])[0]
 print(i,[(a['position'],a['index'],a['name'],a['usertype']) for a in x['playerData']])
 pos={a['position']:a['index'] for a in x['playerData']}
 out[i]=[[a['time'],pos[a['position']],a['name']] for a in x['researchComplete']]
 print(len(out[i]),out[i][:3])
json.dump(out,open('researchLogs.json','w'))
