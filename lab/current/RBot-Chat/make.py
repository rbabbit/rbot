from pathlib import Path
import json,hashlib,re
pool={};seq=0
for line in Path('lines.txt').read_text().splitlines():
 if line.startswith('['):group=pool[line[1:-1]]=[]
 else:group.append([format(seq,'02x'),line]);seq+=1
assert seq==156 and len(set(m for g in pool.values() for k,m in g))==seq and all(len(g)==12 and any('@' not in m for i,m in g) for g in pool.values())
code=Path('../RBot-Reserve-Local/RBot.js').read_text()
assert hashlib.sha256(code.encode()).hexdigest()=='01f723452225b54a030ee8d094737c1158208755cfe4add5bda8bb68672d99dd'
script=Path('chat.js').read_text().replace('PHRASES',json.dumps(pool,ensure_ascii=True))
bot=code[:code.index('// Multiplayer banter.')]+script+code[code.index('// Isolated movement policy.'):]
assert bot.count('RBCHATMEM')==bot.count('RBCHATSEED')==1
# Default is also runnable in offline trials.
bot=bot.replace('seed:RBCHATSEED','seed:Number("RBCHATSEED")||1')
Path('controller.js').write_text(bot)
dig=hashlib.sha256(bot.encode()).hexdigest()
f=Path('saved/five_policy.py').read_text().replace('reserve-01f72345','reserve-chat1').replace(hashlib.sha256(code.encode()).hexdigest(),dig)
Path('five_policy.py').write_text(f)
print(dig)
