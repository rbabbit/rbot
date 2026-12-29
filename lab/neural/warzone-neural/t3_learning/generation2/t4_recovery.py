"""Standalone, frozen-weight T4 recovery benchmark. Existing match directories are read-only inputs."""
from t4_report import *
from t4_checks import check_logic

OUT=PROJECT.parent/'t4-recovery'
BOT4=OUT/'T4.wz'
BACKUP=PROJECT.parent/'t4-preserved'
RUNS=8

def baseline():
    check_gold()
    for p,h in read(BACKUP/'checksums.json').items():
        assert sha(T4ROOT/p)==sha(BACKUP/p)==h,p
    assert sha(T4PKG)=='52d8ddf1bf01e3114904bfd8d672e626e844d5942ef84ac2702bdde6ac06d14c'
    assert sha(T4ROOT/'T4.wz')=='4e0e272525129c1b7fea0306196ae6b5942546f267b170be56469c65ebade97d'
    with zipfile.ZipFile(T4PKG) as z:assert z.read(ENTRY).decode()==script()
    for folder in [T4ROOT,T4]:
        for row in read(folder/'T4-games.json'):
            assert sha(folder/f"replays/Game-{row['game']:02d}.wzrp")==row['replay']
    assert read(FIX/'tests/test.json')['challenge']['bases']==3
    assert read(FIX/'tests/test.json')['challenge']['techLevel']==1

def recovery_script():
    src=script()
    src=edit(src,(HERE/'t4_column.js').read_text().strip(),(HERE/'t4_recovery.js').read_text().strip())
    # Continue observing weapon changes after the opening decision. Do not reroll the strategy.
    src=edit(src,' if(chosen)return;\n const seen=enemies.filter', ' const seen=enemies.filter')
    src=edit(src,' if(gameTime<295000)return;',' if(chosen||gameTime<295000)return;')
    src=edit(src,'if(released){scouts=[];return;}','if(released||recovery){scouts=[];return;}')
    src=edit(src,'const rocketLine=!!rocketsSeen||!!offensive||!!rally;', 'const rocketLine=!!rocketsSeen||!!offensive||!!recovery;')
    src=edit(src,'  if(t4Column(army,enemies,inside))return;', '''  if(released&&!offensive&&!recovery){
   // An enemy can switch to rockets while a non-rocket attack is in progress.
   waveNumber++;offensive={peak:stamina(army),history:[],weak:0,engaged:false};
   mustering=false;
  }
  if(t4Column(army,enemies,inside))return;''')
    return src

def prep(OUT=OUT,make=recovery_script,tests="t4_recovery_checks.js"):
    BOT4=OUT/"T4.wz"
    baseline()
    OUT.mkdir(exist_ok=True)
    assert not list(OUT.glob('game*/launch.json'))
    src=make()
    with zipfile.ZipFile(T4ROOT/'T4.wz') as z:initial=z.read(ENTRY).decode()
    assert src.split(';\n',1)[0]==initial.split(';\n',1)[0]
    assert src.split('// Full-base engineering',1)[1]==initial.split('// Full-base engineering',1)[1]
    proof=coverage(src)
    assert proof==coverage(initial)==coverage(script())
    save(OUT/'capabilities.json',proof)
    (OUT/'t4.js').write_text(src,encoding='utf8',newline='\n')
    subprocess.run(['node','--check',str(OUT/'t4.js')],check=True)
    manifest={'AI':{'name':'T4 Recovery','js':'t4.js'}}
    with zipfile.ZipFile(BOT4,'w') as z:
        for key,val in [(ENTRY,src),(ENTRY[:-3]+'.json',json.dumps(manifest))]:
            z.writestr(zipfile.ZipInfo(key),val,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(BOT4) as z:
        assert z.read(ENTRY)==src.encode() and json.loads(z.read(ENTRY[:-3]+'.json'))==manifest and z.testzip() is None
    test=(HERE/tests).read_text()
    result=check_logic(OUT,make,test)
    assert result['ready'] and len(result['isolatedFactoryChoices'])==17
    save(OUT/'lock.json',dict(package=sha(BOT4),source=sha(OUT/'t4.js'),first=sha(T4ROOT/'T4.wz'),base=sha(T4PKG),
         network=read(T4/'lock.json')['network'],bfc=sha(SK/'bfc_trainer.js'),map=sha(FIX/'maps/2c-RO_1v1Full_FIX.wz'),
         engineData=sha(MP),minutes=90,tests=sha(HERE/tests)))
    print('Verified',sha(BOT4),result)

def run(OUT=OUT,make=recovery_script,RUNS=RUNS):
    BOT4=OUT/"T4.wz"
    baseline()
    assert read(OUT/'lock.json')['package']==sha(BOT4) and read(OUT/'logic.json')['ready']
    with zipfile.ZipFile(BOT4) as z:assert z.read(ENTRY).decode()==make()
    assert not list(OUT.glob('game*/launch.json'))
    def one(i):
        time.sleep((i-1)*3.5)
        return game(OUT,i,BOT4,'original',entrypoint='t4.js')
    with cf.ThreadPoolExecutor(max_workers=RUNS) as pool:
        results=list(pool.map(one,range(1,RUNS+1)))
    save(OUT/'results.json',results)

if __name__=='__main__':
    {'prep':prep,'run':run}[sys.argv[1]]()