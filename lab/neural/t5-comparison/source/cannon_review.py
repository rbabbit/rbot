"""Read the archived first cannon match with its original, pre-repair JS."""
from cannon import *

def review():
    OUT=PREVIOUS
    base=baseline()
    row=read(OUT/'game01/native.json')
    bot=OUT/'T3-Generation-2-Cannon.wz'
    assert sha(bot)==row['bot']
    with zipfile.ZipFile(bot) as z:
        js=z.read('multiplay/skirmish/rbot3.js').decode()
        assert (OUT/'rbot3.js').read_bytes()==js.encode() and js.splitlines()[0]==base.splitlines()[0]
    row['audit']=audit(row)
    summary=verify_native(row,True)
    job=Path(row['job'])
    log=job/'rbot3.0.log'
    events=load_frames(log,'BUILT')
    complete=load_frames(log,'FINISHED')
    counts=Counter((d[3][0] if d[3] else 'utility') for d in events)
    tanks=sum(counts[k] for k in TANK)
    borgs=sum(counts[k] for k in BORG)
    techs=[s for s in complete if s[1].startswith(('R-Wpn-Cannon','R-Cyborg-Hvywpn-Mcannon','R-Cyborg-Hvywpn-HPV','R-Cyborg-Hvywpn-Acannon'))]
    print('Builds',len(events),row['built'],counts,'research',len(complete),len(techs),flush=True)
    assert tanks and len(events)==len({d[1] for d in events})
    assert all(counts[k]<=summary['productionOrders'].get(k,0) for k in TANK+BORG)
    assert not any(k.startswith(('Rocket-','Missile-','Cyb-Hvywpn-TK')) for k in counts)
    first=next(s for s in events if s[3] and s[3][0] in TANK)
    # The stock advanced base already grants Light Cannon before the first tick.
    with zipfile.ZipFile(MP) as z:
        d=json.loads(z.read('stats/research.json'))
        timing=z.read('multiplay/script/functions/camTechEnabler.js').decode()
        rules=z.read('multiplay/script/rules/variables.js').decode()
        assert 'timeAdvancedBaseTech = 6.4*60' in rules
        assert '"R-Wpn-Cannon1Mk1": 176,' in timing
    assert techs and len(events)==row['built']
    granted={'R-Wpn-Cannon1Mk1':0,**{k:t for t,k in complete}}
    unlocked={w:time for k,time in granted.items() for w in d[k].get('resultComponents',[])}
    assert all(unlocked[w]<=unit[0] for unit in events for w in unit[3] if w in TANK+BORG)
    assert first[3][0]=='Cannon1Mk1'
    names=['Green','Orange','Grey','Black','Red','Blue','Pink','Cyan','Yellow','Purple','White','Bright blue','Neon green','Infrared','Ultraviolet','Brown']
    summary.update(t3=names[summary['playerColour']],bfc=names[summary['opponentColour']],tanks=tanks,cyborgs=borgs,
                   completedByWeapon=dict(counts),firstCannonTankMs=first[0],cannonResearch=techs,
                   baseline=sha(BASE),candidate=sha(bot),replay=row['replay'],droidsBuilt=row['built'])
    assert summary==read(OUT/'Match.json')
    assert sha(OUT/'T3-Cannon-vs-BFC-Rox.wzrp')==row['replay']
    print(json.dumps(summary))
if __name__=='__main__':review()
