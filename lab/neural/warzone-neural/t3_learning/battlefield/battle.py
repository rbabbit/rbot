"""One isolated T3 branch. The existing neural parent, opponent and runner stay immutable."""
from pathlib import Path
import sys, os, json, zipfile
from collections import Counter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'strategy'))
import series as base
from series import exp, ar
import bandit
import numpy as np

PREVIOUS = base.ROOT
ROOT = PREVIOUS.parent/'battlefield-500'
base.ROOT = exp.ROOT = exp.verify.ROOT = ar.HOUR = ROOT
old_catalog, old_js = exp.catalog, exp.integrate
old_verify, old_execute = exp.readback, base.execute

def catalog(model):
    c = old_catalog(model)  # checks the exact engine stats hash
    with zipfile.ZipFile(os.environ['WZ_MP']) as z:
        structures, arms, research = [json.loads(z.read('stats/'+k+'.json'))
                                       for k in ('structure','weapons','research')]
    guns = {}
    for key in sorted(model['costs']):
        v = structures[key]
        if v['type'] != 'DEFENSE' or (v['width'], v['breadth']) != (1,1) or not v.get('weapons'):
            continue
        w = arms[v['weapons'][0]]
        if w.get('flags') == 'AirOnly' or not w.get('longRange') or not w.get('damage'):
            continue
        guns[key] = dict(reach=w['longRange']/128, damage=w['damage'],
                         family=w.get('weaponSubClass'), indirect='INDIRECT' in w.get('movement',''))
    keys = {'A0RepairCentre3':'repair','A0HardcreteMk1Wall':'wall','A0HardcreteMk1Gate':'gate'}
    tech = {}
    for name, topic in research.items():
        for item in topic.get('resultStructures',[]):
            if item in keys:
                tech[name] = keys[item]
            elif item in guns:
                tech.setdefault(name, 'gun')
    assert set(keys.values()) <= {v for k,v in tech.items() if k in model['heads']['lab']}
    assert guns and all(structures[k]['width']==structures[k]['breadth']==1 for k in keys)
    c['field'] = dict(guns=guns, tech=tech)
    return c

def integrate():
    s = old_js()
    def inject(needle, replacement):
        nonlocal s
        assert s.count(needle)==1, needle
        s = s.replace(needle, replacement)
    # Replace only the actuator sections. Input, neural scores and native evidence remain.
    a = s.index('    let x=d.x,y=d.y,ok=true,enemy=null;')
    b = s.index('function labs(free)', a)
    s = s[:a]+'    fieldCommand(d,repairs,targets,op);\n}\n'+s[b:]
    a = s.index('function work(idle,all)')
    s = s[:a]+s[s.index('function t3Tick()',a):]
    inject('()=>work(idle,all)', '()=>fieldWork(idle,all)')
    inject('    money=playerPower(me)-queuedPower(me);',
           '    money=playerPower(me)-queuedPower(me);\n    fieldUpdate(units,all,built,fac,refresh);')
    inject('    while(Object.keys(jobs).length){',
           '    const reserved=jobs.build?field.holdback:0;\n    money-=reserved;\n    while(Object.keys(jobs).length){')
    inject('        jobs[key]();','        if(key==="build")money+=reserved;\n        jobs[key]();')
    inject('function secondaryScore(h,i,raw){','function secondaryScore(h,i,raw){\n    raw+=fieldScore(h,H[h][i]);')
    inject('function eventStructureBuilt(s,d){','function eventStructureBuilt(s,d){builtField(s);')
    # Permit decisions on a change of stance even when enemies go out of sight.
    inject('if(refresh||visible.length||d.order===0','if(refresh||field.changed||visible.length||d.order===0')
    return '\n'.join([s]+[(HERE/name).read_text(encoding='utf8') for name in ['field.js','orders.js']])

