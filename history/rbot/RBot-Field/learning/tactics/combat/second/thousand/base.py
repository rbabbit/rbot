from coach import *
champ=read('evalB.weights.json')
assert render(champ)==Path('evalB.js').read_text()
assert hashlib.sha256(render(champ).encode()).hexdigest()=='b60bc1439394f34629c943571b2f38ba04b00255da093112e0c7e504ef7bd26e'
opps=['bfc_trainer','volley','flame','gap','air','turtle','classic','bfc_trainer','volley','bfc_trainer']*5
def test(folder,net):
 return batch(folder,[(i,opps[i//2],1100000+i,net) for i in range(100)])
if __name__=='__main__':
 print(cfg,flush=True)
 print(sum(r['win'] for r in test('baseline',champ)))
