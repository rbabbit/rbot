"""Compile T5 on top of the pinned T4 timing bot without changing the originals."""
import json, zipfile, subprocess
from timing_train import HERE,PROJECT,ENTRY,coverage,arrays,source,edit,read,save,sha,seed_for
import numpy as np

ROOT5=PROJECT.parent/'t5-comparison'
BASE=ROOT5/'t4-frozen'
PERIOD=dict(research=45000,mix=45000,weapon=30000,budget=30000,trucks=30000,
            defence=45000,repair=20000,target=15000,flank=20000)
def initial():
    rng=np.random.default_rng(7049)
    return dict(w=rng.normal(0,.18,(24,32)).tolist(),b=[0.]*24,
        out={k:rng.normal(0,.045,(3,24)).tolist() for k in PERIOD},
        c={k:[1.,0.,0.] for k in PERIOD},period=PERIOD)
def policy_seed(i):
    return seed_for(501000+i)
def compile5(timing,net,seed):
    s=source(arrays(timing),seed)
    def splice(old,new):
        nonlocal s
        s=edit(s,old,new)
    code='const t5Brain='+json.dumps(net,separators=(',',':'),allow_nan=False)+';\nlet t5Rand='+str(policy_seed(seed))+';\n'
    splice('const cannonTree=',code+(HERE/'t5_policy.js').read_text(encoding='utf8')+'\nconst cannonTree=')
    splice('    let high=null,low=null;', '    t5Plan.sense(vals);\n    let high=null,low=null;')
    # Keep the T4 tech tree, the opening and a dedicated rail path. The other
    # labs can accelerate armour, power or twin cannon without losing fallback.
    splice('  const queue=hpv?[...priority,...core,...goals]:[...essentials,...early,...goals];',
    '''  const flex=hpv&&crew.released&&lab.id!==labs[0].id;
  const study=flex?t5Plan.pick("research"):0;
  const branch=study===1?["R-Wpn-Cannon6TwinAslt","R-Cyborg-Hvywpn-Acannon","R-Wpn-Cannon-Damage07"]:
    study===2?["R-Struc-Power-Upgrade01c","R-Vehicle-Metals04","R-Cyborg-Metals03"]:[];
  const queue=hpv?[...branch,...priority,...core,...goals]:[...essentials,...early,...goals];''')
    splice('    g2emit("LAB",','     if(flex&&(study===0||branch.includes(k)))t5Plan.used("research",[lab.id,k]);\n     g2emit("LAB",')
    splice(' const screenGoal=Math.max(chosen?[10,38,78][mix]:17,Math.min(54,Math.ceil(assault*.86)+12));',
    ''' const ratio=t5Plan.pick("mix"),budget=t5Plan.pick("budget");
 const baseGoal=Math.max(chosen?[10,38,78][mix]:17,Math.min(54,Math.ceil(assault*.86)+12));
 const screenGoal=ratio===0?baseGoal:ratio===1?Math.max(10,Math.floor(baseGoal*.62)):Math.min(85,baseGoal+22);
 const reserve=budget===1?170:budget===2?45:90;''')
    splice('  if(funds<90)break;', '  if(funds<reserve)break;')
    splice('  const gun=rush&&!hpv&&available(medium[2])?medium[2]:weapons(specialist).find(available);',
    '''  const gunsReady=weapons(specialist).filter(available);
  const choice=gunsReady.length>1&&hpv?t5Plan.pick("weapon"):0;
  const pref=choice===1?[...burst,...anti]:choice===2?[...siege,...anti]:[];
  const gun=rush&&!hpv&&available(medium[2])?medium[2]:pref.find(available)||gunsReady[0];''')
    splice('   funds-=gun===medium[2]?125:205;lineCount++;',
    '''   if(hpv&&gunsReady.length>1&&(choice===0||pref.includes(gun)))t5Plan.used("weapon",[f.id,gun,chassis,prop]);
   t5Plan.used("budget",["tank",funds,reserve]);
   funds-=gun===medium[2]?125:205;lineCount++;''')
    splice('  if(funds<(rush?65:130)||screen>=screenGoal||forces.length>140)break;',
           '  if(funds<(rush?65:reserve+40)||screen>=screenGoal||forces.length>140)break;')
    splice('0,0,w)){funds-=w.includes("Hvywpn")?', '''0,0,w)){
   t5Plan.used("mix",[f.id,w,screen,screenGoal]);t5Plan.used("budget",["borg",funds,reserve]);
   funds-=w.includes("Hvywpn")?''')
    # Preserve 15 trucks, the four service workers, exit lanes, risk detection,
    # replacement builders, and the retreat -> shelter -> resume state machine.
    splice('        const d=min(can,distTo(p));','        const d=t5Plan.crewFor(can,p);')
    splice('        crew.jobs.set(d.id,job);','''        crew.jobs.set(d.id,job);
        if(can.length>1&&crew.released)t5Plan.used("trucks",[d.id,op,key,p.x,p.y,can.length]);''')
    splice('    for(const [key,limit] of jobs){','''    const spend=t5Plan.pick("budget");
    if(spend){
        const first=spend===1?["A0PowMod1","A0ResearchModule1"]:["A0FacMod1","A0LightFactory","A0CyborgFactory"];
        jobs.sort((a,b)=>Number(first.includes(b[0]))-Number(first.includes(a[0])));
    }
    for(const [key,limit] of jobs){''')
    splice('if(assign(p,mod?"module":"economy",key))return;', 'if(assign(p,mod?"module":"economy",key)){t5Plan.used("budget",[key,p.x,p.y]);return;}')
    splice('if(!crew.released||!free.length||gameTime<nextSite||playerPower(me)-queuedPower(me)<750)return;',
    '''if(!crew.released||!free.length||gameTime<nextSite)return;
 const fort=t5Plan.pick("defence");
 if(playerPower(me)-queuedPower(me)<[750,520,970][fort])return;''')
    splice('const p=Array.from({length:36},(_,i)=>columnRox.hardpoint(i))','const p=t5Plan.siteOrder(Array.from({length:36},(_,i)=>columnRox.hardpoint(i)))')
    splice('            g2emit("SITE",','            t5Plan.used("defence",[item.key,loc.x,loc.y]);\n            g2emit("SITE",')
    # Macro decisions augment the old tactical orders. Do not touch emergency
    # home defence, retreating units, aircraft or the final structure sweep.
    splice(' const cap=pushing?Math.min(repair,Math.floor(ground.length*.06)):Math.min(3*repair,Math.ceil(ground.length*.30));',
    ''' const med=repair&&ground.some(d=>d.health<85)?t5Plan.pick("repair"):0;
 const cap=pushing?Math.min(repair,Math.floor(ground.length*[.06,.09,.04][med])):Math.min(3*repair,Math.ceil(ground.length*[.30,.38,.20][med]));''')
    splice('d.health<(rush?30:pushing?(g2Low===2?34:29):g2Low===2?67:53)',
           'd.health<(rush?30:(pushing?(g2Low===2?34:29):g2Low===2?67:53)+[0,10,-7][med])')
    splice('g2emit("RTB",[gameTime,d.id,d.health,g2Low]);','if(!rush)t5Plan.used("repair",[d.id,d.health,cap]);\n   g2emit("RTB",[gameTime,d.id,d.health,g2Low]);')
    splice('  const lane=(Math.floor(d.id/2)%15-7)*(W.length?W[16]:[1.45,.85,1.8][posture]);',
    '''  const wing=released&&!inside?t5Plan.pick("flank"):0;
  const origin=(Math.floor(d.id/2)%15-7)*(W.length?W[16]:[1.45,.85,1.8][posture]);
  const lane=wing?clamp(origin*.72+(wing===1?-5:5),-14,14):origin;''')
    splice('  const near=nearest(enemies,d);\n  const gap=near?distance(near,d):1000;\n  const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;',
    '''  const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  const focus=released&&!inside&&enemies.length>1;
  const near=focus?t5Plan.target(enemies,d,range):nearest(enemies,d);
  const gap=near?distance(near,d):1000;
  if(focus&&gap<=range-.25&&g2order(orderDroidObj,d,DORDER_ATTACK,near)){
   t5Plan.used("target",[d.id,near.id,near.health]);continue;
  }''')
    splice('  move(d,pos);\n }\n}\n','''  if(released&&!inside&&distance(d,pos)>=1.6&&droidCanReach(d,pos.x,pos.y)){
   if(g2order(orderDroidLoc,d,DORDER_MOVE,pos.x,pos.y))t5Plan.used("flank",[d.id,pos.x,pos.y]);
  }else move(d,pos);
 }
}
''')
    return s

def pack5(folder,code,label):
    folder.mkdir(parents=True,exist_ok=True)
    p=folder/(label+'.wz')
    # t4.js is the installed runner's isolated telemetry entrypoint.
    with zipfile.ZipFile(p,'w') as z:
        for k,v in [(ENTRY,code),(ENTRY[:-3]+'.json',json.dumps({'AI':{'name':label,'js':'t4.js'}}))]:
            z.writestr(zipfile.ZipInfo(k),v,compress_type=zipfile.ZIP_DEFLATED)
    return p
