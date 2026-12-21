"""Local-only post-match entry point for one completed server log at a time."""
from experience import *
from cycle import cycle
def process(log,script,seed=None):
 if Path(script).read_text()!=render(json.JSONDecoder().raw_decode(Path(script).read_text().split('const net=',1)[1])[0]):
  raise ValueError('use the exact Combat script that played the match')
 root=Path('simulated-vps')
 root.mkdir(exist_ok=True)
 db=root/'records.db'
 added=ingest(log,script,db)
 transfer(db,'inbox')
 if not added:return 'duplicate or incomplete game'
 if seed is None:return 'recorded'
 prefix='run'+digest(Path(log).read_bytes())[:16]
 return cycle(prefix,int(seed))
if __name__=='__main__':print(process(*sys.argv[1:]))
