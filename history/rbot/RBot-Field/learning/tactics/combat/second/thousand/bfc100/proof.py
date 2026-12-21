from arena import *
import csv,zipfile,hashlib,collections,re
p=Path('old28')
src=Path('../..')
hashcode=hashlib.sha256
z=zipfile.ZipFile(src/'RBot-Combat.wz')
script=z.read('multiplay/skirmish/rbot_combat.js')
assert script==(p/'rbot.js').read_bytes()==(src/'evalB.js').read_bytes()
key=hashcode(script).hexdigest()
old=list(csv.DictReader((src/'matches.csv').open()))
assert len(old)==28 and all(r['sha256']==key and r['outcome']=='winner' for r in old)
print('Source confirmed',key)
rows=[]
for i in range(10):
 s=(p/f'{i}.log').read_text()
 assert 'Fixture seed '+str(913000+i) in s and 'Local AI loaded 1' in s
 assert not any(x in s for x in ['ReferenceError:', 'TypeError:', 'SyntaxError:', 'error   |'])
 a=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
 g=a['game']
 assert g['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40' and not g['cheated'] and [g[k] for k in ['baseType','multiTechLevel','powerType','scavengers','alliancesType']]==[2,1,2,0,0]
 r,b=a['playerData'][::(-1 if i%2 else 1)]
 assert r['position']==i%2 and b['ai']['scriptName']=='bfc_trainer.js' and r['ai']['scriptName']=='adaptive.js'
 assert g['timeout'] or sorted([r['usertype'],b['usertype']])==['loser','winner']
 assert (p/f'{i}.wzrp').stat().st_size>10000
 rows.append([i+1,913000+i,['North','South'][i%2],'timeout' if g['timeout'] else r['usertype'],a['gameTime']//1000,r['kills'],b['kills'],r['droidsBuilt'],b['droidsBuilt'],key,hashcode((S/'bfc_trainer.js').read_bytes()).hexdigest()])
with (p/'results.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('Game Seed RBotStart RBotResult Seconds RBotKills BFCKills RBotBuilt BFCBuilt RBotSHA256 BFCMainSHA256'.split());w.writerows(rows)
print(collections.Counter((r[2],r[3]) for r in rows))
