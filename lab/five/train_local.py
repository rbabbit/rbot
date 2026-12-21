"""Run from the arena directory with a fresh seed >= 971000, e.g. python3 five/train_local.py 971000 8.
The protected script and all existing evaluations are immutable inputs."""
from games import *
from learn import learn,load
seed,n=map(int,sys.argv[1:])
assert seed>=971000 and n>0 and not set(range(seed,seed+n)).intersection(load()['seeds'])
tag=f'local-{seed}'
(root/tag).mkdir()
for i in range(n):
 m=load()
 code=build(m['table'],True,(i//4)%2)
 play(root/tag,i,'mgflame' if i%4>=2 else 'bfc_trainer',seed+i,code)
 learn(tag,i)
print('Saved games',load()['games'])
