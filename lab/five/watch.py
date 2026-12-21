"""Collect completed exploration matches, one durable update per game."""
from learn import *
import time
tag,n=sys.argv[1:]
seen=set()
limit=time.monotonic()+900
while len(seen)<int(n):
 assert time.monotonic()<limit
 for row in (root/(tag+'.out')).read_text().splitlines():
  if not row.startswith(tag+' '):continue
  i=int(row.split()[1])
  if i in seen:continue
  learn(tag,i)
  seen.add(i)
  print(i,load()['games'],load()['table'],flush=True)
 if len(seen)<int(n):time.sleep(2)
