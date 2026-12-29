"""Pinned T3 Cannon Field plus the truck opening. Never modify the opponent or parent."""
from field_run import *
NEW=ROOT/'generation2-cannon-trucks-v2'
TRUCKS=NEW/'T3-Cannon-Trucks.wz'
PARENT=FIELD/'T3-Cannon-Field.wz'
JS='multiplay/skirmish/rbot3.js'
def assemble():
    baseline()
    assert sha(PARENT)==read(FIELD/'lock.json')['candidate']=='85a76bc424c654e675fb229d96061d3d7b1a98a8cbb4e67d9ff7735e8eb50048'
    assert not get_cfg(PARENT)['training']
    with zipfile.ZipFile(PARENT) as z:
        source=z.read(JS).decode()
    # One owner of all constructor production, movement and site reservations.
    def cut(a,b):
        nonlocal source
        start=source.index(a)
        source=source[:start]+source[source.index(b,start):]
    cut('    //Truck\n','    //Repair\n')
    cut('    if (structurePend && countDroid(DROID_CONSTRUCT,me)','\n')
    cut('var dumbStateDaemon_pathfindStart','var ptime = 0')
    source=edit(source,'    dumbStateDaemon()','')
    cut('function buildAt(pos,struct,truckTeam,limit=Infinity)','function haveOil(')
    cut('function buildOil(truckTeam)','function eventStartLevel()')
    source=source[:source.index('function fcBuild(idle)')]
    source=edit(source,'function eventAttacked(victim, attacker) {',
        '''function eventAttacked(victim, attacker) {
    if (victim && victim.player===me) crewHit(victim);
    if (!attacker || !attacker.weapons || !attacker.weapons.length) return;''')
    source=edit(source,'if ((!weap.FireOnMove)', 'if (weap && (!weap.FireOnMove)')
    source=edit(source,'dumbState();dumbProduction();dumbResearch();dumbTank();dumbTruck();dumbComm();',
        'dumbState(); crewTick(); dumbResearch(); dumbTank(); dumbComm();')
    source=edit(source,'const buildable=builders.filter(d=>!truckBusy(d));',
        'const buildable=crew.released ? builders.filter(d=>!truckBusy(d)) : [];')
    source=edit(source,'if(tech.length&&enumStruct','if(crew.released&&tech.length&&enumStruct')
    source=edit(source,'if(taken.has(p.y*mapWidth+p.x)', 'if(crewReserved(p)||taken.has(p.y*mapWidth+p.x)')
    source=edit(source,'function g2priority(k){','''function g2priority(k){
    if(!crew.released && ["R-Defense-HardcreteGate","R-Defense-HardcreteWall","R-Defense-WallTower02"].includes(k))return 900;''')
    source=edit(source,'const q=factory.filter(structureIdle)','const q=factory.filter(f=>structureIdle(f)&&!crew.queued.has(f.id))')
    source+='\n;\n'+(HERE/'trucks.js').read_text(encoding='utf8')
    NEW.mkdir(exist_ok=True)
    if TRUCKS.exists():
        with zipfile.ZipFile(TRUCKS) as z:
            if z.read(JS)==source.encode():return TRUCKS
        assert not list(NEW.glob('game*/launch.json')), 'Create a new revision folder before changing a tested archive'
    (NEW/'rbot3.js').write_text(source,encoding='utf8',newline='\n')
    subprocess.run(['node','--check',str(NEW/'rbot3.js')],check=True)
    with zipfile.ZipFile(TRUCKS,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(JS,source)
        z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'T3 Cannon Trucks','js':'rbot3.js'}}))
    print('T3',sha(TRUCKS),'BFC',sha(SK/'bfc_trainer.js'))
    return TRUCKS

def play(other=False):
    bot=assemble()
    if other:
        assert read(NEW/'game01/launch.json')['bot']==sha(bot)
    else:
        from truck_report import inspect_game, publish
        first=inspect_game(game(NEW,1,bot,'original'))
    lock=threading.Lock()
    start=0.0
    def run_one(n):
        nonlocal start
        if not (NEW/f'game{n:02d}'/'native.json').exists():
            with lock:
                time.sleep(max(0,start-time.monotonic()))
                start=time.monotonic()+3.5
        row=game(NEW,n,bot,'original')
        return row if other else inspect_game(row)
    with cf.ThreadPoolExecutor(max_workers=7 if other else 8) as pool:
        results=list(pool.map(run_one,range(2,11)))
    if not other:publish([first]+results)
if __name__=='__main__':
    if sys.argv[1]=='build':assemble()
    elif sys.argv[1]=='pilot':game(NEW,1,assemble(),'original')
    elif sys.argv[1]=='play':play()
    elif sys.argv[1]=='remaining':play(True)