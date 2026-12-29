"""Package existing results and evidence without starting any matches."""
from t4_report import *
from t4_checks import check_logic

def tm(t):
    if t is None:return '–'
    m,s=divmod(int(t),60)
    return f'{m}:{s:02d}'
def build_report(old,first,current):
    lines=['# T4 vs BFC Trainer Rox','',
           'Warzone 2100 4.7.0 on RO_1v1Full_FIX, full bases, T1, Medium. The cannon bot started north and BFC started south. The match limit was 90 game minutes. All three sets used different seeds. The samples are small and do not establish a lasting win rate.','',
           '| Bot | Won | Lost | Drawn | Units killed | Units lost | Kills per loss | Enemy structures destroyed |',
           '|---|---:|---:|---:|---:|---:|---:|---:|']
    sets=[('T3 Bastion',old),('T4 first build',first),('T4 revision 2',current)]
    for name,rows in sets:
        x=aggregate(rows)
        lines.append(f"| {name} | {x['wins']} | {x['losses']} | {x['draws']} | {x['kills']} | {x['lost']} | {x['exchange']} | {x['buildings']} |")
    lines+=['','## What distinguished the three T3 wins','',
        'All nine games used the exact Bastion package. Game 1 in the previous series used a different build, Crown, and is excluded here. All nine produced 15 trucks, a 29-tile line with six gate tiles and five repair centres. The defence was ready at 1:38.5 and all five centres at 2:26.5. These features were present in every loss too.','',
        '| T3 game | Result | Push | Assault Cannon tanks completed by launch | Units at +120 s, T3 / BFC | Units at +180 s, T3 / BFC | BFC structures destroyed |',
        '|---|---|---:|---:|---:|---:|---:|']
    for r in old:
        lines.append(f"| {r['game']} | {r['result']} | {tm(r['pushSec'])} | {r['launchTanksAssault']} | {r['units120']} / {r['enemy120']} | {r['units180']} / {r['enemy180']} | {r['structures']} |")
    lines+=['',
        '- Game 5 turned around during the third minute of the push. Blue T3 held at 79 units while pink BFC fell from 125 to 70. T3 destroyed 36 buildings. It had launched before Assault Cannon tanks came off the line, so waiting longer was not essential in every win.',
        '- Games 7 and 8 launched after the APFSDS Mk3 damage upgrade and Autoloader Mk2 were complete. They had already produced 21 and 15 Assault Cannon tanks. Their attacks broke the opposing army fastest. The six losses all launched before both upgrades and before an Assault Cannon tank had finished.',
        '- Three minutes after the push, T3 led in unit count in every win and trailed in every loss. The counts include constructors and support units. They describe the outcome of an engagement. The bot cannot use the future counts to decide when to launch.',
        '- All three wins came before Needle Gun research finished. None recorded a tactical neural override. The results do not establish that learning, repairs or any individual upgrade caused the wins.',
        '','## Changes and comparison','',
        'T4 has its own manifest and t4.js entry point. It keeps the original network weights, opening, factory-side repair crew, defensive line, column movement, flanking and unit designs. The original T3 package and winning replays remain byte-for-byte copies. No match here updated the network.',
        '',
        'The earlier guard could launch on numbers while weapons were still upgrading. The original northern rocket response also skipped the regroup routine when the movement network was inactive. T4 watches the condition of the force in contact, gives retreating units a gate route, and lets the army assemble for a second attack. Any idle lab can now pick up Needle when its prerequisites are complete. The old production limit no longer blocks rail designs just because the cyborg target is unmet.',
        '',
        'All eight first-build launches used a shortcut that mistook a small visible group for a weak enemy. Revision 2 removed it. The revised decision rejected all eight recorded early states in an isolated test. It checks completed upgrades, the healthy force, its weapon mix and threats near the gates. A recovery push uses a separate threshold for reassembled units. The fallback for a stalled research path requires sustained unit-cap pressure.','',
        '## T4 revision 2 matches','',
        '| Game | T4 / BFC | Result | Time | First push | Launch decision | Regroups | Kills / losses | Buildings destroyed | Needle tanks completed |',
        '|---|---|---|---:|---:|---|---:|---:|---:|---:|']
    for r in current:
        i=r['game']
        lines.append(f"| [{i}](replays/Game-{i:02d}.wzrp) | {r['colour']} / {r['bfc']} | {r['result']} | {tm(r['seconds'])} | {tm(r['pushSec'] or None)} | {r['launch'].split()[-1]} | {r['regroup']} | {r['kills']} / {r['lost']} | {r['structures']} | {r['needleComplete']} |")
    lines+=['','## Research, repairs and recovery','',
            '| Build | Games with Needle researched | Needle tank orders | Needle tanks completed | Needle cyborgs completed | Units healed | Regroups / rallies |',
            '|---|---:|---:|---:|---:|---:|---:|']
    for label,rows in sets:
        x=aggregate(rows)
        lines.append(f"| {label} | {x['needle']} of {len(rows)} | {sum(r['needleOrders'] for r in rows)} | {x['completed']} | {sum(r['cyborgRail'] for r in rows)} | {x['healed']} | {x['regroups']} / {x['rallies']} |")
    lines+=['',
       'Healing counts each unit once per game when its health rose between consecutive snapshots within two tiles of the same completed repair centre. The check excludes automatic and mobile repairs. A rally means the bot reached its regroup condition. It does not prove the follow-up attack succeeded.',
       '','## Evidence and scope','',
       'The checks compare replay orders, native builds, research completion, individual repair observations and final engine scores. They verify the map, player slots, opponent checksums, package, distinct seeds and decision probabilities. Synthetic eligibility tests cover ten tank weapons and seven cyborg choices. The tests do not establish that every component finished in a match.',
       '',
       'The T3 audit CSV and both T4 CSV files record timings and outcomes for individual games. Push and research times use seconds. The native JSON detail uses milliseconds. The package includes no saved games. No live service, opponent or Android app was changed.',
       '',
       'Only this map, start and opponent were tested. The earlier game logs and replays are archived independently. The source archive includes the launch scripts, fixture, matched raw logs and verification records. It requires the original external Warzone engine and WSL environment.',
       '',
       f"- T3 Bastion SHA-256 `{PIN}`",
       f"- T4 revision 2 SHA-256 `{sha(T4PKG)}`",
       f"- BFC script SHA-256 `{sha(SK/'bfc_trainer.js')}`"]
    i=lines.index('## What distinguished the three T3 wins')
    lines[i:i]=[
      'Keep the [first T4](../T4.wz) as the best observed result, with the visibility issue described below. The [second T4](T4.wz) fixes that issue and is a separate candidate. Use only one at a time. Both use the same in-game name. One win separates them, with different seeds. The results do not establish which is stronger over time.',
      '', 'The [three original wins](../Original-Wins.zip) are separately archived. [T4 game 3](../replays/Game-03.wzrp) shows the fastest win in the first batch. Purple T4 played orange BFC.', '']
    i=lines.index('## T4 revision 2 matches')
    matchrows=['## T4 first build matches','',lines[i+2],lines[i+3]]
    for r in first:
        j=r['game']
        matchrows.append(f"| [{j}](../replays/Game-{j:02d}.wzrp) | {r['colour']} / {r['bfc']} | {r['result']} | {tm(r['seconds'])} | {tm(r['pushSec'])} | {r['launch'].split()[-1]} | {r['regroup']} | {r['kills']} / {r['lost']} | {r['structures']} | {r['needleComplete']} |")
    lines[i:i]=matchrows+['']
    recovered=[r for r in first+current if r['regroup']]
    assert len(recovered)==8 and all(r['result']=='Loss' and r['structures']==0 for r in recovered)
    assert [r['game'] for r in recovered if r['waves']>1]==[8]
    i=lines.index('## Evidence and scope')
    lines[i:i]=['## Where recovery still fails','',
      'Across both T4 builds, all eight regrouping games ended in losses with zero enemy buildings destroyed. Only game 8 of revision 2 launched a second attack. In the other three revision 2 rallies, the highest observed counts of healthy fighters were 49, 33 and 51. Each was below the 60 needed for a second attack. The retreat order works, but the bot rarely rebuilds enough strength to come back. A retreat was triggered by trouble in the first place, so these matches cannot show whether retreating caused a loss.',
      '', 'T4 completed more Needle tanks. That did not turn the late games into wins. All seven T4 victories finished before Needle research completed.','']
    lines.append(f"- T4 first build SHA-256 `{sha(T4ROOT/'T4.wz')}`")
    (T4/'Audit.md').write_text('\n'.join(lines)+'\n',encoding='utf8')


