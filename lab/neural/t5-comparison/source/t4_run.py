"""T4 is independent of the immutable three-win Bastion archive."""
from crown_final import *
import hashlib
T4ROOT=PROJECT.parent/'t4-bot'
T4=T4ROOT/'revision-2'
GOLD=T4ROOT/'original-wins'
ARCHIVE=GOLD/'T3-Cannon-Bastion.wz'
T4PKG=T4/'T4.wz'
ENTRY='multiplay/skirmish/t4.js'
PIN='3ee3e6fd3bea90695a06841a11998ddf7a29170c9754a0b184274f5a196582bc'
def check_gold():
    check()
    assert sha(ARCHIVE)==PIN==sha(PACKAGE)
    assert sha(SK/'bfc_trainer.js')==read(GOLD/'lock.json')['bfc']
    for p,h in read(GOLD/'sha256.json').items():assert sha(GOLD/p)==h
    for i in (5,7,8):
        r=read(GOLD/f'game{i:02d}/native.json')
        assert r['outcome']==1 and r['bot']==PIN and sha(GOLD/f'replays/Game-{i:02d}.wzrp')==r['replay']
    assert sha(MP)==read(GOLD/'lock.json')['stats']
def script():
    with zipfile.ZipFile(ARCHIVE) as z:original=z.read(JS).decode()
    src=original
    def change(a,b):
        nonlocal src
        src=edit(src,a,b)
    change('G2.teacher?"TEACH":"T3"','G2.teacher?"TEACH":"T4"')
    change('// T3 Cannon.','// T4 Cannon.')
    change('function fight(){',(HERE/'t4_column.js').read_text(encoding='utf8')+'\nfunction fight(){')
    change(' if(rebuildWave(army,enemies))return;', ''' const rocketLine=!!rocketsSeen||!!offensive||!!rally;
 if(rocketLine){
  if(t4Column(army,enemies,inside))return;
 }else{
 if(rebuildWave(army,enemies))return;''')
    change(' if((!W.length||W[14]>0)&&!released',' }\n if((!W.length||W[14]>0)&&!released')
    change('if(!W.length&&quiet()','if(!rocketLine&&!W.length&&quiet()')
    change('if(!released&&((!W.length&&readyGun','if(!rocketLine&&!released&&((!W.length&&readyGun')
    # On the north start a permanent guard could previously hide the rotation logic.
    change(' if((!W.length||W[15]>0)&&!released&&!(chosen&&posture===1)&&gameTime<1080000&&assignGuard(army,enemies))return;',
         ' if((!W.length||W[15]>0)&&!released&&!(chosen&&posture===1)&&(rocketLine||gameTime<1080000)&&assignGuard(army,enemies))return;')
    # Keep the two long research chains continuously in progress. Any free lab can
    # take Needle instead of waiting for the first building's queue to clear.
    change('const queue=hpv&&lab.id===labs[0].id?[...rail,...goals]:\n     hpv?[...core,...goals]:goals;',
       '''const priority=core.every(done)?rail:[];
  const damageStarted=done("R-Wpn-Cannon-Damage02");
  const essentials=["R-Struc-RepairFacility","R-Vehicle-Body05","R-Struc-Research-Upgrade02",
    "R-Struc-Factory-Upgrade01","R-Struc-Research-Upgrade03"];
  const early=damageStarted?["R-Wpn-Cannon-Damage03","R-Wpn-Cannon-Accuracy01"]: [];
  const queue=hpv?[...priority,...core,...goals]:[...essentials,...early,...goals];''')
    # Prevent both other labs from filling long queues while waiting for the
    # final early damage prerequisite. Reserve one slot for at most four seconds.
    change('function produce(){', 'let reserveUntil=0,reserveLab=0;\nfunction produce(){')
    change('const early=damageStarted?', """if(!damageStarted&&labs.length>=4&&essentials.slice(0,4).every(done)&&
     getResearch("R-Wpn-Cannon-Damage02",me).started){
   if(!reserveUntil){reserveLab=lab.id;reserveUntil=gameTime+4000;}
   if(lab.id===reserveLab&&gameTime<reserveUntil)continue;
  }
  const early=damageStarted?""")
    change('const hpv=done("R-Wpn-Cannon4AMk1");','''const hpv=done("R-Wpn-Cannon4AMk1");
 const needleReady=!done("R-Wpn-RailGun01")&&done("R-Wpn-Cannon-Damage07")&&
   done("R-Wpn-Cannon-Accuracy02")&&done("R-Struc-Research-Upgrade07")&&hpv;''')
    change('if(funds<80)break;','if(funds<80&&!needleReady)break;')
    change('if(!done(k)&&g2study(lab,k)){funds-=85;break;}',
      '''if(funds<80&&k!=="R-Wpn-RailGun01")break;
   if(!done(k)&&g2study(lab,k)){
    g2emit("LAB",[gameTime,lab.id,k,funds]);funds-=85;break;
   }''')
    # Never suppress fresh rail production just because the older screen target is unmet.
    change('if(chosen&&lineCount>=','if(chosen&&!anti.some(available)&&lineCount>=')
    # A second gate raid must not strip the reforming army of its escort.
    change('if(!dispatched&&pressure.length>=12','if(!dispatched&&!mustering&&pressure.length>=12')
    assert src.split(';\n',1)[0]==original.split(';\n',1)[0]
    assert src.split('// Full-base engineering',1)[1]==original.split('// Full-base engineering',1)[1]
    return src
def build():
    check_gold()
    T4.mkdir(exist_ok=True)
    assert not list(T4.glob('game*/launch.json'))
    src=script()
    proof=coverage(src)
    assert coverage((GOLD/'rbot3.js').read_text(encoding='utf8'))==proof
    save(T4/'capabilities.json',proof)
    (T4/'t4.js').write_text(src,encoding='utf8',newline='\n')
    subprocess.run(['node','--check',str(T4/'t4.js')],check=True)
    with zipfile.ZipFile(T4PKG,'w',zipfile.ZIP_DEFLATED) as z:
        for path,value in ((ENTRY,src), (ENTRY[:-3]+'.json',json.dumps({'AI':{'name':'T4','js':'t4.js'}}))):
            z.writestr(zipfile.ZipInfo(path),value,compress_type=zipfile.ZIP_DEFLATED)
    result=dict(package=sha(T4PKG),script=sha(T4/'t4.js'),original=PIN,opponent=sha(SK/'bfc_trainer.js'),
        network=hashlib.sha256(src.split(';\n',1)[0].encode()).hexdigest(),engineData=sha(MP),minutes=90)
    save(T4/'lock.json',result)
    print(result)
def matches():
    check_gold()
    assert read(T4/'lock.json')['package']==sha(T4PKG)
    with zipfile.ZipFile(T4PKG) as z:
        assert z.read(ENTRY)==script().encode() and z.testzip() is None
        assert json.loads(z.read(ENTRY[:-3]+'.json'))=={'AI':{'name':'T4','js':'t4.js'}}
    assert read(T4/'logic.json')['ready'] and not list(T4.glob('game*/launch.json'))
    def one(i):
        time.sleep((i-1)*3.5)
        return game(T4,i,T4PKG,'original',entrypoint='t4.js')
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        rows=list(pool.map(one,range(1,9)))
    save(T4/'results.json',rows)
if __name__=='__main__':
    if sys.argv[1]=='build':build()
    elif sys.argv[1]=='play':matches()
