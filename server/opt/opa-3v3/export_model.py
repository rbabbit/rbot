from mp_learning import *
def export(db=DB):
 if not db.exists():return {'status':'waiting for first completed match'}
 with sqlite3.connect('file:'+str(db)+'?mode=ro',uri=True) as c:
  row=c.execute('SELECT data FROM models WHERE k=?',(RO+':'+CHAMP,)).fetchone()
  if not row:return {'status':'no RO matches'}
  state=json.loads(row[0])
  return dict(champion=CHAMP,games=state['n'],proposal=state.get('proposal'),status='candidate available' if 'proposal' in state else 'no active combat sample yet')
if __name__=='__main__':print(json.dumps(export()))
