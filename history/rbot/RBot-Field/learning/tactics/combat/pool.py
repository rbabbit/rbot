from coach import *
def checkpoint(folder):
 rows=[read(p) for p in Path(folder).glob('*.json')]
 for o in sorted(set(r['opp'] for r in rows)):
  rr=sorted([r for r in rows if r['opp']==o],key=lambda r:r['id'])
  print(o,len(rr),sum(r['win'] for r in rr),[(r['id'],round(r['reward'],2)) for r in rr])
 if not rows:print('no complete games yet')
if __name__=='__main__':
 for f in sys.argv[1:]:
  print(f);checkpoint(f)
