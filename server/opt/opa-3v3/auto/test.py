from pathlib import Path
import tempfile,sqlite3,json,sys
import policy as p,worker as w,mp_learning as m
with tempfile.TemporaryDirectory() as t:
 p.ROOT=w.ROOT=Path(t);w.DB=p.ROOT/'check.db'
 assert p.selected()==p.BASE and p.BASE in Path('engine').read_bytes()
 for i in (0,1):
  for _ in range(2):
   l=m.Learner(bool(i),w.DB)
   for line in Path(str(i)+'.sample').read_text().splitlines():l.feed(line)
   assert l.done
 with sqlite3.connect(w.DB) as db:
  state=json.loads(db.execute('select data from models').fetchone()[0])
  assert state['n']==2 and state['proposal']
 p.busy(True);assert not w.idle();p.busy(False)
 w.idle=lambda *a:True
 def fake(*a,**kw):return len(p.read('trial.json',{})['scores'])%2
 w.duel=lambda *a,**kw:0
 w.tick();assert p.read("engine-check.json",{})["passed"]
 w.duel=fake
 for i in range(11):w.tick();assert p.selected()==p.BASE
 w.tick();c=p.read('champ.json',{})
 assert p.selected()!=p.BASE and p.digest(p.selected())==c['id']
 assert m.Learner(True).script==m.Learner(False).script==p.selected()
 assert p.env(p.selected())==json.dumps(state['proposal'])
 assert w.decide([0,0])=='reject' and w.decide([1]*11+[0])=='reject'
 assert not w.undo(c,[dict(model=c['id'],map=m.RO,sec=310,frames=[1],win=0)]*2)
 assert w.undo(c,[dict(model=c['id'],map=m.RO,sec=310,frames=[1],win=0)]*3)
 assert p.selected()==p.BASE
 print('simulated promotion, rejection, rollback OK')
