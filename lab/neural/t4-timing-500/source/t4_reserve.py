"""Targeted retest for an observed reduction in reserve requirements on repeated retreats."""
from t4_recovery_audit import *
TEST=OUT/'reserve'
COUNT=3
def reserve_script():
    src=recovery_script()
    # Keep the high-water mark of committed strength across the whole match.
    src=edit(src,'let offensive=null,rally=null,recovery=null,','let committedPeak=0,offensive=null,rally=null,recovery=null,')
    src=edit(src,'a.peak=Math.max(a.peak,hp);','a.peak=Math.max(a.peak,hp);\n  committedPeak=Math.max(committedPeak,a.peak);')
    src=edit(src,'recovery={peak:a.peak,','recovery={peak:committedPeak,')
    src=edit(src,'const target=clamp(Math.ceil(.55*a.previous),48,68);',
     '''// Restore most of the first army even after repeated fights.
  // Make the production ceiling attainable after lost factories or a cap change.
  const target=Math.min(a.capacity,clamp(Math.ceil(.80*a.previous),80,104));''')
    src=edit(src,'previous:recovery?recovery.peak:0,','''capacity:Math.max(1,getDroidLimit(me)-enumDroid(me).filter(d=>!guns(d)||!d.canHitGround||d.isVTOL).length-5),
   previous:recovery?recovery.peak:0,''')
    src=edit(src,'  if(a.home<reserve','  if(a.restored<12000||a.home<reserve')
    src=edit(src,'   previous:recovery?', '''   restored:recovery?gameTime-recovery.rested:0,
   previous:recovery?''')
    src=edit(src,'    rally=null;mustering=false;', '    recovery.rested=gameTime;\n    rally=null;mustering=false;')
    # Rockets can reach past short-range cannons behind the wall. Form up
    # closer to a threatened sector, while leaving the return lanes open.
    src=edit(src,'  const p=side>0?{x:lane,y:wallY-3*sign}:\n      {x,y:wallY-sign*(2+Math.floor(d.id/42)%5)};',
    '''  const cover=target&&sideOfWall(target)<11;
  const rank=cover?1+Math.floor(d.id/42)%3:2+Math.floor(d.id/42)%5;
  const p=side>0?{x:lane,y:wallY-3*sign}:{x,y:wallY-sign*rank};''')
    return src

def check_prior():
    assert sha(BOT4)=='75971725969dd712fc4b5d2e272ec2670d1092374ec5329d4575588eb2f8e55d'
    tests=(HERE/'t4_reserve_checks.js').read_text()
    recorded=[]
    for r in read(OUT/'games.json'):
        folder=OUT/f"game{r['game']:02d}"
        seen=0
        for t,reason,state in read(folder/'decisions.json')['assessed']:
            seen=max(seen,state['previous'])
            if reason=='reformed':
                recorded.append(dict(state,previous=seen,capacity=130,restored=12000))
    assert len(recorded)==11
    # Also reject them with the rest period already over, isolating strength.
    check_logic(TEST,reserve_script,tests+'\nfor(const a of '+json.dumps(recorded)+')assert.equal(columnRox.t4Ready(a),"");')
    print('Rejected all 11 recorded understrength follow-up launches')
if __name__=='__main__':
    command=sys.argv[1]
    if command=='prep':
        prep(TEST,reserve_script,'t4_reserve_checks.js')
        check_prior()
    elif command=='run':
        check_prior()
        run(TEST,reserve_script,COUNT)
    elif command=='verify':
        verify(TEST,reserve_script,COUNT)
        old=read(OUT/'games.json')
        for r in read(TEST/'games.json'):
            assert all(r['replay']!=a['replay'] and r['seed']!=a['seed'] for a in old)