from pathlib import Path
import csv,statistics as st,re,collections,json,hashlib
out=Path("pushrepair25")
original=Path("round09test")
assert hashlib.sha256((out/'rbot.js').read_bytes()).hexdigest()=='f411b078f2348abe5db22c1a22e85a190b77d69f2e0d8672abe4613c947cc017'
assert hashlib.sha256((original/'rbot.js').read_bytes()).hexdigest()=='d1f438badec2aa5776bef91b7ef75f328e1e731c32c082001870d122876f0668'
old=list(csv.DictReader((original/'results.csv').open()))
rows=[]
prior=list(csv.DictReader(open('repair25vsrox/comparison.csv')))
budget=[]

def check(p,i):
 s=(p/f'{i}.log').read_text()
 assert f'Fixture seed {913000+i}\n' in s and 'Local AI loaded 1' in s
 assert not any(e in s for e in ['ReferenceError:', 'TypeError:', 'SyntaxError:', 'error   |'])
 a=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
 g=a['game']
 assert g['mapHash']=='549144b487905dd39435ff44a76413e0ab62f5f04235c90379b2fb9eec390c40' and not g['cheated']
 assert [g[k] for k in ['baseType','multiTechLevel','powerType','scavengers','alliancesType','gameLimit']]==[2,1,2,0,0,1800000]
 r,b=a['playerData'][::(-1 if i%2 else 1)]
 assert r['position']==i%2 and b['position']==1-i%2 and b['ai']['scriptName']=='bfc_trainer.js' and r['ai']['scriptName']=='adaptive.js'
 assert g['timeout'] or sorted([r['usertype'],b['usertype']])==['loser','winner']
 assert (p/f'{i}.wzrp').stat().st_size>10000
 return ['timeout' if g['timeout'] else r['usertype'],a['gameTime']//1000,r['kills'],r['droidsLost'],r['droidsBuilt']],s
for i in range(25):
 if not (out/f'{i}.wzrp').exists():continue
 a,_=check(original,i);b,s=check(out,i)
 assert a[0]==old[i]['RBotResult'] and int(old[i]['Seed'])==913000+i
 samples=[list(map(int,l.split()[1:])) for l in s.splitlines() if l.startswith('BUDGET ')]
 assert samples and all(not n or b+n<=c for t,b,c,p,o,w,n in samples)
 budget.extend(samples)
 centres=[int(x) for x in re.findall('^CENTRES [0-9]+ ([0-9]+)',s,re.M)]
 fixed=set(re.findall('^FIXED [0-9]+ ([0-9]+)',s,re.M));shot=set(re.findall('^REFIRE [0-9]+ ([0-9]+)',s,re.M))
 assert shot<=fixed
 rows.append([i+1,913000+i,old[i]['RBotStart'],*a,*b,max(centres or [0]),len(fixed),len(shot),f'{i}.wzrp',prior[i]['original-repair result']])
print('counts',len(rows),[(j,collections.Counter((r[2],r[j]) for r in rows)) for j in [3,8]])
print('changed',[(r[0],r[3],r[8]) for r in rows if r[3]!=r[8]])
print('centres',collections.Counter(r[13] for r in rows),'healed',sum(r[14] for r in rows),'refired',sum(r[15] for r in rows))
both=[r for r in rows if r[3]==r[8]=='winner']
if both:print('paired wins',len(both),[[round(st.mean(r[k] for r in both),1) for k in (j,j+5)] for j in [4,5,6,7]])
if len(rows)==25:
 with (out/'comparison.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['Game','Seed','RBot start']+[n+' '+k for n in ['Original','Limited repair'] for k in ['result','seconds','kills','units lost','units built']]+['Peak centres','Units repaired','Repaired units firing again','Repair replay','Previous repair result']);w.writerows(rows)

print('changed vs repair',[(r[0],r[-1],r[8]) for r in rows if r[-1]!=r[8]])
print('winning samples',sum(q[5] for q in budget))
for k in [2,8,10,15,20]:
 if (out/f'{k}.log').exists():
  print(k+1,[x for x in (out/f'{k}.log').read_text().splitlines() if x.startswith('BUDGET 1000002 ')])
