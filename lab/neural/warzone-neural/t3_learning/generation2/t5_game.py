"""One isolated native game, with the replay and native events checked before admission."""
from t5_learning import *
from native import game
import shutil

def flight(i,slot,state,event):
    phase='train' if slot<=60 else 'eval'
    # Alternate the order by pair. Pair the timing sampler streams, while
    # the engine provides distinct random seeds on this unchanged fixture.
    pair=(slot-61)//2+1 if phase=='eval' else None
    label='T5' if pair is None or (slot-61)%2==pair%2 else 'T4'
    seed=610000+slot if phase=='train' else 720000+pair
    folder=ROOT5/f'game{i:02d}'
    if folder.exists():raise FileExistsError(folder)
    if label=='T4':
        weights=read(BASE/'network.json')
        code=source(arrays(weights),seed)
        frozen=zipfile.ZipFile(BASE/'T4.wz').read(ENTRY).decode()
        assert code==frozen.replace('let timingRandom='+str(seed_for(0))+';', 'let timingRandom='+str(seed_for(seed))+';')
        state=dict(timing=dict(net=weights))
    else:
        code=compile5(state['timing']['net'],state['extra'],seed)
    file=pack5(folder,code,label)
    save(folder/'plan.json',dict(slot=slot,label=label,phase=phase,pair=pair,seedKey=seed))
    row=game(ROOT5,i,file,'original',entrypoint='t4.js',on_event=event)
    assert sha(file)==row['bot'] and zipfile.ZipFile(file).read(ENTRY).decode()==code
    row.update(read(folder/'plan.json'))
    out=ROOT5/'replays'/f'{i}.wzrp'
    shutil.copyfile(Path(row['job'])/'match.wzrp',out)
    assert sha(out)==row['replay']
    r,seq,choices=validate_match(row,state,seed,folder)
    save(folder/'verified.json',r)
    print('Verified',label,i,'receipts',len(choices),'complete line',r['openingComplete'],flush=True)
    return r,seq,choices

