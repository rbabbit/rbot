from train import *
import zipfile
def export(folder,target):
 m=read(Path(folder)/'memory.json')
 assert m['w']==estimate(m['games'])['w']
 text=render(m)
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('multiplay/skirmish/rbot_learned.js',text)
  z.writestr('multiplay/skirmish/rbot_learned.json',json.dumps(dict(AI=dict(name='RBot',js='rbot_learned.js',tip='Learned Cobra half-track and cyborg tactics for RO 1v1 Full FIX'))))
 with zipfile.ZipFile(target) as z:
  assert z.testzip() is None
  assert z.read('multiplay/skirmish/rbot_learned.js')==text.encode()
if __name__=='__main__':export(sys.argv[1],sys.argv[2])
