from arena import *
import re,hashlib
folder,bot,start=sys.argv[1:]
path=Path(folder);path.mkdir()
shutil.copy(bot,path/'rbot.js')
code=(path/'rbot.js').read_text()
def run(i):
 seed=int(start)+i
 s=play(folder,i,'bfc_trainer',seed,code).read_text()
 assert 'Fixture seed '+str(seed) in s and 'Local AI loaded 1' in s
 a=json.JSONDecoder().raw_decode(re.findall('__REPORTextended__(.+)',s)[-1])[0]
 g=a['game']
 assert g['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40' and not g['cheated'] and [g[k] for k in ['baseType','multiTechLevel','powerType','scavengers','alliancesType']]==[2,1,2,0,0]
 p,q=a['playerData'][::(-1 if i%2 else 1)]
 assert p['position']==i%2 and q['ai']['scriptName']=='bfc_trainer.js' and p['ai']['scriptName']=='adaptive.js'
 r=[i,seed,p['usertype'],a['gameTime']//1000,p['kills'],q['kills'],p['droidsBuilt'],q['droidsBuilt']]
 assert min(p['droidsBuilt'],q['droidsBuilt'])>10 and not any(x in s for x in ['ReferenceError:', 'TypeError:', 'SyntaxError:', 'error   |'])
 print(r,flush=True);return r
pending=set();results=[];k=0
with cf.ThreadPoolExecutor(12) as pool:
 while k<100 or pending:
  cap=4 if not Path('baseline/scores.json').exists() else 12
  while k<100 and len(pending)<cap:
   pending.add(pool.submit(run,k));k+=1
  ready,pending=cf.wait(pending,timeout=8,return_when=cf.FIRST_COMPLETED)
  for task in ready:
   results.append(task.result())
  if any(r[2]!='winner' for r in results):
   results.extend(t.result() for t in pending)
   break
(path/'scores.json').write_text(json.dumps(sorted(results)))
print(sum(x[2]=='winner' for x in results),'wins from',len(results))
