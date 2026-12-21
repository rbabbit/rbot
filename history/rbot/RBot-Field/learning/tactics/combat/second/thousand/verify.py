from league import *
import csv,zipfile
def check():
 rows=[]
 selected=read('candidate.json')
 assert render(selected)==Path('candidate.js').read_text()
 assert Path('evalB.js').read_bytes()==Path('../evalB.js').read_bytes()
 shortlist=read('shortlist.json')
 assert selected in shortlist
 for label in ['baseline']+['gen'+str(j) for j in range(6)]+['selection','matched','duel']:
  folder=Path(label)
  assert len(list(folder.glob('*.json')))==100
  if label.startswith('gen'):nets=read(label+'.nets.json')
  for i in range(100):
   r=read(folder/f'{i}.json')
   expected=champ if label=='baseline' else selected if label in ('matched','duel') else shortlist[i//20] if label=='selection' else nets[i//10]
   assert r['net']==expected
   if label in ['baseline','matched']:assert r['opp']==opps[i//2] and r['seed']==1100000+i
   if label=='duel':assert r['opp']=='champion' and r['seed']==1400000+i
   f=folder/f'{i}.log'
   rec=result(f,r['opp'],r['seed'])
   assert all(r[k]==v for k,v in rec.items())
   s=f.read_text()
   rep=json.JSONDecoder().raw_decode(re.findall('__REPORTextended__(.+)',s)[-1])[0]
   assert not rep['game']['cheated'] and rep['game']['baseType']==2 and rep['game']['multiTechLevel']==1 and rep['game']['powerType']==2
   p=rep['playerData'][i%2]
   assert p['position']==i%2
   units=re.findall('^RBUNIT [0-9]+ (\\w+) (\\w+)',s.split('__REPORTextended__')[0],re.M)
   if len(units)!=p['droidsBuilt']:print('count mismatch',label,i,len(units),p['droidsBuilt'])
   assert all(z in ('HalfTrack','CyborgLegs') for b,z in units)
   rows.append(dict(stage=label,**rec,hash=hashlib.sha256(render(expected).encode()).hexdigest(),cobra=units.count(('Body5REC','HalfTrack')),borgs=sum(z=='CyborgLegs' for b,z in units),built=p['droidsBuilt'],logged=len(units)))
  rr=rows[-100:]
  print(label,Counter(r['outcome'] for r in rr),flush=True)
  if label in ('baseline','matched','duel'):
   print(Counter((r['opp'],r['side'],r['outcome']) for r in rr))
 assert len(rows)==1000
 with open('results.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':check()
