from league import *
opponent('champion',champ)
with cf.ThreadPoolExecutor(2) as pool:
 list(pool.map(lambda i: game('gen0',i,'champion',1200000+i,extended(champ)),[0,1]))
while len(list(Path('baseline').glob('*.json')))<94:
 if 'Traceback' in Path('base.out').read_text():raise ValueError('baseline failure')
 time.sleep(5)
league()
