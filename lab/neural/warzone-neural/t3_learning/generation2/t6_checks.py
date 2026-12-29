"""Preflight uses exact JS slices and synthetic observations. No matches are started."""
from t6_game import *
def js(text):
    return json.loads(subprocess.run(['node','-'],input=text,encoding='utf8',capture_output=True,check=True).stdout)
def preflight():
    assert __debug__
    check()
    state=start();s=compile6(state,0)
    profile=extract()
    subprocess.run(['node','--check','-'],input=s,encoding='utf8',check=True)
    subprocess.run(['node','--check','-'],input=opponent(profile),encoding='utf8',check=True)
    south_check=js(opponent(profile)+(HERE/'t6_south_check.js').read_text(encoding="utf8"))
    built,counts=production(south_check.pop("sample"))
    assert len(built)==3 and counts=={'Cannon1Mk1':2,'CyborgFlamer01':1}
    assert south_check["minimum"]==120 and south_check["pushes"]==2
    with tempfile.TemporaryDirectory() as td:
        pack5(Path(td),s,'T4')
        logic=check_logic(Path(td),lambda:s,timing=True)
        assert logic['ready'] and len(logic['isolatedFactoryChoices'])==17
    with zipfile.ZipFile(MP) as z:
        tech=json.loads(z.read('stats/research.json'))
        assert all('R-Wpn-'+b+'-Damage0'+str(i) in tech for b in ['MG','Flamer'] for i in (3,4))
        assert all(k in json.loads(z.read('stats/weapons.json')) for k in ['CyborgFlamer01','CyborgChaingun'])
    harness="""
const assert=require('node:assert/strict'), P=[],U=[],orders=[],me=0,ENEMIES=-3,DROID=1,STRUCTURE=2,DROID_CYBORG=5;
const FACTORY=4,CYBORG_FACTORY=6,VTOL_FACTORY=7,DORDER_MOVE=2,DORDER_ATTACK=3,DORDER_RTR=14,DORDER_RECYCLE=32;
const startPositions=[{x:18,y:14},{x:18,y:135}],mapHeight=150,mapWidth=37;
const home=startPositions[me], span=121,crew={released:false,jobs:new Map()};
const Stats={Weapon:{gun:{MaxRange:896}}},getResearch=()=>({done:false});
let gameTime=120002,visibleNow=[],scouted=false,scouts=[],nextRecon=0,released=false,reachable=false;
const g2emit=(k,v)=>{if(k==="T5P")P.push(v);if(k==="T5U")U.push(v);};
const enumRange=(x,y,r,p,seen)=>{assert.equal(p,ENEMIES);assert.equal(seen,true);return visibleNow};
const depth=d=>d.y-14,distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y),nearest=a=>a[0],isFlak=()=>false;
const guns=d=>d.weapons.length>0, tile=(f,s)=>({x:18-s,y:14+f}),droidCanReach=()=>reachable;
const orderDroidLoc=()=>true,g2order=(fn,d,o,x,y)=>{orders.push([d.id,o,x,y]);return true};
"""
    test="""
const team=Array.from({length:7},(_,id)=>({id,x:18,y:20,hp:100,health:100,canHitGround:true,body:"CyborgLightBody",weapons:[{id:"CyborgCannon"}]}));
t6Intel.observe();
t5Plan.sense(Array(24).fill(.25));
searchLanes(team,[],[]);assert.equal(orders.length,0);
crew.released=true;searchLanes(team,[],[]);assert.equal(orders.length,0);
gameTime+=6500;reachable=true;searchLanes(team,[],[]);
assert.ok(scouts.length>=1&&scouts.length<=3);assert.equal(U.length,0);
const d=team[scouts[0]];d.y=83;
gameTime+=2000;
visibleNow=[{id:700,player:1,type:DROID,droidType:5,x:18,y:87,weapons:[{id:"CyborgFlamer01",fullname:"gun"}]}];
t6Intel.observe();searchLanes(team,visibleNow,[]);
assert.equal(U.length,1);assert.equal(t6Intel.assault(),1);assert.equal(t6Intel.features()[2],1);
assert.ok(orders.some(([id,o,x,y])=>id===d.id&&y<d.y));assert.equal(scouted,true);
gameTime+=500;visibleNow=[];t6Intel.observe();assert.equal(t6Intel.droids().length,0);assert.equal(t6Intel.assault(),1);
gameTime+=91000;t6Intel.observe();assert.equal(t6Intel.assault(),0);assert.equal(t6Intel.features()[2],0);
for(let i=0;i<10;i++){
 gameTime+=51000;
 t5Plan.sense(Array.from({length:24},(_,j)=>Math.cos(i+j)));
 for(const k of Object.keys(t5Brain.period)){const a=t5Plan.pick(k);assert.equal(t5Plan.pick(k),a);t5Plan.used(k,[i]);t5Plan.used(k,[0]);}
}
console.log(JSON.stringify([P,U]));
"""
    p,u=js(harness+s[s.index('const t6Intel='):s.index('const cannonTree=')]+(HERE/'t6_scout.js').read_text()+test)
    choices=valid(state['extra'],p,u,0)
    assert len(choices)==111
    t=s[s.index('const timingBrain='):s.index('function timingStep(')]
    p=js(t+'\nconsole.log(JSON.stringify([0,1].map(i=>timingChance(Array(34).fill(.35),i))));')
    assert np.allclose(prob(arrays(state['timing']['net']),np.full((2,34),.35),np.arange(2))[2],p)
    fake=[]
    for i in range(2):
        q=seed_for(i)*16807%2147483647/2147483647
        a=int(q<p[0])
        seq=[[300000,0,[.35]*34,p[0],q,a,('hold','attack')[a],a,a]]
        verify_sequence(arrays(state['timing']['net']),i,seq)
        fake.append((dict(phase='train',label='T6',idx=i,kills=3,lost=4,structures=2,structures_lost=3,
                   outcome=1-2*i,reward=1.-2*i),seq,choices[i::2]))
    newer,report=train(state,fake)
    assert newer!=state and state==start() and report['heads']['scout']['meanChange']>0
    try:train(state,[(dict(r,phase='eval'),seq,c) for r,seq,c in fake])
    except AssertionError:pass
    else:raise AssertionError('evaluation isolation')
    return dict(southCheck=south_check,parent=PARENT,stats=sha(MP),map=sha(FIX/'maps/2c-RO_1v1Full_FIX.wz'),fixture=sha(FIX/'tests/test.json'),
        replay=DIGEST,manufacture=list(map(len,profile['orders'])),orders=len(profile['moves']),technology=len(profile['lab']),
        branchChecks=logic,simulatedDecisions=len(choices),memory=FEATURES)
if __name__=='__main__':
    try:print(str(preflight())[:520])
    except subprocess.CalledProcessError as e:
        if e.stderr:print(e.stderr[-1200:])
        raise
