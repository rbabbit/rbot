"""Eight training matches, then two locked evaluation games against original BFC."""
from learn import *
import concurrent.futures as cf

def batch(folder,bot,pairs):
    with cf.ThreadPoolExecutor(max_workers=len(pairs)) as pool:
        futures=[pool.submit(game,folder,i,bot,other) for i,other in pairs]
        return [future.result() for future in futures]

def combat():
    check()
    train=RUN/'training';train.mkdir(exist_ok=True,parents=True)
    if not (train/'initial.json').exists():
        model=pretrain(train)
        save(train/'initial.json',model)
    model=read(train/'initial.json')
    initial=train/'initial'
    bot=initial/'bot.wz' if (initial/'bot.wz').exists() else package(initial,model,'combat')
    pairs=[(i,str(ROOT/'battlefield-1000'/f'match{n:03d}'/'bot.wz')) for i,n in [(1,498),(2,1000)]]
    return batch(train,bot,pairs)
if __name__=='__main__' and sys.argv[1:] == ['combat']:combat()
