"""Re-evaluate choices using only information available before each game and verify native evidence."""
from experiment import ROOT,ar,check_source,select,readback,save,digest,utility,integrate,zipfile,json,Path,FIXTURE,PARENT
import statistics
def pretty(plan):
    return ' + '.join(f"{v:.0%} {k.title()}" for k,v in plan['mix'].items())
def audit():
    model=check_source()
    memory=ar.read(ROOT/'memory.json')
    assert memory['parent']==PARENT and memory['fixture']==FIXTURE
    history=memory['history']
    assert len({j['replay'] for j in history})==len(history)
    prior=[]
    full=[];overview=[];checks=0;families=None
    for i,record in enumerate(history):
        label=record['version']
        folder=ROOT/label
        r,=ar.rows(label)
        assert record['score']==r['score'] and record['outcome']==r['outcome'] and record['replay']==r['replay']
        assert record['reward']==utility(r['outcome'],r['score'])
        with zipfile.ZipFile(folder/'bot.wz') as z:
            js=z.read('multiplay/skirmish/rbot3.js').decode()
            assert js==(folder/'rbot3.js').read_text()
        raw,body=js.split(';\n',1); assert body==integrate()
        merged=json.loads(raw.split('=',1)[1])
        meta=merged.pop('strategy')
        assert merged==model and meta['historyHash']==digest(prior)
        families=meta['families']
        pick=select(families,model['brain']['catalog']['families'],prior)
        assert pick['ranked'][0]['plan']==meta['plan']==record['plan']
        assert pick['context']==record['context']
        details=readback(r,meta,model)
        assert details['enemy']==record['enemy'] and details['actual_mix']==record['actual_mix'] and details['adherence']==record['adherence']
        neural=details['neural']
        plan=meta['plan'];mix=record['actual_mix']
        changes=details['completed_changes']
        worst=max(details['reviews'],key=lambda a:sum(abs(a[1][k]-v) for k,v in plan['mix'].items()))
        n=sum(mix.values())
        outcome={-1:'Loss',0:'Draw',1:'Win'}[r['outcome']]
        checks+=neural['feedback']
        overview.append(f"| {i+1} | {pretty(plan)} | {outcome} | {r['seconds']//60}m {r['seconds']%60:02d}s | {r['score']['kills']} | {r['score']['droidsLost']} | {r['score']['structureKills']} |")
        full+=['',f"## Game {i+1}",'',f"Opening target was {pretty(plan)}. The native game recorded {n} armed units produced.",
               '',', '.join(f'{k.title()} {v}' for k,v in sorted(mix.items(),key=lambda p:-p[1]))+'.','',
               f"At {worst[0]/1000:.1f} seconds the largest adjustment was to {pretty({'mix':worst[1]})}.",
               f"Of the decisions that differed from the lower-level neural choice, the engine confirmed completion of {changes.get('tank',0)} vehicle orders, {changes.get('borg',0)} cyborg orders and {changes.get('lab',0)} research projects.",
               f"The controller recorded {details['observed_enemies']} distinct visible armed enemies. Native telemetry showed {neural['different_positions']} units moving and {neural['positive_lastFired']} with a firing timestamp."]
        family=model['brain']['catalog']
        def weapon(key):
            j=family['family'].get(key)
            return family['families'][j] if j is not None else None
        # Inspect choices in the exact same decision, not a hypothetical tech tree.
        off=blocked=0
        targets=plan['mix']
        with (Path(r['job'])/'rbot3.0.log').open() as stream:
            for line in stream:
                if not line.startswith('PRED@'):continue
                decision=json.loads(line[5:])
                if decision[2] not in ('tank','borg'):continue
                k=weapon(decision[5])
                if k is None or k in targets:continue
                off+=1
                blocked+=int(not any(weapon(o[0]) in targets for o in decision[7]))
        full+=['',f"Of {off} accepted armed production orders outside the opening weapon families, {blocked} had no planned family among the legal, affordable choices for that factory. This measures orders, including ones still unfinished when the match ended."]
        if i:
            full+=['',f"If the preceding result alone had been changed to a {'win' if pick['alternative_result']==1 else 'loss'}, with the same combat scores and sightings, the selector would have chosen {pretty(pick['alternative_plan'])}. This is a decision check, not a played game."]
        prior.append(record)
    next_choice=select(families,model['brain']['catalog']['families'],prior)
    save(ROOT/'next-selection.json',next_choice)
    baseline=ar.read(ROOT.parent/'brain/candidate/results.json')
    def ratio(rows):return sum(r['score']['kills'] for r in rows)/max(1,sum(r['score']['droidsLost'] for r in rows))
    header=['# T3 strategic learning test','',
       'Local headless Warzone 2100 4.7.0 against BFC, full T1 bases, RO_1v1Full_FIX. The same T3 neural weights and opponent were used in each match. Each result entered memory before the next plan was selected.','',
       '| Game | Opening mix | Result | Game time | Enemy units destroyed | Own units lost | Enemy buildings destroyed |',
       '|---|---|---|---:|---:|---:|---:|',*overview,'',
       f"The combined kill-to-loss ratio was {ratio(history):.3f}. The same neural parent without this layer recorded {ratio(baseline):.3f} over {len(baseline)} earlier matches. This comparison is descriptive. These are small, unpaired samples on one map with a changing policy.",'',
       f"The verified logs contain {checks:,} delayed forecasts compared with subsequent observations. The current memory recommends {pretty(next_choice['ranked'][0]['plan'])} for a future match. That recommendation has not been played."]
    (ROOT/'report.md').write_text('\n'.join(header+full)+'\n',encoding='utf8')
    print('\n'.join(header))
    return history
if __name__=='__main__':audit()