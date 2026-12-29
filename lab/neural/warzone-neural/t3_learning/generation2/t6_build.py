"""Offline T6 branch. Derive a new package without modifying the T5 fallback."""
from t5_build import *
from native import ROOT
from t6_replay import extract,opponent,DIGEST
from t4_recovery import MP
import copy
PREVIOUS=PROJECT.parent/'t6-scout'
OUT=PROJECT.parent/'t6-scout-120'
FROZEN=ROOT5/'checkpoints/060'
PARENT='cb3fe5bf79b10e29a991b3d1a44fa179fe80874b581cf4cf0f827cec50b74a78'
PERIOD={**PERIOD,'scout':30000,'support':35000}
FEATURES=['ground','cyborg share','flamer share','cannon share','rocket share','air','factories','defences','freshness','sample']
def start():
    assert sha(FROZEN/'T5.wz')==PARENT
    state=read(FROZEN/'state.json')
    extra=state['extra']
    with zipfile.ZipFile(FROZEN/'T5.wz') as f:
        assert compile5(state['timing']['net'],extra,0)==f.read(ENTRY).decode()
    # New inputs begin neutral on the proven T5 heads. Training fits their weights.
    # Small, seeded weights on the extra shared inputs allow distinct scouting responses.
    rng=np.random.default_rng(612290)
    width=len(FEATURES)
    extra['period']=PERIOD.copy()
    for r in extra['w']:r.extend(rng.normal(0,.025,width).tolist())
    for k,b in [('scout',[.15,0,-.15]),('support',[.8,0,0])]:
        extra['out'][k]=rng.normal(0,.06,(3,24)).tolist()
        extra['c'][k]=b
    for key in ('m','v'):
        for r in state[key]['w']:r.extend([0.]*width)
        for k in ('scout','support'):
            state[key][k]=np.zeros((3,24)).tolist();state[key][k+'Bias']=[0.]*3
    for key in ('net','m','v'):
        t=state['timing'][key]
        for r in t['w']:r.extend([0.]*width)
        t['skip'].extend(np.zeros((width,2)).tolist())
    return state
