"""Replay the bot's own observations, aligned with verified 4.7 match outcomes."""
from pathlib import Path
import os,sys,subprocess,json,zipfile,re,numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'hour'))
import arena_hour as ar
ARCHIVE=ar.HOUR
ROOT=ar.HOUR=ar.OUT.parent/'brain'
ROOT.mkdir(exist_ok=True)
BASE=ar.OUT/'round2/model.json'
HORIZON=dict(plan=24000,lab=90000,tank=45000,borg=45000)
def save(p,data):
    p.write_text(json.dumps(data,separators=(',',':'),allow_nan=False),encoding='utf8')

def catalog(mp,m):
    assert ar.sha(mp)==m['stats_sha256'], 'mp.wz differs from the neural action catalogue'
    with zipfile.ZipFile(mp) as z:
        w,r=[json.loads(z.read('stats/'+a+'.json')) for a in ('weapons','research')]
    families=sorted(set(v['weaponSubClass'] for v in w.values() if v.get('weaponSubClass')))
    family={k:families.index(v['weaponSubClass']) for k,v in w.items() if v.get('weaponSubClass')}
    affects={}
    parts={}
    for k,v in r.items():
        ids=[a for a in v.get('resultComponents',[]) if a in family]
        effect={family[a] for a in ids}
        for a in v.get('results',[]):
            if a.get('class')=='Weapon' and a.get('filterValue') in families:
                effect.add(families.index(a['filterValue']))
        affects[k]=sorted(effect)
        parts[k]=ids
    c=dict(families=families,family=family,affects=affects,action={})
    for h in ('tank','borg','lab'):
        c['action'][h]={}
        for key in m['heads'][h][1:]:
            v=r.get(key,{})
            ids=parts.get(key,[key] if key in family else [])
            guns=[w[a] for a in ids]
            aff=affects.get(key,[family[key]] if key in family else [])
            a=[float(i in aff) for i in range(len(families))]
            a+=[np.log1p(max([g.get(prop,0) for g in guns] or [0]))/5 for prop in
                ('longRange','damage','firePause','reloadTime','numRounds','radiusDamage','buildPower')]
            a+=[float(key=='Spade1Mk1'),len(ids),v.get('researchPoints',0)/5000,v.get('researchPower',0)/200,
                len(v.get('requiredResearch',[])),len(v.get('resultStructures',[]))]
            a+=[float(any(item.get('class')==what for item in v.get('results',[]))) for what in ['Body','Weapon','Building','Research','Production']]
            c['action'][h][key]=a
    return c

def timeline(row):
    job=Path(row['job'])
    assert row['score']==ar.credit.native_score(job,ar.read(job/'outcome.json'))
    text=(job/'engine.log').read_text(errors='replace')
    table={0:0}
    for match in re.finditer(r'Game State \[gameTime: (\d+)\]\n(?:[^\n]*\n){3}\s*0\s*\|[^|\n]*\|[^|\n]*\|\s*(\d+)\s*\|',text):
        table[int(match[1])]=int(match[2])
    # Textual scoreboard can include a kill omitted by the final extended report.
    end=json.JSONDecoder().raw_decode(text.rsplit('__REPORTextended__',1)[1])[0]['gameTime']
    table={t:min(k,row['score']['kills']) for t,k in table.items() if t<end}
    table[end]=row['score']['kills']
    t,k=zip(*sorted(table.items()))
    assert len(t)>2 and min(np.diff(k))>=0
    return t,k

def extract(rows,c,order,dest):
    manifest=dest/'jobs.json'
    save(manifest,dict(catalog=c,jobs=[r['job'] for r in rows],order=order))
    p=subprocess.run(['node',str(HERE/'replay.cjs'),str(manifest)],capture_output=True,check=True)
    data=[]
    for row,line in zip(rows,p.stdout.splitlines(),strict=True):
        frames=json.loads(line)
        assert frames[0]['alive']==4 and frames[0]['dead']==0
        times=np.array([f['t'] for f in frames])
        assert min(np.diff(times))>0
        kills=np.interp(times,*timeline(row))
        observations=np.array([[f['dead'],f['force'],k] for f,k in zip(frames,kills)])
        assert min(np.diff(observations[:,0]))>=0, row['job']
        for i,f in enumerate(frames):
            actions=f['act']
            if 'plan' in f:actions.append(['plan',f['plan']])
            for h,a in actions:
                j=times.searchsorted(times[i]+HORIZON[h])
                if j==len(frames):continue
                data.append([row['job'],int(times[i]),h,a,f['x'],(observations[j]-observations[i]).tolist()])
    save(dest/'samples.json',data)
    return data

def prepare():
    ar.check()
    dest=ROOT/'archive'
    dest.mkdir(exist_ok=True)
    model=ar.read(BASE)
    c=catalog(Path(os.environ['WZ_MP']),model)
    rows=[]; hold=[]
    for p in sorted(ARCHIVE.glob('*/params.json')):
        if ar.read(p)['traits']['period']!=1500:continue
        group=[ar.read(f) for f in sorted(p.parent.glob('match-*.json'))]
        if len(group)!=5:continue
        assert all(g['package']==ar.read(p)['package'] for g in group)
        rows.extend(group);hold.append(group[-1]['job'])
    assert len(set(r['replay'] for r in rows))==len(rows)==65
    save(dest/'evidence.json',dict(matches=rows,holdout=hold,base=ar.sha(BASE),mp=model['stats_sha256']))
    data=extract(rows,c,model['heads']['order'],dest)
    print(len(data),'decisions',len(rows),'matches',len(hold),'validation')
if __name__=='__main__':prepare()