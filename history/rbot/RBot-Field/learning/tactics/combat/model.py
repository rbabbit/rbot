from arena import *
import re,random,math
def result(f,opp,seed,adaptive=True):
 s=f.read_text(errors='replace')
 assert 'exited normally' in s and 'Local AI loaded 1' in s and 'Fixture seed '+str(seed) in s and not re.search(r'error +\||Uncaught exception|fatal +\|',s),f
 r=json.JSONDecoder().raw_decode(re.findall('__REPORTextended__(.+)',s)[-1])[0]
 i=int(f.stem)%2
 p,b=r['playerData'][i],r['playerData'][1-i]
 assert p['ai']['scriptName']==('adaptive.js' if adaptive else 'frozen.js') and b['ai']['scriptName']==opp+'.js'
 assert r['game']['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40'
 assert f.with_suffix('.wzrp').stat().st_size>10000
 fac=[int(t) for t in re.findall('^ '+str(i)+r' \|.*?\((\d+)/',s,re.M)]
 t=r['gameTime']/1000
 assert r['game']['gameLimit']==1800000,r['game']; y=int(p['usertype']=='winner' and t<1800)
 rec=dict(id=int(f.stem),seed=seed,opp=opp,side=i,win=y,outcome='limit' if t>=1800 else p['usertype'],sec=t,factories=fac[-1],kills=p['kills'],lost=p['droidsLost'],research=p['researchComplete'])
 if adaptive:rec.update(json.JSONDecoder().raw_decode(re.findall('^LEARN (.+)',s,re.M)[0])[0])
 return rec
