"""Compile the exact pinned WZ 4.7 BFC intelligence modules and T3 policy into isolated bots."""
from pathlib import Path
import json,hashlib,zipfile,subprocess,re,os,sys,shutil,uuid,time
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
ROOT=PROJECT.parent/'t3-bot'
FIX=Path('C:/llama/install/wz/fixture')
SK=FIX/'multiplay/skirmish'
RUN=ROOT/'generation2-90'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,obj):
    tmp=path.with_suffix('.partial')
    tmp.write_text(json.dumps(obj,separators=(',',':'),allow_nan=False),encoding='utf8')
    os.replace(tmp,path)
def check():
    assert {str(p.relative_to(SK)):sha(p) for p in SK.rglob('*') if p.is_file()}==read(ROOT/'opponent-checksums.json')
    assert sha(ROOT/'brain/candidate/bot.wz')=='238a5fcdf2ebbc2750cc807ae6be704fecea0d427408b11ec6bc0e9b522ee00a'
    c=read(FIX/'tests/test.json')
    assert c['challenge']['map']=='RO_1v1Full_FIX' and c['player_1']['ai'].endswith('/bfc_trainer.js')
    assert c['player_1']['difficulty']=='Medium'
def edit(s,a,b):
    if s.count(a)!=1:raise ValueError((a,s.count(a)))
    return s.replace(a,b)
def compile_js(models,stage,teacher=False,explore=True):
    check()
    p=read(ROOT/'brain/candidate/model.json')['params']
    config=dict(encoder=dict(w=p['encoder.weight'],b=p['encoder.bias']),stage=stage,teacher=teacher,
                explore=explore,**models)
    main=(SK/'bfc_trainer.js').read_text(encoding='utf8')
    # Inline the reviewed modules, so each archive is independent of the other player.
    def inline(m):
        name=m[1]
        return '\n;\n'+(SK/'bfc_trainer'/name).read_text(encoding='utf8')+'\n;\n'
    main=re.sub(r'include\(_PATH \+ "(.*?\.js)"\)',inline,main)
    main=edit(main,'function dumbState() {','function g2baseState() {')
    main=re.sub(r'\b(orderDroidObj|orderDroidLoc|orderDroidBuild|orderDroid)\(',r'g2order(\1,',main)
    main=main.replace('buildDroid(','g2make(').replace('pursueResearch(','g2study(')
    if not teacher:
        main=main.split('const mainList =')[0]
        main=edit(main,'enumStruct(enemy).filter(i => propulsionCanReach("wheeled01", home.x, home.y, i.x, i.y)).map',
                 'enumStruct(i).filter(i => propulsionCanReach("wheeled01", home.x, home.y, i.x, i.y)).map')
        main=edit(main,'var enoughHealthyBorg = weaponTeam.filter','var enoughHealthyBorg = !weaponTeam.some(u=>u.propulsion==="CyborgLegs") || weaponTeam.filter')
        main=edit(main,'attack(droid, -odd, undefined, mode())',
            'const chosen=g2mode(droid,stat,mode()); if(chosen===-1)return retreat(droid,odd,5); attack(droid,-odd,undefined,chosen)')
        a=main.index('case SCHEMA_MORTAR:',main.index('var antiTankToomuch'))
        b=main.rindex('break',0,a)
        main=main[:b]+'weap=g2weapon(weap,antiTankCount,antiCyborgTeam,enemyTankTeam,enemyCyborgTeam);\n        '+main[b:]
        main=edit(main,'max(research, i => priorityResearch(i.id)).id','max(research, i => g2priority(i.id)).id')
        main=main.replace('chat(ALL_PLAYERS, event.name)','g2emit("TECHSHIFT",[gameTime,event.name])')
        main=main.replace('chat(ALL_PLAYERS,"Laser Satellite Effect:"+cost2)','g2emit("LASER",[gameTime,cost2])')
        main+='\nfunction eventStartLevel(){setTimer("g2tick",500);}\n'
    # Event hooks preserve the teacher's own choices, defaults and timer offsets.
    main+='\nfunction dumbState(){g2baseState();g2snapshot();}\n'
    return 'const G2='+json.dumps(config,separators=(',',':'),allow_nan=False)+';\n'+main+'\n;\n'+(HERE/'controller.js').read_text(encoding='utf8')
