"""Separate T3 Cannon branch with learned spending and engagement decisions."""
from repair_series import *
FIELD=ROOT/'generation2-cannon-field'
KEYS=['hold','advance','save','wall','gun','develop']
N=24
def empty():
    return {k:dict(inv=np.eye(N).tolist(),b=np.zeros(N).tolist()) for k in KEYS}

def config(model,training):
    with zipfile.ZipFile(MP) as z:
        s,w,t=(json.loads(z.read('stats/'+p+'.json')) for p in ['structure','weapons','research'])
    unlock={i:k for k,r in t.items() for i in r.get('resultStructures',[])}
    items=[]
    for k,item in s.items():
        if k not in unlock:continue
        gun=next((x for x in item.get('weapons',[]) if x in TANK),None)
        if not gun and k!='A0HardcreteMk1Wall':continue
        assert item['width']==item['breadth']==1
        v=w[gun] if gun else {}
        items.append(dict(key=k,role='gun' if gun else 'wall',cost=item['buildPower'],research=unlock[k],
                          value=v.get('damage',0)*v.get('longRange',0)/max(1,v.get('firePause',1))))
    assert len(items)>2
    power=max(w[k]['buildPower'] for k in TANK)
    return dict(structures=items,weapons={k:v.get('buildPower',0)/power for k,v in w.items()},
                economicScale=s['A0LightFactory']['buildPower']*5,
                reach=round(np.mean([w[k]['longRange']/128 for k in TANK])),
                training=training,interval=20000,exploration=.45,temperature=.16,model=model)

def compile_field(settings):
    with zipfile.ZipFile(BOT) as z:js=z.read('multiplay/skirmish/rbot3.js').decode()
    assert sha(BOT)==read(OUT/'game01/native.json')['bot']
    def section(a,b,sub):
        nonlocal js
        j=js.index(a);k=js.index(b,j)
        js=js[:j]+sub+js[k:]
    # Retain the parent observations and micro, but the new agent controls
    # commitment. No legacy attack switch or scripted rush on research.
    section('    teamRatio *= (1 - rocketRatio','\n}\n\nvar dumbStateDaemon_pathfindStart','')
    section('    if (state == 0) weaponTeam.forEach','    if (state == 1) weaponTeam.forEach',
            '    if (state == 0) weaponTeam.forEach(fcDefend)\n\n')
    section('        // When there is a viable route','    const totals=',
            '        fcStep(armed,threats,own,opp,base,foe,fac,x);\n    }\n')
    js=edit(js,'        if (!getResearch("R-Wpn-Cannon6TwinAslt", me).done) coef2 = Math.max(coef2, 1.5)','')
    js=edit(js,'    if (done)done=buildAt(attackPath[Math.floor(attackPath.length*.12)],"X-Super-MassDriver"',
            '    if (done)fcBuild(truckTeam)\n    if (done)done=buildAt(attackPath[Math.floor(attackPath.length*.12)],"X-Super-MassDriver"')
    js=edit(js,'        g2study(lab, max(research, i => g2priority(i.id)).id)',
        '''        const proposal=max(research,i=>g2priority(i.id)).id;
        if(fcStudy && research.some(r=>r.id===fcStudy) && g2study(lab,fcStudy)){
            g2emit("DEVELOP",[gameTime,fcStudy]);fcStudy=null;
        }else g2study(lab,proposal);''')
    return js+'\nconst FC='+json.dumps(settings,separators=(',',':'),allow_nan=False)+';\n'+(HERE/'field_choice.js').read_text(encoding='utf8')

def make(tag,model,training):
    folder=FIELD/tag
    folder.mkdir(exist_ok=True,parents=True)
    src=folder/'rbot3.js';bot=folder/'bot.wz'
    cfg=config(model,training)
    js=compile_field(cfg)
    if bot.exists():
        with zipfile.ZipFile(bot) as z:assert z.read('multiplay/skirmish/rbot3.js')==js.encode()
        return bot
    src.write_bytes(js.encode())
    subprocess.run(['node','--check',str(src)],check=True)
    with zipfile.ZipFile(bot,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('multiplay/skirmish/rbot3.js',js)
        z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'T3 Cannon Field','js':'rbot3.js'}}))
    return bot
if __name__=='__main__':
    baseline()
    first=make('opening',empty(),True)
    print(sha(first))
    if sys.argv[1:]==['play']:print(game(FIELD,1,first,'original'))