def compile6(state,seed):
    s=compile5(state['timing']['net'],state['extra'],seed)
    def splice(old,new):
        nonlocal s
        s=edit(s,old,new)
    def section(begin,end,new):
        nonlocal s
        a=s.index(begin);b=s.index(end,a+1);s=s[:a]+new+'\n'+s[b:]
    splice('const t5Brain=',(HERE/'t6_intel.js').read_text(encoding='utf8')+'\nconst t5Brain=')
    splice('function g2tick(){\n dumbState();','function g2tick(){\n t6Intel.observe();\n dumbState();')
    splice(' columnRox.fight();',' columnRox.fight();\n t6Intel.clear();')
    section('    enemy = max(\n','    if (weaponTeam.length == 0) return','    enemy = 1-me;')
    splice('    _weaponRangeRatio = _weaponRange / weaponRange(enemy)',
        '    _weaponRangeRatio = _weaponRange / (weaponRange(1-me) || _weaponRange || 1)')
    splice('enumStruct(player).filter(i=>i.weapons.length>0)','(player===me?enumStruct(me):t6Intel.structures()).filter(i=>i.weapons.length>0)')
    splice('function enumArmy(player = me) {','''function enumArmy(player = me) {
    if(player!==me)return t6Intel.droids().filter(o=>o.weapons.length&&!o.isVTOL&&
     (o.droidType===DROID_CYBORG||o.droidType===DROID_WEAPON));''')
    splice('function enumVtol(player = me) {','''function enumVtol(player = me) {
    if(player!==me)return t6Intel.droids().filter(o=>o.isVTOL&&o.weapons.length);''')
    s=s.replace('enumDroid(enemy)','t6Intel.droids()').replace('enumStruct(enemy)','t6Intel.structures()')
    s=s.replace('enumDroid(i)','enumDroid(i,DROID_ANY,me)').replace('enumStruct(i)','t6Intel.structures().filter(o=>o.player===i)')
    splice('4,ENEMIES).filter','4,ENEMIES,true).filter')
    splice('ALL_PLAYERS,false)','ALL_PLAYERS,true)')
    splice('    enemyDistance = distBetween(enemyNearest, rpos)','''    if(!enemyNearest)enemyNearest=startPositions[enemy];
    enemyDistance = distBetween(enemyNearest, rpos)''')
    splice('    if (weaponTeam2.length > 0) {','''    flamerRatio=rocketRatio=mortarRatio=indirectRatio=0;
    if (weaponTeam2.length > 0) {''')
    splice('    if (psi) {\n        var enemyNearest', '    if (!enemyTeam3.length) {var enemyNearest=startPositions[enemy]}\n    else if (psi) {\n        var enemyNearest')
    splice('function eventDestroyed(o){if(o)columnRox.eventDestroyed(o);}', '''function eventDestroyed(o){
 if(!o)return;
 if(o.player===me||t6Intel.known(o.id))columnRox.eventDestroyed(o);
 if(o.player!==me)t6Intel.destroy(o.id);
}''')
    splice('crew.jobs.size/15)])','crew.jobs.size/15)],t6Intel.features())')
    splice(' ].map(v=>Math.max(-2,Math.min(2,v)));',' ].concat(t6Intel.features()).map(v=>Math.max(-2,Math.min(2,v)));')
    splice('const assault=enumDroid(1-me,DROID_CYBORG).length;','const assault=t6Intel.assault();')
    splice('let scouts=[], nextRecon=230000, airCount=0;', 'let scouts=[], nextRecon=0, airCount=0;')
    section('  if(released){scouts=[];return;}' if '  if(released){scouts=[];return;}' in s else ' if(released){scouts=[];return;}',
            '// Keep three flak',' searchLanes(all,ground,air);\n}\n'+(HERE/'t6_scout.js').read_text(encoding='utf8'))
    # One support choice controls light escorts and one optional lab, without blocking the rail lab.
    splice('  const queue=hpv?[...branch,...priority,...core,...goals]:[...essentials,...early,...goals];',
    '''  const canSupport=crew.released&&labs.length>=3&&lab.id===labs[labs.length-1].id&&
    t6Intel.features()[9]>0&&essentials.every(done);
  const support=canSupport?t5Plan.pick("support"):0;
  const upgrades=support===1?["R-Wpn-Flamer-Damage03","R-Wpn-Flamer-Damage04"]:
    support===2?["R-Wpn-MG-Damage03","R-Wpn-MG-Damage04"]:[];
  const queue=hpv?[...upgrades,...branch,...priority,...core,...goals]:[...essentials,...upgrades,...early,...goals];''')
    splice('     if(flex&&(study===0||branch.includes(k)))','''     if(canSupport&&upgrades.includes(k))t5Plan.used("support",[lab.id,k]);
     if(flex&&!upgrades.includes(k)&&(study===0||branch.includes(k)))''')
    splice('  const w=superBorg.find(available);','''  const standard=superBorg.find(available);
  const flexBorg=!!standard&&!standard.includes("Hvywpn")&&t6Intel.features()[9]>0;
  const alt=flexBorg?t5Plan.pick("support"):0;
  const selected=[standard,"CyborgFlamer01","CyborgChaingun"][alt];
  const w=selected&&available(selected)?selected:standard;''')
    splice('   t5Plan.used("mix",[f.id,w,screen,screenGoal]);','''   if(flexBorg&&selected===w)t5Plan.used("support",[f.id,w]);
   t5Plan.used("mix",[f.id,w,screen,screenGoal]);''')
    assert 'enumDroid(1-me' not in s and 'enumDroid(enemy)' not in s and 'enumStruct(enemy)' not in s
    return s
def partner(plan):
    path=ROOT/'t6-replay-south-120'
    path.mkdir(exist_ok=True)
    p=path/'south.wz'
    code=opponent(plan)
    subprocess.run(['node','--check','-'],input=code,encoding='utf8',check=True)
    with zipfile.ZipFile(p,'w') as z:
        z.writestr(zipfile.ZipInfo('multiplay/skirmish/rbot3.js'),code,compress_type=zipfile.ZIP_DEFLATED)
    return p