AXES = ['cover','standoff','budget','assault','flank','repair']
# Matched, reproducible variations of tactics. No terrain positions or build sequences.
rng = np.random.default_rng(49173)
samples = np.column_stack([(rng.permutation(64)+rng.random(64))/64 for _ in AXES])
def profiles(plan, ctx, families, values):
    x = 2*np.asarray(values)-1
    style = np.array(plan['style'])
    mix = np.array([plan['mix'].get(k,0.) for k in families])
    context = np.r_[.4*style, .6*mix, .55*np.array(ctx)]
    interactions = (x[:,:,None]*context).reshape(len(x),-1)
    pairs = x[:,[0,0,1,2,3,3,4]]*x[:,[1,2,5,3,4,5,5]]
    return np.column_stack([np.ones(len(x)),x,.5*pairs,.6*x*x,interactions])/3.

def rank(families, all_families, history):
    weapons = bandit.rank(families, all_families, history)
    known = [r for r in history if 'layout' in r['plan']]
    ctx = weapons['context']
    opts = weapons['ranked']
    # BFC context, force mix and opening style interact with the terrain planner.
    # Previous games without a planner never become fabricated layout observations.
    options = np.concatenate([profiles(o['plan'],ctx,families,samples) for o in opts])
    gram = np.eye(options.shape[1])
    b = np.zeros(options.shape[1])
    if known:
        a = np.concatenate([profiles(r['plan'],r['context'],families,
                          [[r['plan']['layout'][k] for k in AXES]]) for r in known])
        gram += a.T@a
        b += a.T@np.array([r['reward'] for r in known])
    inverse = np.linalg.inv(gram)
    pred = options@(inverse@b)
    sd = np.sqrt(np.maximum(0,((options@inverse)*options).sum(axis=1)))
    total = (pred+.26*sd).reshape(len(opts),-1)+np.array([o['score'] for o in opts])[:,None]
    used = set()
    ranked = []
    for idx in np.argsort(-total.ravel(),kind='stable'):
        i,j = divmod(int(idx),len(samples))
        if j in used:continue
        used.add(j)
        item = dict(opts[i])
        item.update(plan=dict(item['plan'],layout=dict(zip(AXES,samples[j].tolist())),layoutId=j+1),
                    layoutEstimate=float(pred[idx]), layoutUncertainty=float(sd[idx]), combined=float(total[i,j]))
        ranked.append(item)
        if len(ranked)==len(samples):break
    return dict(context=ctx, layoutEvidence=len(known), ranked=ranked)

def readback(r,meta,model):
    audit = old_verify(r,meta,model)
    placed = set()
    complete,roles,stances = Counter(),Counter(),Counter()
    line = None
    with (Path(r['job'])/'rbot3.0.log').open(encoding='utf8') as f:
        for rec in f:
            tag,_,raw=rec.partition('@')
            if tag not in {'PLACE','FORT','LINE','ROLE','STANCE'}:continue
            a=json.loads(raw)
            if tag=='LINE':line=a[1]
            if tag=='PLACE':
                _,_,k,x,y,role,cost=a
                assert cost==model['costs'][k]
                placed.add((x,y,k,role))
            if tag=='FORT':
                _,_,x,y,k,role=a
                assert (x,y,k,role) in placed
                complete[role]+=1
            if tag=='ROLE':roles[a[2]]+=1
            if tag=='STANCE':stances[a[1]]+=1
    assert line and stances and roles, 'Missing tactical evidence'
    audit['battlefield']=dict(line=line, placements=len(placed),completed=dict(complete),
                              roles=dict(roles),stances=dict(stances))
    exp.save(ROOT/r['version']/'audit.json',audit)
    return audit

def execute(num,label,model,meta,ctx):
    row=old_execute(num,label,model,meta,ctx)
    if row['learned']:
        row['battlefield']=ar.read(ROOT/label/'audit.json')['battlefield']
    return row

def install():
    exp.catalog = catalog
    exp.integrate = integrate
    exp.readback = readback
    base.execute = execute
    base.rank = rank
