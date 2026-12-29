"""Build one distinct evaluation candidate. Never write to the archived baselines."""
from t4_reserve import baseline,TEST
from t4_recovery import T4ROOT,ENTRY,coverage,game,check_logic,cf,SK,MP,read,sha,edit,save,stats,FIX
from command_fit import *
BOT=OUT/'T4.wz'
N=8
def check_inputs():
    baseline()
    assert sha(TEST/'T4.wz')=='8dc5af1962c6b6cdaf9d411e83ba7e37c7efb01e3bfe665f94a12011f6a152a2'
    assert read(OUT/'fit.json')['validation']['mae']<read(OUT/'fit.json')['validation']['current']
    assert not {r['replay'] for r in read(OUT/'sources.json')}&{r['replay'] for r in read(T4ROOT/'T4-games.json')}
    assert read(FIX/'tests/test.json')['player_0']['position']==0
def source():
    with zipfile.ZipFile(T4ROOT/'T4.wz') as z:src=z.read(ENTRY).decode()
    with zipfile.ZipFile(TEST/'T4.wz') as z:reserve=z.read(ENTRY).decode()
    orders=reserve[reserve.index('function recoveryOrders('):reserve.index('function t4Column(')]
    t,s,w,b,p=stats()
    mods=json.loads(zipfile.ZipFile(MP).read('stats/weaponmodifier.json'))
    at,ind=mods['ANTI TANK'],mods['ARTILLERY ROUND']
    catalog=dict(forecastNet=read(OUT/'model.json'),
        modifiers=dict(atTank=at['Half-Tracked']/100,atLeg=at['Legged']/100,splashTank=ind['Half-Tracked']/100,splashLeg=ind['Legged']/100),
        weaponRoles={k:v.get('weaponEffect','') for k,v in w.items() if v.get('weaponEffect') in ('ANTI TANK','ARTILLERY ROUND')},
        parents={k:v['requiredResearch'] for k,v in t.items() if v.get('requiredResearch')},
        prices={**{k:v.get('researchPower',0) for k,v in t.items()},
                **{k:v.get('buildPower',0) for table in (w,b,p) for k,v in table.items()}})
    meta='\n'.join('const '+k+'='+json.dumps(v,separators=(',',':'))+';' for k,v in catalog.items())
    def section(a,b,s):
        nonlocal src
        first=src.index(a);end=src.index(b,first+1)
        src=src[:first]+s+'\n'+src[end:]
    def replace(a,b):
        nonlocal src
        src=edit(src,a,b)
    section('const net=[[','function fallback(d,','')
    section('const opening=[','const researchPlan=', '')
    section('const priorities=[[','const rail=[','')
    section('function weapons(specialist=false)','let released=false',meta+'\n'+(HERE/'command_strategy.js').read_text(encoding='utf8'))
    section('// Send a mobile column','function fight(){',orders+(HERE/'command_combat.js').read_text(encoding='utf8'))
    replace(' decide(roster.filter(guns),enemies,planes);','')
    replace(' if(released){scouts=[];return;}',' if(released||recovery){scouts=[];return;}')
    section(' perceive(army,enemies);',' const sorted=army.filter', ''' if(command(army,enemies,inside))return;
 if(!army.length)return;
 if(!released&&assignGuard(army,enemies))return;
 if(refit(line,all,enemies))return;''')
    replace('  if(localOrder(d,near,gap,range,lane,enemies,army,buildings))continue;','')
    replace('  const lane=(Math.floor(d.id/2)%15-7)*(W.length?W[16]:[1.45,.85,1.8][posture]);','''  const lane=(Math.floor(d.id/2)%15-7)*1.8;''')
    replace('  if(released&&motionOrder(d,near,gap,range,lane))continue;', '''  // Reinforce the effective front rather than drip-feeding a distant pursuit.
  if(plan.mode==="support"&&gap>range&&depth(d)>bulk+6){
   move(d,tile(bulk+2,lane));continue;
  }
  if(released&&motionOrder(d,near,gap,range,lane))continue;''')
    replace('   const gate=d.x<18?7:29;', '''   const [l,r]=plan.lanes;
   const flank=Math.max(l,r)>2*Math.min(l,r)+8&&d.id%4===0;
   const gate=flank?(l>r?29:7):d.x<18?7:29;''')
    replace('  if(!W.length&&near&&fallback','  if(near&&fallback')
    replace('  if(!W.length&&posture!==0&&near','  if(posture!==0&&near')
    replace('const W=[];','')
    replace('return {eventDestroyed,produce,fight,hardpoint,wallY,doors:gateColumns};','return {eventDestroyed,produce,fight,hardpoint,wallY,doors:gateColumns,observe};')
    replace(' columnRox.produce();',' columnRox.observe();\n columnRox.produce();')
    replace(' const winning=pressure>=8&&pressure>=opposition;', ' const winning=pressure>=8&&pressure>=opposition&&plan.mode!=="support"&&plan.tendency>=-3;')
    replace(' const cap=pushing?', ' const cap=pushing&&plan.mode!=="support"?')
    replace('(!pushing||!forward(d)||d.health<15)', '(!pushing||plan.mode==="support"||!forward(d)||d.health<15)')
    return src
