import sys,concurrent.futures as cf
from make import *
sys.path.insert(0,str(root.parent))
import arena
assert Path.cwd()==root.parent
assert Path('mgflame.js').read_bytes()==Path('recovery/reserveMG/rush.js').read_bytes()
def play(folder,i,opp,seed,code):
 folder.mkdir(exist_ok=True)
 assert not (folder/f'{i}.log').exists()
 (folder/f'{i}.js').write_text(code)
 s=arena.play(str(folder),i,opp,seed,code).read_text()
 assert 'Local AI loaded 1' in s and f'Fixture seed {seed}\n' in s and (folder/f'{i}.wzrp').stat().st_size>10000
 assert not any(x in s for x in ['ReferenceError:', 'SyntaxError:', 'TypeError:','error   |'])
 a=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
 g=a['game'];r,b=a['playerData'][::1-2*(i%2)]
 assert not g['cheated'] and g['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
 assert [g[k] for k in ['baseType','multiTechLevel','powerType','scavengers','alliancesType','gameLimit']]==[2,1,2,0,0,1800000]
 assert b['ai']['scriptName']==opp+'.js' and r['position']==i%2 and r['ai']['scriptName']=='adaptive.js'
 assert g['timeout'] or sorted([r['usertype'],b['usertype']])==['loser','winner']
 assert opp!='bfc_trainer' or 'BFC Trainer Rox' in s
 result=['timeout' if g['timeout'] else r['usertype'],a['gameTime']//1000,r['kills'],r['droidsLost']]
 print(folder.name,i,seed,opp,*result,flush=True)
 return result
if __name__=='__main__':
 tag=sys.argv[1]
 table=json.loads((root/'model.json').read_text())['table'] if (root/'model.json').exists() else {}
 def train(i):
  return play(root/tag,i,'mgflame' if i%4>=2 else 'bfc_trainer',int(sys.argv[4])+i,build(table,True,(i//4)%2))
 with cf.ThreadPoolExecutor(10) as pool:list(pool.map(train,range(int(sys.argv[2]),int(sys.argv[3]))))
