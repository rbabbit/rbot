"""Resumable three-stage curriculum and isolated evaluation."""
from train import *
from series import batch,combat
def frozen_hashes():
    return {str(p.relative_to(TRAIN)):sha(p) for p in TRAIN.rglob('*') if p.is_file()}

def run():
    check()
    TRAIN.mkdir(parents=True,exist_ok=True)
    if not (TRAIN/'g1.json').exists():
        combat()
        train_batch(TRAIN/'initial.json',TRAIN/'g1.json','combat',[1,2])
    if not (TRAIN/'g2.json').exists():
        f=TRAIN/'g1'
        bot=f/'bot.wz' if (f/'bot.wz').exists() else package(f,read(TRAIN/'g1.json'),'combined')
        batch(TRAIN,bot,[(3,'teacher'),(4,'teacher'),(5,str(TRAIN/'initial/bot.wz'))])
        train_batch(TRAIN/'g1.json',TRAIN/'g2.json','combined',[3,4,5])
    if not (TRAIN/'g3.json').exists():
        f=TRAIN/'g2'
        bot=f/'bot.wz' if (f/'bot.wz').exists() else package(f,read(TRAIN/'g2.json'),'full')
        batch(TRAIN,bot,[(6,'teacher'),(7,'teacher'),(8,str(TRAIN/'g1/bot.wz'))])
        train_batch(TRAIN/'g2.json',TRAIN/'g3.json','full',[6,7,8])
    assert [v['idx'] for v in read(TRAIN/'memory.json')]==list(range(1,9))
    hold=RUN/'evaluation'
    hold.mkdir(exist_ok=True)
    dest=RUN/'candidate'
    bot=dest/'bot.wz' if (dest/'bot.wz').exists() else package(dest,read(TRAIN/'g3.json'),'full',explore=False)
    hashes=frozen_hashes()
    lock=dict(training=hashes,model=sha(TRAIN/'g3.json'),candidate=sha(bot))
    if (hold/'lock.json').exists():assert lock==read(hold/'lock.json')
    else:save(hold/'lock.json',lock)
    games=batch(hold,bot,[(9,'original'),(10,'original')])
    for row in games:
        assert row['bot']==lock['candidate'] and row['opponent_js']==sha(SK/'bfc_trainer.js')
        row['audit']=audit(row)
    assert frozen_hashes()==hashes and sha(bot)==lock['candidate']
    check()
    assert len({g['replay'] for g in read(TRAIN/'memory.json')+games})==10
    save(hold/'results.json',games)
    print('Evaluation complete. Training unchanged.',[g['outcome'] for g in games])
if __name__=='__main__':run()
