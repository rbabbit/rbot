from arena import *
import re,hashlib
folder,bot,n,start=sys.argv[1:]
path=Path(folder);path.mkdir()
code=Path(bot).read_text()
shutil.copy(bot,path/'rbot.js');assert hashlib.sha256(Path(bot).read_bytes()).hexdigest()=='8c0bcfd31261a460de81528b82f16d58fec8d9054d742ff52edc900c5efd143d' if bot=='stock.js' else True
def run(i):
 seed=int(start)+i
 s=play(folder,i,'bfc_trainer',seed,code).read_text()
 assert 'Fixture seed '+str(seed) in s and 'Local AI loaded 1' in s
 a=json.JSONDecoder().raw_decode(re.findall('__REPORTextended__(.+)',s)[-1])[0]
 g=a['game']
 assert g['mapHash'].startswith('549144b487905dd39435') and not g['cheated'] and [g[k] for k in ['baseType','multiTechLevel','powerType','scavengers','alliancesType']]==[2,1,2,0,0]
 p,q=a['playerData'][::(-1 if i%2 else 1)]
 r=[i,seed,p['usertype'],a['gameTime']//1000,p['kills'],q['kills'],p['droidsBuilt'],q['droidsBuilt']]
 assert min(p['droidsBuilt'],q['droidsBuilt'])>10 and not any(x in s for x in ['ReferenceError:', 'TypeError:', 'SyntaxError:']);print(r,flush=True);return r
results=[run(0),run(1)]
with cf.ThreadPoolExecutor(12) as ex:results.extend(ex.map(run,range(2,int(n))))
(path/'scores.json').write_text(json.dumps(results))
print(sum(x[2]=='winner' for x in results),'wins')
