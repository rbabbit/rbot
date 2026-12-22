from pathlib import Path
import json,re,hashlib
s=Path('../RBot-Extreme-Guard.js').read_bytes()
assert s==Path('reserved.js').read_bytes()
j=json.loads(Path('deploy-prior.json').read_bytes())
a=[]
for k,v in zip(j['keys'],j['bits']):
 t=('"'+k+'": '+v).encode()
 assert s.count(t)==1,k
 a.append(s.index(t)+len(t)-1)
print(len(a),j['bits'])
assert b')RB47"' not in s
p=Path('/home/punkech/guard-ee9ece/src/src')
(p/'rbot-controller.inc').write_bytes(b'R"RB47('+s+b')RB47"')
f=p/'quickjs_backend.cpp'
src,n=re.subn(r'static constexpr size_t offsets\[\] = \{[0-9,]+\};','static constexpr size_t offsets[] = {'+','.join(map(str,a))+'};',f.read_text())
assert n==1
f.write_text(src)