def prepare():
    check_inputs()
    assert not list(OUT.glob('game*/launch.json'))
    js=source()
    with zipfile.ZipFile(T4ROOT/'T4.wz') as z:base=z.read(ENTRY).decode()
    assert js.split(';\n',1)[0]==base.split(';\n',1)[0]
    assert js.split('// Full-base engineering')[1]==edit(base.split('// Full-base engineering')[1],' columnRox.produce();',' columnRox.observe();\n columnRox.produce();')
    proof=coverage(js);old=coverage(base)
    for k in ['tanks','borgs','defence']:assert old[k]==proof[k]
    assert set(old['topics'])<=set(proof['topics'])
    save(OUT/'capabilities.json',proof)
    (OUT/'t4.js').write_text(js,encoding='utf8',newline='\n')
    subprocess.run(['node','--check',str(OUT/'t4.js')],check=True)
    with zipfile.ZipFile(BOT,'w') as z:
        for path,value in [(ENTRY,js),(ENTRY[:-3]+'.json',json.dumps({'AI':{'name':'T4 Command','js':'t4.js'}}))]:
            z.writestr(zipfile.ZipInfo(path),value,compress_type=zipfile.ZIP_DEFLATED)
    # Independent archival layout for two deterministic observations of our synthetic force.
    first=[0,4000/3000,0,.4,0,0,.9,18/37,32/150,0,0,.1,15/37,44/150,0,0,0,0,.2,.2,0,0,18/37,14/150,18/37,135/150]
    second=list(first)
    second[5:11]=[.2,.75,18/37,36/150,.5,5/50]
    vectors=[features(first,first),features(second,first)]
    extra='const expectedFeatures='+json.dumps(vectors)+';\n'+(HERE/'command_checks.js').read_text()
    result=check_logic(OUT,source,extra,command=True)
    assert len(result['isolatedFactoryChoices'])==17
    save(OUT/'lock.json',dict(package=sha(BOT),first=sha(T4ROOT/'T4.wz'),model=sha(OUT/'model.json'),data=sha(OUT/'training.npz'),
        opponent=sha(SK/'bfc_trainer.js'),mp=sha(MP),map=sha(FIX/'maps/2c-RO_1v1Full_FIX.wz'),tests=sha(HERE/'command_checks.js'),minutes=90))
    print(sha(BOT),result)
def preflight():
    check_inputs()
    lock=read(OUT/'lock.json')
    for p,k in [(BOT,'package'),(OUT/'model.json','model'),(OUT/'training.npz','data'),(SK/'bfc_trainer.js','opponent'),
                (MP,'mp'),(FIX/'maps/2c-RO_1v1Full_FIX.wz','map'),((INITIAL/'source-v1' if OUT==INITIAL else HERE)/'command_checks.js','tests')]:assert sha(p)==lock[k]
    with zipfile.ZipFile(BOT) as z:assert z.read(ENTRY)==source().encode() and z.testzip() is None
    assert read(OUT/'logic.json')['ready']
def play():
    preflight()
    assert OUT!=INITIAL
    subprocess.run(['wsl.exe','-d','Ubuntu-24.04','--exec','/bin/true'],check=True)
    assert not list(OUT.glob('game*/launch.json'))
    def one(i):
        time.sleep((i-1)*6.5)
        return game(OUT,i,BOT,'original',entrypoint='t4.js')
    with cf.ThreadPoolExecutor(max_workers=N) as pool:rows=list(pool.map(one,range(1,N+1)))
    save(OUT/'results.json',rows)
if __name__=='__main__':{'prepare':prepare,'play':play}[sys.argv[1]]()