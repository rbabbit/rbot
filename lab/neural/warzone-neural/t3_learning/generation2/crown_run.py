"""One frozen candidate, ten native games. Keep v2 and the opposing AI intact."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from truck_report import *
import ast,re
CROWN=ROOT/'generation2-cannon-crown'
BOT=CROWN/'T3-Cannon-Crown.wz'
REF=PROJECT.parent/'RBot-Plasma/RBot-Cannon-5050-CounterRox.js'
EXPECTED='f91f00627ef717ff59d1168e1b772c9225845a8af6b90e30d39912237d527c81'
CONTROL='e592af620aab8a48d913cb42905b1f0dc8d4c36a075868ad6ae364f9a8b97b29'
def stats():
    with zipfile.ZipFile(MP) as z:
        return [json.loads(z.read('stats/'+n+'.json')) for n in ['research','structure','weapons','body','propulsion']]
def refit(policy):
    # Class-balanced imitation, preserving the old encoder and initial actor features.
    # Samples are from the historical instrumented teacher, not the scored games.
    corpus=[r for r in read(TRAIN/'memory.json') if r['opponent']=='teacher']
    assert [r['idx'] for r in corpus]==[3,4,6,7]
    report=dict(sources=[r['replay'] for r in corpus],method='balanced full-state imitation, no online updates')
    examples=[teacher_labels(r)[0] for r in corpus]
    rng=np.random.default_rng(217)
    for key in ('high','low'):
        samples=[pair for group in examples for pair in group[key]]
        x=np.array([p[0] for p in samples]);a=np.array([p[1] for p in samples])
        assert x.shape[1]==(56 if key=='high' else 59) and np.isfinite(x).all()
        net=as_model(policy[key])
        buckets=[np.flatnonzero(a==i) for i in range(3)]
        def profile():
            pred=forward(net,x)[1].argmax(1)
            return dict(counts=np.bincount(pred,minlength=3).tolist(),balancedRecall=float(np.mean([(pred[b]==i).mean() for i,b in enumerate(buckets)])))
        before=profile()
        for n in range(650):
            j=np.concatenate([rng.choice(b,48) for b in buckets])
            step(net,x[j],a[j],.085 if n<500 else .025)
        report[key]=dict(before=before,after=profile(),labels=np.bincount(a).tolist())
        policy[key]={k:v.tolist() for k,v in net.items()}
    save(CROWN/'fit.json',report)
    return policy

def exclude(s,a,b):
    i=s.index(a)
    return s[:i]+s[s.index(b,i):]
def array(s,k):
    return json.loads(re.search(r'const '+k+r'=(\[[^;]*?\]);',s,re.S)[1])
def prepare():
    assert sha(TRUCKS)==EXPECTED and sha(REF)==CONTROL
    with zipfile.ZipFile(TRUCKS) as z:src=z.read(JS).decode()
    t,s,w,b,p=stats()
    control='const columnRox='+REF.read_text(encoding='utf8').split('const columnRox=')[1]
    control=exclude(control,'function researchList()','function fallback(')
    control=exclude(control,'function defendSky(','const opening=')
    control=exclude(control,'function weapons()','let released=false')
    control=control.replace('"R-Struc-Factory-Upgrade03"','"R-Struc-Factory-Upgrade04"')
    control=edit(control,'return {eventDestroyed,produce,maintain,fight};','return {eventDestroyed,produce,fight,hardpoint,wallY,doors:gateColumns};')
    control=edit(control,'const columnRox=(()=>{','''const columnRox=(()=>{
let fallbacks=0,commands=0;
const debug=m=>g2emit("TACTIC",[gameTime,m]);
const repairBay="A0RepairCentre3",wallY=homeLine(),gateColumns=[6,7,8,28,29,30];
function homeLine(){return startPositions[me].y<startPositions[1-me].y?40:mapHeight-41;}''')
    control=control.replace('let released=false',(HERE/'crown_policy.js').read_text(encoding='utf8')+'\nlet released=false')
    control=edit(control,'const enemies=foes.filter(e=>guns(e));','''const enemies=foes.filter(e=>guns(e));
 state=Number(released&&!mustering);
 const aim=nearest(foes,released?goal:home)||(released?goal:home);
 pos={x:aim.x,y:aim.y,id:aim.id||0};''')
    control=edit(control,'d.health<(rush?20:34)','d.health<(rush?20:g2Low===2?45:34)')
    control=edit(control,'next[d.id]=prev||d.health;return false;\n  }\n  if(fixed','''next[d.id]=prev||d.health;
   if(!rush&&g2Low===2&&d.health>=34)g2Overrides++;
   g2emit("RTB",[gameTime,d.id,d.health,g2Low]);return false;
  }
  if(fixed''')
    control=edit(control,'if(released&&motionOrder','''if(g2Low===1&&released&&near&&gap<=range-.35&&d.canHitGround&&d.health>60){
   if(orderDroidObj(d,DORDER_ATTACK,near)){g2Overrides++;continue;}
  }
  if(released&&motionOrder''')
    control=edit(control,'const readyGun=good.filter(d=>d.health>70&&d.propulsion==="HalfTrack").length;',
                  'const readyGun=good.filter(d=>d.health>70&&["HalfTrack","tracked01"].includes(d.propulsion)).length;')
    control=control.replace('d.weapons[0].id==="Cannon1Mk1"&& !enemies',
        '(d.weapons[0].id==="Cannon1Mk1"||(best!==medium[1]&&best!==medium[2]&&d.weapons[0].id===medium[1]))&& !enemies')
    control=control.replace('d.weapons[0].id!=="Cannon1Mk1"', '!medium.slice(1).includes(d.weapons[0].id)')
    control=control.replace('const aa=all.filter(isFlak);','const aa=all.filter(d=>isFlak(d)&&d.order!==DORDER_RECYCLE);')
    control=control.replace('const army=all.filter(d=>guns(d)&&d.canHitGround','const army=all.filter(d=>guns(d)&&!d.isVTOL&&d.canHitGround')
    control=re.sub(r'\b(orderDroidObj|orderDroidLoc|orderDroidBuild|orderDroid)\(',r'g2order(\1,',control)
    src=exclude(src,'function monoFactory(factory)','function monoFactory3(')
    src=exclude(src,'function dumbProduction()','var pos = startPositions')
    src=exclude(src,'function dumbTank()','function eventAttacked(')
    src=exclude(src,'function g2weapon(','// Record completed builds independently')
    src=exclude(src,'function g2mode(','// Observations only')
    src=src[:src.index('const FC=')]
    src=src.replace('        fcStep(armed,threats,own,opp,base,foe,fac,x);','')
    src=src.replace('if(ok)g2Count[o]=(g2Count[o]||0)+1;', '''if(ok){
        g2Count[o]=(g2Count[o]||0)+1;
        if(o===DORDER_ATTACK&&rest[0])g2emit("AIM",[gameTime,d.id,rest[0].id,rest[0].type===STRUCTURE?1:0,d.weapons[0]?.id]);
        if(o===DORDER_RECYCLE)g2emit("RECYCLE",[gameTime,d.id,d.weapons[0]?.id]);
    }''')
    # Replace the legacy schema arrays too so helpers see the full choices.
    src=re.sub(r'(?m)^    CANNON:\["Cannon6TwinAslt".*$', '    CANNON:[...anti,...siege,...burst,...medium],',src)
    src=re.sub(r'(?m)^    CANNON:\["Cyb-Hvywpn-HPV".*$', '    CANNON:superBorg,',src)
    pre=control[control.index('const anti='):control.index('const available=')]
    control=control.replace(pre,'')
    cfg=refit(json.loads(src.split(';\n',1)[0].split('=',1)[1]))
    src='const G2='+json.dumps(cfg,separators=(',',':'))+';\n'+pre+src.split(';\n',1)[1]
    crews=(HERE/'trucks.js').read_text(encoding='utf8')
    crews=crews.replace('function crewPlan(','function crewFallbackPlan(').replace('    if(crew.released)dumbProduction();','')
    crews=edit(crews,'(Math.abs(p.x-crew.mid)<2&&engDepth(p)>=0);','((Math.abs(p.x-crew.mid)<2||columnRox.doors.includes(p.x))&&engDepth(p)>=0);')
    crews=edit(crews,'    if(fcOrder){','    crownSite(free,all,claimed);\n    if(fcOrder){')
    crews=edit(crews,'if((ready&&trucks.length>=crew.cap)||crew.planFailures>=30){',
        '''const broken=crew.line.length&&gameTime>150000&&line.some(Boolean)&&
                [engGun,engWall,engGate].every(k=>crew.line.some((p,i)=>p.key===k&&line[i]));
            if((ready&&trucks.length>=crew.cap)||crew.planFailures>=30||broken){
                if(!ready)g2emit("INCOMPLETE",[gameTime,crew.planFailures]);''')
    crews=edit(crews,'    if(crew.prevCount','''    if(!fac.length&&trucks.length){
        const b=trucks.find(d=>!truckBusy(d));
        const k="A0LightFactory",site=enumStruct(me,k)[0];
        if(b&&site&&b.order!==DORDER_HELPBUILD)g2order(orderDroidObj,b,DORDER_HELPBUILD,site);
        else if(b&&!site&&isStructureAvailable(k,me)){
            const p=pickStructLocation(b,k,crew.factories[0].x,crew.edge);
            if(p&&(!crew.safe||crew.safe(p)))g2order(orderDroidBuild,b,DORDER_BUILD,k,p.x,p.y);
        }
    }
    if(crew.prevCount''')
    sites=(HERE/'crown_sites.js').read_text(encoding='utf8')
    with zipfile.ZipFile(TRUCKS) as z:
        old=json.loads(z.read(JS).decode().split('const cannonTree=')[1].split(';\n')[0])
    support=[k for k,v in t.items() if set(v.get('resultStructures',[]))&set(array(sites,'crownSites'))]
    head='const FC={"reach":8,"training":false};\nconst cannonTree='+json.dumps(old)+';\nconst cannonSupport='+json.dumps(support)+';\n'
    return src+'\n;\n'+head+control+'\n;\n'+crews+'\n'+sites+'\n'


def coverage(src):
    t,s,w,b,p=stats()
    native=(SK/'bfc_trainer/dumbProduction.js').read_text(encoding='utf8')
    tanks,borgs=[set(ast.literal_eval(a)) for a in re.findall(r'CANNON:\s*(\[.*?\])',native)]
    for k in ('R-Wpn-RailGun01','R-Wpn-RailGun02','R-Wpn-RailGun03','R-Wpn-PlasmaCannon','R-Cyborg-Hvywpn-RailGunner','R-Cyborg-Hvywpn-Acannon'):
        for c in t[k]['resultComponents']:
            if 'VTOL' not in c:(borgs if c.startswith('Cyb') else tanks).add(c)
    tank=set(sum([array(src,k) for k in ('anti','siege','burst','medium')],[]))
    borg=set(array(src,'superBorg'))
    assert tank==tanks and borg==borgs,(tanks^tank,borgs^borg)
    assert (tank|borg)<=w.keys()
    defence=set(array(src,'crownSites'))
    assert defence<=s.keys()
    assert {'GuardTower-Rail1','WallTower-Rail2','WallTower-Rail3','Emplacement-PlasmaCannon','PillBox-Cannon6'}<=defence
    tech=set(re.findall(r'"(R-[\w-]+)"',src[src.index('const cannonTree='):]))
    assert tech<=t.keys(),tech-t.keys()
    def closure(keys):
        out=set(keys)
        for k in keys:out.update(closure(t[k].get('requiredResearch',[])))
        return out
    unlocked={x for k in closure(tech) for fld in ('resultComponents','resultStructures') for x in t[k].get(fld,[])}
    assert (tank|borg|defence)<=unlocked,(tank|borg|defence)-unlocked
    return dict(tanks=sorted(tank),borgs=sorted(borg),defence=sorted(defence),topics=sorted(tech))
def build():
    check()
    CROWN.mkdir(exist_ok=True)
    assert not list(CROWN.glob('game*/launch.json'))
    src=prepare()
    proof=coverage(src)
    try:coverage(src.replace('"RailGun1Mk1",','').replace(',"RailGun1Mk1"', ''))
    except AssertionError as e:assert 'RailGun1Mk1' in str(e)
    else:raise AssertionError("missing Needle undetected")
    save(CROWN/'capabilities.json',proof)
    path=CROWN/'rbot3.js'
    path.write_text(src,encoding='utf8',newline='\n')
    subprocess.run(['node','--check',str(path)],check=True)
    with zipfile.ZipFile(BOT,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(JS,src)
        z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'T3 Cannon Crown','js':'rbot3.js'}}))
    lock=dict(candidate=sha(BOT),parent=sha(TRUCKS),control=sha(REF),bfc=sha(SK/'bfc_trainer.js'),stats=sha(MP),script=sha(path),training=sha(CROWN/'fit.json'))
    save(CROWN/'lock.json',lock)
    print(lock)
def run(ids):
    check()
    assert read(CROWN/'lock.json')['candidate']==sha(BOT)
    lock=threading.Lock()
    start=0
    def one(n):
        nonlocal start
        assert not (CROWN/f'game{n:02d}'/'launch.json').exists()
        with lock:
            time.sleep(max(0,start-time.monotonic()))
            start=time.monotonic()+3.5
        r=game(CROWN,n,BOT,'original')
        print(n,r['outcome'],r['seconds'],r['kills'],r['lost'],r['structures'],flush=True)
    with cf.ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(one,ids))
if __name__=='__main__':
    if sys.argv[1]=='build':build()
    if sys.argv[1]=='first':run([1])
    if sys.argv[1]=='rest':
        assert read(CROWN/'game01/native.json')['bot']==sha(BOT)
        run(range(2,11))
