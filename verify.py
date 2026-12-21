"""Offline integrity check. Does not launch a game or access the network."""
from pathlib import Path
import json, hashlib, re, sys, tempfile, subprocess
root=Path(__file__).resolve().parent
app=root/'server/opt/opa-3v3'
release=app/'front-1cc57ee8'
lab=root/'lab'
def check(path,digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,path
for row in (release/'sums').read_text().splitlines():
    sha,name=row.split()
    if name!='engine':check(release/name,sha)
for p in [release/'champion35.js',app/'five-022854b9/champion35.js',lab/'five/protected.js']:
    check(p,'a1b49b6c4ad3f3db215ccca44780be4604ddd29b6415d960551162344030d6d1')
check(release/'bfc_trainer.js','d11a678a63e3fe4902adc76ebee0905c86d2f7091ef76f3c2386fd292ab87380')
check(lab/'murad/seriesA/murad.js','600deba51af390229293b3954f8321682bedd0eeeee308fa43f5ef0fcb151c22')
old=(lab/'murad/seriesA/RBot.js').read_text()
bot=(release/'controller.js').read_bytes()
assert (old[:old.index('// Fleet readiness')]+(lab/'murad/front.inc').read_text(encoding='utf-8-sig')+old[old.index('function shelter('):]).encode()==bot
rows=json.loads((lab/'murad/front1/scores.json').read_text())
assert len(rows)==50 and {(x[0],x[1],x[2]) for x in rows}=={(name,i,'winner') for name in ['murad','bfc_trainer'] for i in range(25)}
policy=json.loads((release/'prior.json').read_text())
offsets=list(map(int,re.search(r'size_t offsets\[\] = \{([\d,]+)\}',(root/'engine/quickjs_backend.cpp').read_text())[1].split(',')))
assert len(offsets)==len(policy['bits'])==len(policy['keys'])==27
for key,value,pos in zip(policy['keys'],policy['bits'],offsets):
    token=('"'+key+'": '+value).encode()
    assert bot.count(token)==1 and bot.index(token)+len(token)-1==pos
if len(sys.argv)>1:
    dest=Path(sys.argv[1])/'src/rbot-controller.inc'
    dest.write_bytes(b'R"RB47('+bot+b')RB47"')
    print('Generated',dest)
for p in (root/'server').rglob('*.py'):compile(p.read_bytes(),str(p),'exec')
print('Verified 50 recorded wins, protected copies, release, opponents, 27 movement offsets and server Python syntax.')