def export():
    check_gold()
    assert check_logic()['ready']
    first=read(T4ROOT/'T4-games.json')
    current=read(T4/'T4-games.json')
    old=read(T4/'Bastion-audit.json')
    assert len({r['seed'] for r in old+first+current})==25
    assert len({r['replay'] for r in old+first+current})==25
    assert sha(T4ROOT/'First-evaluation.zip')=='3e72a3a6c68131b9a5b4600cac6faaf39642c18424491c0b1d7b4aa6fcc409e8'
    assert sha(T4ROOT/'T4.wz')=='4e0e272525129c1b7fea0306196ae6b5942546f267b170be56469c65ebade97d'
    assert sha(T4PKG)=='52d8ddf1bf01e3114904bfd8d672e626e844d5942ef84ac2702bdde6ac06d14c'
    assert script().encode()==(T4/'t4.js').read_bytes()
    for root,batch in [(T4ROOT,first),(T4,current)]:
        lock=read(root/'lock.json')
        assert lock['package']==sha(root/'T4.wz') and lock['network']==read(T4/'lock.json')['network']
        with zipfile.ZipFile(root/'T4.wz') as z:
            assert z.read(ENTRY)==(root/'t4.js').read_bytes()
            assert json.loads(z.read(ENTRY[:-3]+'.json'))=={'AI':{'name':'T4','js':'t4.js'}}
        for r in batch:
            i=r['game']
            n=read(root/f'game{i:02d}/native.json')
            assert n['replay']==r['replay']==sha(root/f'replays/Game-{i:02d}.wzrp')
            assert n['bot']==lock['package'] and n['opponent_js']==sha(SK/'bfc_trainer.js')
            assert n['outcome']=={'Win':1,'Draw':0,'Loss':-1}[r['result']]
    build_report(old,first,current)
    mapfile=FIX/'maps/2c-RO_1v1Full_FIX.wz'
    original=T4ROOT/'Original-Wins.zip'
    games=T4ROOT/'T4-Replays.zip'
    full=T4ROOT/'Source-and-results.zip'
    def archive(p):return zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=4)
    files={k:v for k,v in read(GOLD/'sha256.json').items() if not k.endswith('.zip')}
    files['maps/'+mapfile.name]=sha(mapfile)
    with archive(original.with_suffix('.tmp')) as z:
        for name in files:z.write(mapfile if name.startswith('maps/') else GOLD/name,name)
        z.writestr('sha256.json',json.dumps(files,indent=2))
    with zipfile.ZipFile(original.with_suffix('.tmp')) as z:
        assert all(hashlib.sha256(z.read(k)).hexdigest()==h for k,h in files.items())
    original.with_suffix('.tmp').replace(original)
    with archive(games) as z:
        z.write(mapfile,'maps/'+mapfile.name)
        for folder,label in [(T4ROOT,'T4'),(T4,'revision-2')]:
            for r in read(folder/'T4-games.json'):
                name=f"Game-{r['game']:02d}.wzrp"
                z.write(folder/'replays'/name,label+'/replays/'+name)
            z.write(folder/'T4-games.csv',label+'/T4-games.csv')
    with archive(full) as z:
        def local(p):z.write(p,p.relative_to(PROJECT.parent).as_posix())
        for p in HERE.iterdir():
            if p.suffix in ('.js','.py'):local(p)
        for p in [PROJECT/'external_runner.py',PROJECT/'AGENTS.md',PROJECT.parent/'AGENTS.md',
                  PACKAGE,ROOT/'opponent-checksums.json',ROOT/'brain/candidate/bot.wz',CROWN/'fit.json',TRAIN/'initial.json']:
            local(p)
        for p in FIX.rglob('*'):
            if p.is_file() and p.suffix in ('.js','.gdb','.json','.wz'):
                z.write(p,'fixture/'+p.relative_to(FIX).as_posix())
        for p in GOLD.rglob('*'):
            if p.is_file():local(p)
        for p in T4ROOT.iterdir():
            if p.is_file() and (p.suffix in ('.js','.json','.wz','.csv') or p in (original,T4ROOT/'First-evaluation.zip')):local(p)
        for p in T4ROOT.glob('game*/decisions.json'):local(p)
        for p in (T4ROOT/'replays').glob('*.wzrp'):local(p)
        for p in T4.rglob('*'):
            if p.is_file() and p.suffix in ('.js','.json','.wz','.csv','.md','.wzrp'):local(p)
        for r in read(T4/'results.json'):
            for name in ['engine.log','t4.0.log','outcome.json']:
                z.write(Path(r['job'])/name,f"logs/revision-2/game{r['idx']:02d}/"+name)
    targets=[original,games,full,T4ROOT/'First-evaluation.zip',T4ROOT/'T4.wz',T4PKG]
    for p in targets:
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
        print(p.name,p.stat().st_size)
    save(T4ROOT/'checksums.json',{p.relative_to(T4ROOT).as_posix():sha(p) for p in targets+[T4/'Audit.md']})

if __name__=='__main__':export()