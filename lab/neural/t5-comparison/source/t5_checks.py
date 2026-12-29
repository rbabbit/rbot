"""Fail closed on a modified fixture, lost options, or divergence between JS and the learner."""
from t5_learning import *
import tempfile
from timing_train import check,baseline,MP,ORIGINAL,SK,FIX,archived,check_logic
def run_checks():
    baseline();check()
    config=read(BASE/'run.json')
    assert not __debug__ is False
    assert config['base']==sha(ORIGINAL) and config['opponent']==sha(SK/'bfc_trainer.js')
    assert config['stats']==sha(MP) and config['fixture']==sha(FIX/'tests/test.json')
    assert config['map']==sha(FIX/'maps/2c-RO_1v1Full_FIX.wz')
    assert config['code']==sha(HERE/'timing.js')
    assert sha(HERE/'timing_train.py')==sha(PROJECT.parent/'t4-timing-500/source/timing_train.py')
    assert sha(PROJECT/'external_runner.py')==sha(PROJECT.parent/'t4-timing-500/source/external_runner.py')
    checkpoint=read(BASE/'identity.json')
    assert checkpoint['through']==156 and sha(BASE/'T4.wz')==checkpoint['bot'] and sha(BASE/'network.json')==checkpoint['params']
    state=begin();timing=state['timing']['net']
    assert timing==read(BASE/'network.json')
    with zipfile.ZipFile(BASE/'T4.wz') as z:assert z.read(ENTRY).decode()==source(arrays(timing),0)
    candidate=compile5(timing,state['extra'],0)
    assert coverage(candidate)==coverage(archived())
    # Only credit a combatant actually dispatched to a facility, never base return.
    start=candidate.index('send[d.id]&&g2order(orderDroid,d,DORDER_RTR)')
    end=candidate.index('g2emit("RTB",[gameTime,d.id,d.health,g2Low])',start)
    assert candidate.count('t5Plan.used("repair"')==1 and 't5Plan.used("repair"' in candidate[start:end]
    subprocess.run(['node','--check','-'],input=candidate,encoding='utf8',check=True)
    with tempfile.TemporaryDirectory() as td:
        pack5(Path(td),candidate,'T4')
        logic=check_logic(Path(td),lambda:candidate,timing=True)
        assert logic['ready'] and len(logic['isolatedFactoryChoices'])==17
    # Same JS from the package. Independent test inputs, never mixed with matches.
    pre='''let gameTime=0;const me=0,crew={released:false,jobs:new Map()};
const getResearch=()=>({done:false}),P=[],U=[],g2emit=(k,v)=>(k==="T5P"?P:U).push(v);
'''
    test='''
for(let j=0;j<100;j++){
 gameTime+=50000;
 t5Plan.sense(Array.from({length:24},(_,a)=>Math.sin(j+a)));
 for(const k of Object.keys(t5Brain.period)){
   const a=t5Plan.pick(k);
   if(t5Plan.pick(k)!==a)throw Error("unstable action");
   t5Plan.used(k,[1]);t5Plan.used(k,[2]);
 }
 if(j===0){if(P.length||U.length)throw Error("early change");crew.released=true;}
}
console.log(JSON.stringify([P,U]));
'''
    js=pre+candidate[candidate.index('const t5Brain='):candidate.index('const cannonTree=')]+test
    proc=subprocess.run(['node','-'],input=js,text=True,capture_output=True,check=True)
    p,u=json.loads(proc.stdout)
    choices=valid(state['extra'],p,u,0)
    assert len(choices)==len(PERIOD)*99 and all({a for key,a,_,_ in choices if k==key}=={0,1,2} for k in PERIOD)
    # Test optimizer and timing against two archived training trajectories in memory.
    examples=[]
    for i in (139,140):
        d=PROJECT.parent/f't4-timing-500/game{i:02}'
        r=read(d/'verified.json')
        seq=read(d/'timing.json')['decisions']
        examples.append((dict(r,phase='train',label='T5'),seq,choices[i%2::2]))
    scratch=copy.deepcopy(state)
    scratch['timing']=read(PROJECT.parent/'t4-timing-500/checkpoints/132/state.json')
    fitted,report=train(scratch,examples)
    assert all(report['heads'][k]['meanChange']>0 for k in PERIOD)
    assert state==begin()
    return dict(fallback=checkpoint,logic=logic,simulated=len(choices),coverage=coverage(candidate),engineData=config['stats'],
        fixture=config['fixture'],opponent=config['opponent'],map=config['map'])
if __name__=='__main__':print(run_checks()['logic'])
