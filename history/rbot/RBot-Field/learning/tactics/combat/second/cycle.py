"""Run locally once per new inbox snapshot. Never publishes to a remote host."""
from experience import *
from evolve import evaluate
def cycle(prefix,seed):
 root=Path('simulated-vps')
 code=(root/'active.js').read_text() if (root/'active.js').exists() else Path('evalB.js').read_text()
 net=json.JSONDecoder().raw_decode(code.split('const net=',1)[1])[0]
 assert code==render(net)
 candidate=update('inbox',net,prefix+'.proposal.json')
 if candidate==net:return 'no update'
 # Make a frozen sparring copy and keep output labels separate.
 Path('incumbent.js').write_text(code.replace('debug("XP ','debug("OPPXP ').replace('debug("LEARN ','debug("OPPLEARN ').replace('debug("RBUNIT ','debug("OPPUNIT '))
 trials=evaluate(prefix+'_trial',candidate,seed,2,['incumbent','volley'])
 if sum(r['win'] for r in trials)<3:return 'rejected in sparring'
 evaluate(prefix+'_suite',candidate,seed+100)
 return 'staged locally' if promote(root,prefix+'_suite') else 'rejected in suite'
if __name__=='__main__':
 prefix,seed=sys.argv[1:]
 if not prefix.isalnum() or Path(prefix+'.proposal.json').exists():raise ValueError('use a fresh alphanumeric run name')
 print(cycle(prefix,int(seed)),flush=True)
