"""Native verification for the custom replay opponent. Distinguish intent, movement and contact."""
from t6_learning import *
from native import game,FIX,check
from timing_train import replay_info,check_logic
import shutil,tempfile
from collections import defaultdict
def events(file,kinds):
    a=defaultdict(list)
    with file.open(encoding='utf8') as lines:
        for line in lines:
            key,_,val=line.partition('@')
            if key in kinds:a[key].append(json.loads(val))
    return a
def production(records):
    built={}
    for t,unit,kind,body,prop,weapon,factory in records:
        assert (kind,body,prop,weapon) in ((1,'CyborgLightBody','CyborgLegs','CyborgFlamer01'),
                                           (0,'Body5REC','HalfTrack','Cannon1Mk1'))
        assert unit not in built,('duplicate completion',unit)
        built[unit]=(t,weapon)
    return built,Counter(weapon for t,weapon in built.values())

def verify(row,state,folder,seed,opphash):
    job=Path(row['job'])
    log=(job/'engine.log').read_text(errors='replace')
    data=json.JSONDecoder().raw_decode(log.rsplit('__REPORTextended__',1)[1])[0]
    g=data['game'];a,b=data['playerData'][:2];meta=replay_info(job)
    assert 'Version: 4.7.0' in log and not g['cheated']
    assert g['gameLimit']==5400000 and g['multiTechLevel']==1 and g['baseType']==2 and g['mapName']=='RO_1v1Full_FIX'
    assert meta['game']['hash']==sha(FIX/'maps/2c-RO_1v1Full_FIX.wz') and meta['game']['gameTimeLimitMinutes']==90
    assert meta['game']['power']==2 and [v['position'] for v in meta['netplay.players'][:2]]==[a['position'],b['position']]==[0,1]
    assert a['ai']['scriptName']=='t4.js' and b['ai']==dict(scriptName='SelfPlay.js',difficulty=2)
    assert (a['kills'],a['droidsLost'],a['structureKills'],a['structuresLost'])==(row['kills'],row['lost'],row['structures'],row['structures_lost'])
    assert row['opponent_js']==opphash==sha(job/'opponent.js') and row['bot']==sha(job/'bot.wz')
    ev=events(job/'t4.0.log',set('TIMING T5P T5U SCOUT SCOUT_MOVE SCOUT_BACK SCOUT_NEAR SCOUT_END CONTACT T4 MUSTER CREW LINE RELEASE DESIGN LAB BUILT FINISHED TASK RTB SITE TACTIC REGROUP'.split()))
    other=events(job/'opponent.1.log',set('SBUILT SORDER SRETRY SSTATE SMOVE STECH SLAB SSITE SEXTEND SPUSH SREGROUP SADVANCE'.split()))
    assert ev['T4'] and other['SSTATE'] and ev['CONTACT']
    assert all(y[0]-x[0]==500 for x,y in zip(ev['T4'],ev['T4'][1:]))
    built,counts=production(other['SBUILT'])
    assert counts['CyborgFlamer01'] and counts['Cannon1Mk1'],('opponent production',counts)
    if row['seconds']>=200:
        assert other['STECH'] and len(other['SBUILT'])>=20,'opponent production stalled'
    # The opponent's move and attack paths, including post-recording orders, are
    # gated by actual deployment. Losses after crossing do not invalidate a wave.
    pushes=[]
    for t,num,x,y,available,participants in other['SPUSH']:
        assert num==len(pushes)+1 and available>=len(participants)>=120
        assert len(set(r[0] for r in participants))==len(participants)
        assert all(built[i][0]<=t and built[i][1]==w and 75<=py<=113 for i,px,py,w in participants)
        assert any(v[0]==t and v[-1]>=120 for v in other['SMOVE'])
        counts_at_launch=Counter(v[3] for v in participants)
        pushes.append(dict(time=t//1000,size=len(participants),tanks=counts_at_launch['Cannon1Mk1'],
            borgs=counts_at_launch['CyborgFlamer01'],
            advanced=max((v[2] for v in other['SADVANCE'] if v[1]==num),default=0),
            crossed=max((v[3] for v in other['SADVANCE'] if v[1]==num),default=0)))
    for command in other['SMOVE']+other['SEXTEND']:
        assert other['SPUSH'] and command[0]>=other['SPUSH'][0][0]
        assert sum(t[0]<=command[0] for t in other['SPUSH'])>sum(t[0]<=command[0] for t in other['SREGROUP'])
    last={}
    for t,kind,seqno,factory,scheduled in other['SORDER']:
        assert t-last.get(factory,-10000)>=3000,('duplicate factory order',factory,t)
        last[factory]=t
    if not pushes:
        assert not other['SMOVE'] and not other['SEXTEND']
    release=ev['RELEASE'][0] if ev['RELEASE'] else None
    assert all(release and d[0]>=release[0] for d in ev['DESIGN']+ev['T5P'])
    muster=ev['MUSTER'] and ev['MUSTER'][0][1]==15
    service=ev['CREW'] and len(ev['CREW'][0][1])==4
    seq=ev['TIMING']
    if seq:verify_sequence(arrays(state['timing']['net']),seed,seq)
    choices=valid(state['extra'],ev['T5P'],ev['T5U'],seed)
    scouts={(v[0],v[1]) for v in ev['SCOUT']}
    assert all((v[-1],v[1]) in scouts for v in ev['SCOUT_MOVE'])
    assert all((v[3][1]-v[3][3])**2+(v[3][2]-v[3][4])**2>=4 for v in ev['T5U'] if v[2]=='scout')
    uses=Counter(z[0] for z in choices)
    flags=[]
    if not pushes:flags.append("south never assembled 120")
    elif not pushes[0]["crossed"]:flags.append("south did not cross midfield")
    if not (muster and service and release and release[2]):flags.append('incomplete opening')
    if not ev['SCOUT_MOVE']:flags.append('no scout movement')
    if not seq:flags.append('no timing decisions')
    row.update(seed=meta['randSeed'],reward=outcome_reward(row),timingSeed=seed_for(seed),opening=release,
      actionCounts=dict(Counter(v[6] for v in seq)),firstAttack=next((d[0]//1000 for d in seq if d[6]=='attack'),None),
      scoutOrders=len(scouts),moved=len(ev['SCOUT_MOVE']),near=len(ev['SCOUT_NEAR']),returns=len(ev['SCOUT_BACK']),
      home=sum(v[2]=='home' for v in ev['SCOUT_END']),firstContact=next((v[0]//1000 for v in ev['CONTACT'] if v[2][0]>0),None),
      completed=dict(Counter(w for v in ev['BUILT'] for w in v[3])),tech=[v[1] for v in ev['FINISHED']],
      south=dict(pushes=pushes,productionRetries=len(other['SRETRY']),completed=dict(counts),tech=[v[1] for v in other['STECH']],movements=sum(v[-1] for v in other['SMOVE']),
        extensions=len(other['SEXTEND']),sites=len(other['SSITE'])),receipts=dict(uses),flags=flags,
      accepted={k:len(ev[k]) for k in ('DESIGN','LAB','TASK','RTB','SITE')},
      movementChoices={k:[sum(z[0]==k and z[1]==i for z in choices) for i in range(3)] for k in ('scout','support')})
    ev.pop('T4')
    save(folder/'decisions.json',dict(t6=ev,south=other))
    return row,seq,choices
def flight(i,state,event,partner_path,opphash,recovery=None):
    folder=OUT/f'game{i:02d}'
    assert not folder.exists()
    seed=(860000 if i<=16 else 980000)+i
    code=compile6(state,seed)
    bot=pack5(folder,code,'T6')
    save(folder/'plan.json',dict(phase='train' if i<=16 else 'eval',label='T6',seedKey=seed,through=(i-1)//8*8))
    old=recovery/f'game{i:02d}' if recovery else None
    if old and old.exists():
        row=read(old/'native.json')
        assert row['idx']==i and row['bot']==sha(bot)==sha(old/'T6.wz')
        assert read(old/'plan.json')==read(folder/'plan.json')
        assert row['opponent_js']==opphash and row['opponent']==str(partner_path)
        assert sha(Path(row['job'])/'match.wzrp')==row['replay']
        for name in ('launch.json','native.json'):
            shutil.copyfile(old/name,folder/name)
        print('Revalidating saved game',i,flush=True)
    else:
        row=game(OUT,i,bot,str(partner_path),entrypoint='t4.js',on_event=event)
    assert sha(bot)==row['bot'] and zipfile.ZipFile(bot).read(ENTRY).decode()==code
    row.update(read(folder/'plan.json'))
    replay=OUT/'replays'/f'{i}.wzrp'
    shutil.copyfile(Path(row['job'])/'match.wzrp',replay)
    assert sha(replay)==row['replay']
    result=verify(row,state,folder,seed,opphash)
    save(folder/'verified.json',row)
    return result
