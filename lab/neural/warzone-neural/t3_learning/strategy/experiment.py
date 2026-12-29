"""One local verified T3 match per iteration. Each child is packaged from the same frozen neural model."""
from pathlib import Path
from collections import Counter
import json,os,sys,zipfile,subprocess,hashlib
from bandit import select,utility
HERE=Path(__file__).resolve().parent
BRAIN=HERE.parent/'brain'
sys.path.insert(0,str(BRAIN))
from data import ar,save
# The arena adds the older learner's same-named module to sys.path.
sys.path.insert(0,str(BRAIN))
import verify
assert Path(verify.__file__).resolve()==BRAIN/'verify.py'
SOURCE=ar.HOUR/'candidate'
ROOT=ar.HOUR=verify.ROOT=SOURCE.parent.parent/'strategy'
ROOT.mkdir(exist_ok=True)
FIXTURE='RO_1v1Full_FIX:T1:full:P0:BFC'
PARENT='238a5fcdf2ebbc2750cc807ae6be704fecea0d427408b11ec6bc0e9b522ee00a'

def check_source():
    ar.check()
    assert ar.sha(SOURCE/'bot.wz')==PARENT
    with zipfile.ZipFile(SOURCE/'bot.wz') as z:
        js=z.read('multiplay/skirmish/rbot3.js').decode()
    assert js=='const T3='+(SOURCE/'model.json').read_text()+';\n'+'\n'.join((BRAIN/f).read_text() for f in ('perception.js','policy.js','native.js'))
    return ar.read(SOURCE/'model.json')

def catalog(model):
    mp=Path(os.environ['WZ_MP'])
    assert ar.sha(mp)==model['stats_sha256']
    with zipfile.ZipFile(mp) as z:
        topics,bodies,drives=[json.loads(z.read('stats/'+s+'.json')) for s in ['research','body','propulsion']]
    c=model['brain']['catalog']
    # Use only starting options observed in both verified T3 games, never a hand-picked weapon list.
    choices=[]
    for row in SOURCE.glob('match-*.json'):
        r=ar.read(row)
        assert r['package']==PARENT
        job=Path(r['job'])
        assert ar.sha(job/'match.wzrp')==r['replay']
        with (job/'rbot3.0.log').open() as f:
            first=next(json.loads(l[5:]) for l in f if l.startswith('PRED@') and '"tank"' in l)
        assert first[0]<2000
        choices.append({p[0] for p in first[7] if p[0] in c['family']})
    assert len(choices)>=2
    initial=set.intersection(*choices)
    families=sorted({c['families'][c['family'][k]] for k in initial})
    tech={k:{} for k in topics}
    # Supply diminishing preference to the prerequisites of a related upgrade.
    def link(k,f,v):
        if k not in tech or tech[k].get(f,0)>=v or v<.15:return
        tech[k][f]=v
        for parent in topics[k].get('requiredResearch',[]):link(parent,f,v*.6)
    for k,ids in c['affects'].items():
        for i in ids:link(k,c['families'][i],1.)
        for item in topics[k].get('results',[]):
            if item['class']=='Body':tech[k]['armour']=1
            if item['class']=='Building':tech[k]['industry']=1
    def normalized(values):
        lo=min(values.values());hi=max(values.values())
        return {k:2*(v-lo)/max(1,hi-lo)-1 for k,v in values.items()}
    hull=normalized({k:bodies[k].get('hitpoints',0) for k in model['heads']['body']})
    speed=normalized({k:drives[k].get('speed',0) for k in model['heads']['drive']})
    return dict(families=families,initial=sorted(initial),tech=tech,hull=hull,speed=speed)

def integrate():
    policy=(BRAIN/'policy.js').read_text()
    engine=(BRAIN/'native.js').read_text()
    def patch(s,a,b):
        assert s.count(a)==1,a
        return s.replace(a,b)
    policy=patch(policy,'return {h,winner:bestBy("score"),before,options};','return strategicChoice({h,winner:bestBy("score"),before,options});')
    policy=patch(policy,'    agenda.push(item);','    agenda.push(item);\n    logStrategy(decision,id);')
    policy=patch(policy,'const raw=dot(P["heads."+h+".weight"][i],cache,P["heads."+h+".bias"][i]);',
        'const raw=secondaryScore(h,i,dot(P["heads."+h+".weight"][i],cache,P["heads."+h+".bias"][i]));')
    engine=patch(engine,'    observe(contacts);','    observe(contacts);\n    scanBattle(units,e);')
    engine=patch(engine,'=>plants(free,','=>plants(orderPlants(free),')
    engine=patch(engine,'    setTimer("t3Tick",1500);','    log("OPEN",[macro.plan,macro.iteration,macro.historyHash]);\n    setTimer("t3Tick",1500);')
    return '\n'.join([(BRAIN/'perception.js').read_text(),policy,engine,(HERE/'planner.js').read_text()])

def digest(history):
    return hashlib.sha256(json.dumps(history,sort_keys=True,allow_nan=False).encode()).hexdigest()