def package(folder,models,stage,explore=True):
    folder.mkdir(parents=True,exist_ok=True)
    js=compile_js(models,stage,explore=explore)
    (folder/'rbot3.js').write_text(js,encoding='utf8',newline='\n')
    subprocess.run(['node','--check',str(folder/'rbot3.js')],check=True)
    with zipfile.ZipFile(folder/'bot.wz','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('multiplay/skirmish/rbot3.js',js)
        z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'T3 Generation 2','js':'rbot3.js'}}))
    return folder/'bot.wz'
def wsl(p):return '/mnt/c/'+p.resolve().as_posix()[3:]
def game(folder,idx,bot,opponent,entrypoint='rbot3.js',on_event=None):
    check()
    assert entrypoint in ('rbot3.js','t4.js')
    with zipfile.ZipFile(bot) as z:
        assert 'multiplay/skirmish/'+entrypoint in z.namelist()
    slot=folder/f'game{idx:02d}'
    if (slot/'native.json').exists():
        r=read(slot/'native.json')
        assert r['bot']==sha(bot) and r['opponent']==opponent
        return r
    slot.mkdir(exist_ok=True,parents=True)
    job=Path('C:/llama/wz-runs')/('external-'+uuid.uuid4().hex)
    job.mkdir()
    shutil.copyfile(bot,job/'bot.wz')
    name='bfc_trainer.js'
    if opponent!='original':
        if opponent=='teacher':
            name='Parent.js'
            js=compile_js({},'teacher',teacher=True,explore=False)
            (job/'opponent.js').write_text(js,encoding='utf8',newline='\n')
        else:
            name='SelfPlay.js'
            old=Path(opponent)
            assert old.is_relative_to(ROOT)
            with zipfile.ZipFile(old) as z:
                (job/'opponent.js').write_bytes(z.read('multiplay/skirmish/rbot3.js'))
        assert (job/'opponent.js').stat().st_size < 2**21
        subprocess.run(['node','--check',str(job/'opponent.js')],check=True)
        save(job/'opponent.json',dict(script=name))
    info=dict(idx=idx,job=str(job),opponent=opponent,bot=sha(bot),opponent_js=sha(job/'opponent.js') if name!='bfc_trainer.js' else sha(SK/name))
    save(slot/'launch.json',info)
    cmd=['wsl.exe','-d','Ubuntu-24.04','--exec','/usr/bin/python3','-I','-u',wsl(PROJECT/'external_runner.py'),wsl(job),'--minutes=90']
    done=None
    with (job/'runner.log').open('w') as err,subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,
              encoding='utf8',errors='replace',creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        for line in proc.stdout:
            msg=json.loads(line)
            if on_event is not None and ('seconds' in msg or msg.get('running')):on_event(idx,msg)
            if msg.get('running'):print('Native start',idx,Path(opponent).parent.name if name=='SelfPlay.js' else opponent,flush=True)
            if msg.get('error'):raise RuntimeError((job,msg['error']))
            if msg.get('complete'):done=msg
        if proc.wait() or not done:raise RuntimeError((job,'no result'))
    save(job/'outcome.json',done)
    text=(job/'engine.log').read_text(errors='replace')
    result=json.JSONDecoder().raw_decode(text.rsplit('__REPORTextended__',1)[1])[0]
    a,b=result['playerData'][:2]
    assert a['ai']['scriptName']==entrypoint and b['ai']['scriptName']==name
    assert a['kills']==done['players'][0]['kills'] and result['game']['mapName']=='RO_1v1Full_FIX'
    assert (job/'match.wzrp').read_bytes()[:4]==b'WZrp' and sha(job/'bot.wz')==info['bot']
    outcome={'winner':1,'loser':-1,'contender':0,'draw':0}[a['usertype']]
    assert result['game']['gameLimit']==5400000
    assert outcome or done['seconds']>=5400
    info['limitMinutes']=90
    info.update(replay=sha(job/'match.wzrp'),outcome=outcome,seconds=done['seconds'],kills=a['kills'],lost=a['droidsLost'],
        structures=a['structureKills'],structures_lost=a['structuresLost'],built=a['droidsBuilt'],topics=a['researchComplete'])
    save(slot/'native.json',info)
    print('Completed',idx,outcome,info['kills'],info['lost'],info['structures'],flush=True)
    return info
