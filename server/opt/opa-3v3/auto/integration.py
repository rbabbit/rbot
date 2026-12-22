from pathlib import Path
from hashlib import sha256
base=Path('/opt/opa-3v3')
for file,expected in [('host.py','47a1e97b5dc4677e394336219c19187e4be45630940faa7e760bf4b487495927'),('vps_player.py','a9f54e118f6c71760b28c1eb2136075c9a478e3914850f91ec4fb00f4a5396f5')]:
 p=base/file
 assert sha256(p.read_bytes()).hexdigest()==expected
 s=p.read_text()
 def sub(a,b):
  global s
  assert s.count(a)==1,a
  s=s.replace(a,b)
 sub('from mp_learning import Learner','from mp_learning import Learner\nimport policy')
 if file=='host.py':
  sub('APP = Path(__file__).resolve().parent','APP = Path(__file__).resolve().parent.parent')
  sub('return base / "rbot" if key == "rbot" else base','return policy.ROOT / str(port) if key == "rbot" else base')
  sub('    shutil.copyfile(src,stage)','    if style=="aggressive":stage.write_bytes(policy.selected())\n    else:shutil.copyfile(src,stage)')
  sub("        if action=='join':","        if action in ('join','host'):policy.busy(True)\n        if action=='join':")
  sub('        self.reconcile()','        policy.busy(bool(self.enabled or self.rooms or self.player.proc or self.stopping))\n        self.reconcile()')
  sub('        prepare()','        policy.busy(True)\n        prepare()')
  sub('    if key==\'rbot\':choose_script(home,style)',"    if key=='rbot':\n        policy.trim(home)\n        choose_script(home,style)")
 else:
  sub("tempfile.TemporaryDirectory(prefix='rbot-')","tempfile.TemporaryDirectory(prefix='rbot-',dir=policy.ROOT)")
  sub("binary=APP/('rbot-aggressive' if style=='aggressive' else 'rbot-player')","binary=GAME/'auto/engine' if style=='aggressive' else APP/'rbot-player'")
  sub("env=dict(os.environ,HOME=str(home),","env=dict(os.environ,HOME=str(home),RB_NUMERIC_NET=policy.env(policy.selected()) if style=='aggressive' else '',")
 compile(s,file,'exec')
 Path(file).write_text(s)
