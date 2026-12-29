"""t3-bot experiment. Only bootstrap reads the archived controller's orders."""
from pathlib import Path
import io, json, zipfile, hashlib, collections, sys
import torch
from torch import nn
from torch.nn import functional as F

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT.parent/'t3-bot'/'learning'
OUT.mkdir(exist_ok=True, parents=True)
sys.path.insert(0, str(ROOT))
torch.set_num_threads(1)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def catalog(mp):
    with zipfile.ZipFile(mp) as z:
        def stats(name):
            return json.loads(z.read('stats/'+name+'.json'))
        bodies = {k:['LIGHT','MEDIUM','HEAVY'].index(v['size']) for k,v in stats('body').items() if v.get('designable') and v['weaponSlots']==1}
        weapons = [k for k,v in stats('weapons').items() if v.get('designable') and not v.get('numAttackRuns') and v.get('flags')!='AirOnly']
        borgs = {v['weapons'][0]:v['body'] for v in stats('templates').values() if v['type'] in ('CYBORG','CYBORG_SUPER') and v.get('weapons')}
        sites = {k:v.get('buildPower',0) for k,v in stats('structure').items() if v['type'] in ('DEFENSE','FORTRESS','GATE','WALL','FACTORY','RESEARCH','CYBORG FACTORY','POWER GENERATOR','RESOURCE EXTRACTOR','REPAIR FACILITY','HQ')}
        heads = dict(order=['keep','stop','move','scout','attack','rtr'],
                     lab=['wait',*stats('research')], tank=['wait','Spade1Mk1',*weapons],
                     borg=['wait',*borgs], body=list(bodies), drive=['HalfTrack','hover01','tracked01','wheeled01'],
                     build=['wait','repair','assist',*sites], x=list(range(37)), y=list(range(150)),
                     bx=list(range(37)), by=list(range(150)), target=list(range(8)))
    return dict(heads=heads, sizes=bodies, borgs=borgs, costs=sites, stats_sha256=sha(mp))

class Net(nn.Module):
    def __init__(self, spec):
        super().__init__()
        self.spec=spec
        self.encoder=nn.Linear(spec.get("inputs",31),32)
        self.heads=nn.ModuleDict({k:nn.Linear(32,len(v)) for k,v in spec['heads'].items()})

    def forward(self, x, h):
        return self.heads[h](torch.tanh(self.encoder(x)))

    def save(self, dest):
        dest.mkdir(parents=True,exist_ok=False)
        data=dict(self.spec,params={k:v.detach().tolist() for k,v in self.state_dict().items()})
        raw=json.dumps(data,separators=(',',':'),allow_nan=False)
        (dest/'model.json').write_text(raw)
        code='agent.js' if self.encoder.in_features==33 else 'seed.js'
        js='const T3='+raw+';\n'+(HERE/code).read_text(encoding='utf8')
        with zipfile.ZipFile(dest/'t3-learn.wz','w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('multiplay/skirmish/rbot3.js',js)
            z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'t3-bot (learning)','js':'rbot3.js'}}))

    @classmethod
    def load(cls, dest):
        data=json.loads((dest/'model.json').read_text())
        weights=data.pop('params')
        model=cls(data)
        model.load_state_dict({k:torch.tensor(v) for k,v in weights.items()})
        return model

def obs(f):
    return [f['time']/1800000,min(3,f['power']/3000),f['queued']/3000,f['units']/150,f['trucks']/30,
            f['cyborgs']/150,f['health']/100,f['x']/37,f['y']/150,f['moving'],f['spread']/50,
            f['enemies']/100,f['ex']/37,f['ey']/150,f['visibleBuildings']/60,f['buildings']/120,
            f['labs']/5,f['idle']/5,f['factories']/5,f['camps']/5,f['extra'][6],f['extra'][7],
            f['home'][0]/37,f['home'][1]/150,f['goal'][0]/37,f['goal'][1]/150]

def examples(jobs, spec):
    examples=collections.defaultdict(list)
    for job in jobs:
        if sha(job/'bot.wz')!='83675ed01cbe7e9b8e4483dacc6f0daed3df640c3bfe669b9fbfc1bc23222778':
            raise ValueError('Unexpected teacher')
        frames={}
        for line in (job/'rbot3.0.log').read_text().splitlines():
            if 'WZMP1@' in line:
                f=json.loads(line.split('WZMP1@')[1])['frame']
                assert (f['width'],f['height'])==(37,150)
                frames[f['seq']]=obs(f)
        for line in (job/'engine.log').read_text(errors='replace').splitlines():
            tag,sep,raw=line.partition('@')
            if tag not in ('LAB_ORDER','LAB_PRODUCE','LAB_RESEARCH','LAB_BUILD','LAB_REPAIR') or not sep: continue
            a=json.loads(raw)
            seq=a['seq'] if tag=='LAB_ORDER' else a[0]
            if seq not in frames: continue
            local=[0.]*5
            def add(h,value):
                examples[h].append((frames[seq]+local,spec['heads'][h].index(value)))
            if tag=='LAB_ORDER':
                local=[a['from'][0]/37,a['from'][1]/150,0.,(a['range'] or 0)/2048,0.]
                op={2:'move',28:'scout',3:'attack',14:'rtr'}[a['kind']]
                add('order',op)
                if op in ('move','scout'):
                    add('x',a['target'][0])
                    add('y',a['target'][1])
            elif tag=='LAB_PRODUCE': add('borg' if a[1]=='cyborg' else 'tank',a[2])
            elif tag=='LAB_RESEARCH': add('lab',a[1])
            elif tag=='LAB_REPAIR': add('build','repair')
            elif tag=='LAB_BUILD':
                add('build',a[1])
                add('bx',a[2])
                add('by',a[3])
    return {h:(torch.tensor(x,dtype=torch.float),torch.tensor(y)) for h,rows in examples.items() for x,y in [zip(*rows)]}

def bootstrap(mp):
    torch.manual_seed(31415)
    model=Net(catalog(mp))
    trace=ROOT.parent/'wz-bfc-fix/comparison/practice.json'
    jobs=[Path(r['job']) for r in json.loads(trace.read_text())['results'] if r['side']=='control']
    assert len(set(jobs))==8
    train=examples(jobs[:6],model.spec)
    test=examples(jobs[6:],model.spec)
    def metrics():
        with torch.no_grad():
            return {h:round(F.cross_entropy(model(x,h),y).item(),4) for h,(x,y) in test.items()}
    report=dict(jobs=[str(j) for j in jobs[:6]],held_out=[str(j) for j in jobs[6:]],
                labels={h:len(y) for h,(x,y) in train.items()},before=metrics())
    opt=torch.optim.Adam(model.parameters(),lr=.017)
    for _ in range(420):
        loss=0.
        for h,(x,y) in train.items():
            idx=torch.randint(len(y),(160,))
            loss=loss+F.cross_entropy(model(x[idx],h),y[idx],label_smoothing=.045)
        opt.zero_grad()
        loss.backward()
        opt.step()
    report['after']=metrics()
    dest=OUT/'seed'
    model.save(dest)
    (dest/'imitation.json').write_text(json.dumps(report,indent=2))
    print(report['labels'],report['before'],report['after'])

if __name__=='__main__':
    bootstrap(Path(sys.argv[1]))
