import sys,concurrent.futures as cf
from pathlib import Path
bots=sys.argv[1:]
def trial(pair):
 bot,seed=pair
 args=['',bot+str(seed),bot+'.js','2',str(seed)]
 exec(Path('pilot.py').read_text().split('results=[]')[0].replace('sys.argv[1:]','args[1:]')+'\nrun(0)',dict(args=args))
with cf.ThreadPoolExecutor(12) as e:list(e.map(trial,[(b,n) for b in bots for n in [951016,951022,961014,931036]]))