def package(model,catalog,history,label,choice=None,iteration=None):
    target=ROOT/label
    target.mkdir(exist_ok=True)
    if choice is None:choice=select(catalog['families'],model['brain']['catalog']['families'],history)
    plan=choice['ranked'][choice.get('index',0)]['plan']
    meta=dict(**catalog,plan=plan,iteration=iteration or len(history)+1,historyHash=digest(history))
    choice.update(parent=PARENT,fixture=FIXTURE,historyHash=meta['historyHash'])
    code='const T3='+json.dumps(dict(**model,strategy=meta),separators=(',',':'),allow_nan=False)+';\n'+integrate()
    if (target/'bot.wz').exists():
        with zipfile.ZipFile(target/'bot.wz') as z:assert z.read('multiplay/skirmish/rbot3.js')==code.encode()
        assert ar.read(target/'selection.json')==choice
    else:
        save(target/'selection.json',choice)
        (target/'rbot3.js').write_bytes(code.encode())
        subprocess.run(['node','--check',str(target/'rbot3.js')],check=True)
        with zipfile.ZipFile(target/'bot.wz','x',zipfile.ZIP_DEFLATED) as z:
            z.writestr('multiplay/skirmish/rbot3.js',code)
            z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'t3-bot Strategy '+label,'js':'rbot3.js'}}))
    return meta

def readback(r,meta,model):
    result=verify.verify(r)
    c=model['brain']['catalog']
    seen={};weapons=Counter();changes=Counter();made=Counter();selected=Counter();openings=[]
    pending={};ordered={};reviews=[];completed_tech=[];fired=set()
    for line in (Path(r['job'])/'rbot3.0.log').read_text().splitlines():
        tag,_,s=line.partition('@')
        if tag not in ('OPEN','FRAME','MACRO','UNIT','TECH','REVIEW','DO'):continue
        a=json.loads(s)
        if tag=='OPEN':openings.append(a)
        if tag=='FRAME':
            for e in a[2]:
                if e[3] in c['family']:seen[e[0]]=c['family'][e[3]]
        if tag=='REVIEW':reviews.append(a)
        if tag=='DO' and len(a[2])==8 and a[2][-1]:fired.add(a[0])
        if tag=='MACRO':
            t,seq,h,obj,base,key=a
            if base!=key:changes[h]+=1
            if h=='lab':pending[key]=a
            if h in ('tank','borg'):ordered[obj]=a
        if tag=='TECH':
            if a[1] in pending:
                t,seq,h,obj,base,key=pending.pop(a[1])
                if base!=key:made[h]+=1
                completed_tech.append(a[1])
                for fam in meta['plan']['mix']:
                    if meta['tech'][key].get(fam,0)>=1:selected[fam]+=1
        if tag=='UNIT':
            t,uid,fac,w=a
            if w not in c['family']:continue
            weapons[c['families'][c['family'][w]]]+=1
            if fac in ordered:
                start,seq,h,obj,base,key=ordered.pop(fac)
                if w==key and key!=base:made[h]+=1
    assert openings==[[meta['plan'],meta['iteration'],meta['historyHash']]]
    assert reviews and weapons and completed_tech and fired and len(seen)
    total=sum(weapons.values())
    match=sum(min(q,weapons[k]/total) for k,q in meta['plan']['mix'].items())
    enemy=[list(seen.values()).count(i)/len(seen) for i in range(len(c['families']))]
    details=dict(neural=result,actual_mix=dict(weapons),observed_enemies=len(seen),enemy=enemy,
         changed=dict(changes),completed_changes=dict(made),completed_family_tech=dict(selected),
         completed_topics=completed_tech,reviews=reviews,adherence=match)
    save(ROOT/r['version']/'audit.json',details)
    return details

def play_one():
    model=check_source()
    config=catalog(model)
    store=ROOT/'memory.json'
    prior=ar.read(store) if store.exists() else dict(parent=PARENT,fixture=FIXTURE,history=[])
    assert prior['fixture']==FIXTURE and prior['parent']==PARENT
    history=prior['history']
    label='game%02d'%(len(history)+1)
    meta=package(model,config,history,label)
    print(label,'selected',meta['plan'],flush=True)
    if not ar.rows(label):
        assert not list((ROOT/label).glob('running-*'))
        ar.games([(label,label)])
    r,=ar.rows(label)
    assert r['replay'] not in {p['replay'] for p in history}
    details=readback(r,meta,model)
    pick=ar.read(ROOT/label/'selection.json')
    history.append(dict(plan=meta['plan'],context=pick['context'],enemy=details['enemy'],adherence=details['adherence'],
        outcome=r['outcome'],score=r['score'],reward=utility(r['outcome'],r['score']),package=r['package'],replay=r['replay'],
        version=label,job=r['job'],seconds=r['seconds'],actual_mix=details['actual_mix']))
    assert not store.exists() or digest(ar.read(store)['history'])==meta['historyHash']
    save(ROOT/'memory.tmp',prior)
    (ROOT/'memory.tmp').replace(store)
    print(label,'observed',details['actual_mix'],details['completed_changes'],flush=True)

if __name__=='__main__':
    if sys.argv[1]=='preview':
        m=check_source()
        print(package(m,catalog(m),[],'game01')['plan'])
    else:
        for _ in range(int(sys.argv[1])):play_one()