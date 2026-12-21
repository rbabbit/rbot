import sys,hashlib,json,concurrent.futures as cf
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from arena import play
tag,bot,start,end=sys.argv[1:]
out=Path('recovery')/tag;out.mkdir(exist_ok=True)
code=Path(bot).read_text()
for name,src in [('rbot.js',code),('rush.js',Path('mgflame.js').read_text())]:
 p=out/name
 if p.exists():assert p.read_text()==src
 else:p.write_text(src)
def run(i):
 assert not (out/f'{i}.log').exists()
 a=play(str(out),i,'mgflame',913000+i,code).read_text()
 assert 'Local AI loaded 1' in a and 'Fixture seed '+str(913000+i) in a
 assert not any(x in a for x in ['ReferenceError:', 'SyntaxError:', 'TypeError:','error   |'])
 d=json.JSONDecoder().raw_decode(a.split('__REPORTextended__')[-1])[0]
 r,b=d['playerData'][::1-2*(i%2)];g=d['game']
 assert b['ai']['scriptName']=='mgflame.js' and r['position']==i%2 and g['mapHash'].startswith('549144b487905dd39435') and not g['cheated']
 assert [g[k] for k in ['baseType','multiTechLevel','powerType','scavengers','alliancesType','gameLimit']]==[2,1,2,0,0,1800000]
 print(i,'timeout' if g['timeout'] else r['usertype'],d['gameTime']//1000,r['droidsBuilt'],r['droidsLost'],b['droidsBuilt'],flush=True)
with cf.ThreadPoolExecutor(10) as pool:list(pool.map(run,range(int(start),int(end))))
