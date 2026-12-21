from pathlib import Path
import hashlib,json,sys,concurrent.futures as cf
base=Path('murad')
def check(p,h):assert hashlib.sha256((base/p).read_bytes()).hexdigest()==h
check('../five/protected.js','a1b49b6c4ad3f3db215ccca44780be4604ddd29b6415d960551162344030d6d1')
check('seriesA/RBot.js','20c92d18db79bd55f85c67b32917b55ad638d56b5475311e53024c92e0bd1a45')
check('seriesA/murad.js','600deba51af390229293b3954f8321682bedd0eeeee308fa43f5ef0fcb151c22')
opp=(base/'seriesA/murad.js').read_text()
folder=base/sys.argv[1];folder.mkdir()
old=(base/'seriesA/RBot.js').read_text()
code=old[:old.index('// Fleet readiness')]+(base/'front.inc').read_text(encoding='utf-8-sig')+old[old.index('function shelter('):]
(folder/'RBot.js').write_text(code)
exec(Path('arena.py').read_text().split("if __name__")[0].replace("Path(key+'.js').read_text()","opp").replace("'--gametimelimit=30',","").replace('p.wait(530)','p.wait(540)'))
assert hashlib.sha256((S/'bfc_trainer.js').read_bytes()).hexdigest()=='d11a678a63e3fe4902adc76ebee0905c86d2f7091ef76f3c2386fd292ab87380'
def run(job):
 name,i=job
 seed=(913000 if name=='bfc_trainer' else 814001)+i
 out=folder/name
 s=play(out,i,name,seed,code).read_text()
 assert 'Fixture seed '+str(seed) in s and 'Local AI loaded 1' in s
 assert not any(x in s for x in ['ReferenceError:', 'SyntaxError:', 'TypeError:','error   |'])
 if '__REPORTextended__' not in s:
  print(name,i,'unresolved',flush=True);return [name,i,'unresolved']
 assert (out/f'{i}.wzrp').stat().st_size>10000
 a=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
 g=a['game'];r,b=a['playerData'][::1-2*(i%2)]
 assert not g['cheated'] and g['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
 assert [g[k] for k in ['baseType','multiTechLevel','powerType','scavengers','alliancesType','gameLimit']]==[2,1,2,0,0,0]
 assert b['ai']['scriptName']==name+'.js' and r['position']==i%2 and r['ai']['scriptName']=='adaptive.js'
 assert 'exited normally' in s and not g['timeout']
 assert sorted([r['usertype'],b['usertype']])==['loser','winner']
 if name=='bfc_trainer':assert 'BFC Trainer Rox' in s and any('Rocket' in e['name'] and e['position']==1-i%2 for e in a['researchComplete'])
 else:assert 'MURAD ' in s
 result=[name,i,r['usertype'],a['gameTime']//1000,r['kills'],r['droidsLost'],s.count('FALLBACK '),s.count('COUNTER ')]
 print(*result,flush=True);return result
bad=[2,10,14,20,24,1,7,9,15,19]
jobs=[('bfc_trainer',i) for i in bad]+[('murad',i) for i in range(5)]
for i in range(25):
 if i not in bad:jobs.append(('bfc_trainer',i))
 if i>=5:jobs.append(('murad',i))
with cf.ThreadPoolExecutor(12) as pool:results=list(pool.map(run,jobs))
(folder/'scores.json').write_text(json.dumps(results))
