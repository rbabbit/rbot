"""Recheck a local BFC match comparison and produce grounded match evidence."""
import argparse, csv, hashlib, json, re, zipfile
from collections import Counter
from pathlib import Path
import torch
import bfc_fit, bfc_train, compare, multiplayer, train_combined as agent, version_manager as vm

def check_source(archive,game_data,bot):
    with zipfile.ZipFile(archive) as z,zipfile.ZipFile(game_data/'mp.wz') as mp:
        prefix=z.namelist()[0].split('/')[0]+'/'
        def read(name):return z.read(prefix+name).decode('utf-8-sig')
        master=read('src/quickjs_backend.cpp')
        calls=set(re.findall(r'(?<![.])\b(\w+)\(',bot))
        registered=set(re.findall(r'(?:JS_REGISTER_FUNC2?\(|QJS_CFUNC_DEF\(")(\w+)',master))
        topics=set(re.findall(r'"(R-[^"]+)"',bot))
        ids={}
        for table in ['research','body','weapons','construction','structure','propulsion']:
            key='stats/'+table+'.json'
            a,b=json.loads(read('data/mp/'+key)),json.loads(mp.read(key))
            keys=topics if table=='research' else {k for k in a.keys()|b.keys() if '"'+k+'"' in bot}
            for k in keys:
                if a[k]!=b[k]:raise ValueError('Component changed '+k)
            ids[table]=sorted(keys)
        return dict(master=z.comment.decode(),archiveHash=hashlib.sha256(archive.read_bytes()).hexdigest(),
                    matchedApiNames=sorted(calls&registered),matchedData=ids)

def inspect(entry,r,model):
    job=Path(r['job'])
    game=bfc_fit.checked_game(entry,r)
    rows=game['rows']
    multiplayer.validate(rows,agent)
    with torch.no_grad():
        scores=model.policy.evaluate_actions(torch.tensor([x['obs'] for x in rows]),
                                             torch.tensor([x['action'] for x in rows]))[1]
        if not torch.allclose(scores,torch.tensor([x['logp'] for x in rows]),atol=1e-5):
            raise ValueError('Recorded choices differ from package')
    raw=(job/'engine.log').read_text(errors='replace')
    report=json.JSONDecoder().raw_decode(raw.rsplit('__REPORTextended__',1)[1])[0]
    lines=raw.splitlines()
    def get(k):
        return [json.loads(l.split('@',1)[1]) for l in lines if l.startswith('LAB_'+k+'@')]
    hv=next((e['time'] for e in report['researchComplete'] if e['position']==0 and e['name']=='R-Wpn-Cannon4AMk1'),None)
    late=sum(1 for x in get('PRODUCE') if hv and x[2]=='Cannon1Mk1' and x[5]>hv)
    acks=get('ACK')
    if len(acks)!=len(rows):raise ValueError('Missing actions')
    launches=[x['eligible'] for x,row in zip(acks,rows) if x['pushing'] and row['routeSeq']==x['seq']]
    if late or any(x<63 for x in launches):raise ValueError('Upgrade or group size regression')
    if report['playerData'][1]['ai']['scriptName']!='bfc_trainer.js':raise ValueError('Wrong opponent')
    data=report['game']
    return dict(version=entry['name'],job=job.name,sha256=r['sha256'],outcome=r['outcome'],
                seconds=r['seconds'],engine=data['version'],map=data['mapHash'],
                **game['native'],hvResearchMs=hv,lateLightOrders=late,
                launches=len(launches),smallestLaunch=min(launches,default=None),
                repairOrders=sum(o['kind']==14 for o in get('ORDER')),
                resourceOrders=len(get('RESOURCE')),**r['combat'])

def main(path,archive,data):
    torch.set_num_threads(1)
    state=multiplayer.read(path/'practice.json')
    results=state['results']
    if len(results)!=16 or len({r['job'] for r in results})!=16:raise ValueError('Incomplete trial')
    summary={}
    logs=[]
    scripts=[]
    for side in ['control','candidate']:
        entry=state[side]
        model=compare.verified(entry)
        bot=(vm.STORE/entry['id']/'rbot3.js').read_text()
        scripts.append(re.sub('const neuralLayers = .*','',bot))
        checked=[inspect(entry,r,model) for r in results if r['side']==side]
        if len(checked)!=8:raise ValueError('Unbalanced comparison')
        logs.extend(checked)
        summary[side]=dict(version=entry['name'],outcomes=Counter(r['outcome'] for r in checked),
            **{k:sum(r.get(k,0) for r in checked) for k in ['kills','droidsLost','structureKills','structuresLost',
               'attackRequests','firingSamples','lateLightOrders','hvCompleted','resourceOrders','repairOrders','launches']})
    if scripts[0]!=scripts[1] or len({r['map'] for r in logs})!=1:raise ValueError('Mixed fixture')
    summary['qualifies']=bfc_train.qualifies(results)
    summary['retained']=state['retained']['name']
    print(json.dumps(summary,indent=2))
    summary.update(check_source(archive,data,bot))
    (path/'summary.json').write_text(json.dumps(summary,indent=2))
    with (path/'matches.csv').open('w',newline='') as fh:
        w=csv.DictWriter(fh,list(dict.fromkeys(k for x in logs for k in x)))
        w.writeheader()
        w.writerows(logs)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('comparison',type=Path)
    parser.add_argument('--archive',type=Path,default=Path.home()/'Downloads/warzone2100-master.zip')
    parser.add_argument('--data',type=Path,default=Path('//wsl.localhost/Ubuntu-24.04/home/punkech/tmp.wy37k6CV7e/data'))
    args=parser.parse_args()
    main(args.comparison,args.archive,args.data)
