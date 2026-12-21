from pilot_ui import *
import base64,io,hashlib,secrets,urllib.request,threading,queue,random
from PIL import ImageOps
from time import monotonic as now
def mask(im):
 return im.getchannel('G').point(lambda p:255 if p>=105 else 0)
def diff(a,b):
 return ImageStat.Stat(ImageChops.difference(mask(a),mask(b))).mean[0]
def ref(name,box):
 return Image.open(name+'.png').convert('RGB').crop(box)
head=(146,83,820,109)
header=ref('first',head)
def listing(im):
 return diff(im.crop(head),header)<1.6 and im.getpixel((200,95))[2]>90
def rows(im):
 if not listing(im):raise RuntimeError('Open Multiplayer > Join Game in the Pilot window and refresh.')
 for i in range(13):
  top=113+42*i
  pic=im.crop((142,top,861,top+39))
  if not mask(pic.crop((74,1,309,20))).getbbox():continue
  # Never include the desktop or player chat in the private dashboard.
  if pic.getpixel((164,2))[2]<56:continue
  text=mask(pic.crop((72,0,520,39)))
  reason=''
  if not mask(pic.crop((29,6,67,19))).getbbox():reason='Unavailable'
  if mask(pic.crop((0,4,23,26))).getbbox():reason='Locked'
  if pic.crop((525,1,686,20)).getchannel('R').getextrema()[1]>116:reason='Mod'
  if diff(pic.crop((323,1,515,21)),ref('first',(465,114,657,134)))<3:reason='Matchmaking'
  if diff(pic.crop((73,1,310,21)),ref('first',(215,324,452,344)))<3:reason='Ranked'
  if pic.getpixel((50,2))[2]>160:raise RuntimeError('Move the mouse off the list and refresh.')
  yield pic,top+17,reason
def same(a,b):
 return all(diff(a.crop(box),b.crop(box))<3 for box in [(73,0,310,19),(73,19,310,38),(323,0,510,38)])
def wait(test,seconds=5):
 end=now()+seconds
 while now()<end:
  im=snap()
  if test(im):return im
  time.sleep(.15)
 raise RuntimeError('Expected game screen did not appear.')
def scroll(d):
 move(635,361);u.mouse_event(2048,0,0,d,0);time.sleep(.28);move(106,442);time.sleep(.22)
def pages(refresh):
 if not listing(snap()):raise RuntimeError('Open Multiplayer > Join Game and refresh.')
 if refresh:
  click(841,57);move(106,450);time.sleep(1.45)
 scroll(4800)
 for i in range(6):
  im=wait(listing)
  yield list(rows(im))
  if im.getpixel((878,652))[2]>175:break
  scroll(-1440)
def ready(im):
 # Only the player's own unticked Ready indicator has a bright aqua frame.
 px=im.load()
 for y in range(98,461):
  for x in range(763,772):
   if px[x,y][1]<146 or px[x,y][2]<140:continue
   if all(px[x+a,y+b][1]>141 for a,b in [(7,0),(14,0),(0,8),(15,8),(8,15)]) and all(px[x+a,y+b][1]<90 for a,b in [(4,4),(8,8),(12,12),(4,12)]):
    return x+8,y+8
def hud(im):
 return diff(im.crop((50,690,91,725)),ref('live',(50,690,91,725)))<19 and im.getpixel((10,753))[2]>50
def waitmatch():
 start=now();last=0
 while now()-start<240:
  im=snap()
  if hud(im):return
  if listing(im) and now()-start>6:raise RuntimeError('Join declined or room closed. Refresh to choose again.')
  target=ready(im)
  if target and now()-last>3:
   time.sleep(.21)
   if ready(snap())==target:
    click(*target);move(455,431);last=now()
  time.sleep(.48)
 raise RuntimeError('Ready wait expired. Check the game window.')
def scan(refresh=True):
 found={}
 for items in pages(refresh):
  added=0
  for pic,y,reason in items:
   if any(same(pic,x[0]) for x in found.values()):continue
   found[secrets.token_hex(8)]=(pic,reason);added+=1
  if not added:break
 return found
def encode(found):
 result=[]
 for k,(pic,reason) in found.items():
  out=io.BytesIO()
  pic.quantize(32).save(out,format='PNG')
  result.append(dict(id=k,pic=base64.b64encode(out.getvalue()).decode(),reason=reason))
 return result
def join(target):
 for items in pages(True):
  hits=[(pic,y) for pic,y,r in items if not r and same(pic,target)]
  if len(hits)>1:break
  if hits:
   y=hits[0][1]
   if not any(yy==y and not r and same(pic,target) for pic,yy,r in rows(snap())):break
   click(252,y);move(449,447)
   return
 raise RuntimeError('Game changed or closed. Refresh the list.')
def foreground():
 for _ in range(80):
  if stop.is_set():raise RuntimeError('Paused')
  if u.GetForegroundWindow()==handle():
   guard();return
  time.sleep(.25)
 raise RuntimeError('Bring the Pilot game window to the front, then refresh.')
def do_menu():
 foreground()
 move(105,447)
 box=(425,387,593,417)
 for name in ['main','multi']:
  im=snap()
  if listing(im):return
  def letters(a):return a.getchannel('G').point(lambda v:255 if v>158 else 0)
  if ImageStat.Stat(ImageChops.difference(letters(im.crop(box)),letters(ref(name,box)))).mean[0]<20:
   click(510,401);move(105,447);time.sleep(.65)
 wait(listing,6)
def factory(i,x):
 if i:click(372+62*i,597);time.sleep(.32)
 wait(hud,1)
 click(x,364);click(97,318,True);move(280,460)
def panel(x,y):
 wait(hud,2);click(x,y);time.sleep(.35)
def active_menu(im):
 return all(im.getpixel(p)[2]>55 and im.getpixel(p)[2]>im.getpixel(p)[0]+25 for p in ((10,316),(129,404),(347,568)))
def idle_factory(i):
 x=372+62*i
 crop=snap().crop((x-18,578,x+18,614))
 return sum(1 for r,g,b in crop.getdata() if r<165 and g>175 and b>175)>220
def home_bottom(im):
 def color(y):
  return sum(1 for r,g,b in im.crop((883,y,922,y+23)).getdata() if max(r,g,b)-min(r,g,b)>80)
 return color(715)>=color(559)
def radar_goal(im):
 p=im.load()
 def dark(x,y):return max(p[x,y])<30
 xs=[x for x in range(775,1010) if sum(dark(x,y) for y in range(630,700))>=62]
 ys=[y for y in range(526,756) if sum(dark(x,y) for x in range(874,934))>=55]
 if not xs or not ys or max(xs)-min(xs)<35 or max(ys)-min(ys)<35:raise RuntimeError('Radar not recognized. Take over on PC.')
 return (min(xs)+max(xs))//2,(min(ys)+max(ys))//2
def play():
 im=wait(hud)
 def maptext(a):return a.crop((138,704,230,720)).getchannel('B').point(lambda v:255 if v>165 else 0)
 ro=ImageStat.Stat(ImageChops.difference(maptext(im),maptext(Image.open('live.png')))).mean[0]<9
 bottom=home_bottom(im)
 panel(104,681)
 for i,(x,y) in enumerate([(102,460),(40,460),(40,505),(102,364),(40,365)]):
  if i:click(372+i*62,596);time.sleep(.33)
  if not active_menu(snap()):break
  click(x,y);time.sleep(.27)
 panel(71,734)
 if snap().getpixel((12,225))[2]<60:raise RuntimeError('No design menu. Take over this start manually.')
 click(40,269);time.sleep(.4)
 for _ in range(3):
  if snap().getpixel((860,243))[2]<48:raise RuntimeError('No design panel. Take over on PC.')
  click(887,292);time.sleep(.32)
 move(420,450)
 if not mask(snap().crop((350,218,560,232))).getbbox():raise RuntimeError('No vehicle design available.')
 panel(71,662)
 if not active_menu(snap()):raise RuntimeError('No factory available. Take over on PC.')
 for i in range(5):
  if not idle_factory(i):break
  factory(i,103)
 if snap().getpixel((393,562))[2]>65:
  click(394,562);time.sleep(.38)
  if idle_factory(0):
   click(372,597);time.sleep(.3)
   if active_menu(snap()):
    for i in range(2):
     if not idle_factory(i):break
     factory(i,40)
 click(648,559);time.sleep(.36)
 started=now()
 while True:
  im=wait(hud,2)
  if ro:
   depth=20 if now()-started<60 else 56 if now()-started<140 else 82
   x,y=902,655+(-depth if bottom else depth)
  else:x,y=radar_goal(im)
  key('a',True);key('u');key('p');click(x,y);move(418,427)
  for _ in range(96):
   if stop.wait(.25):raise RuntimeError('Paused')
   guard()
def sync(d):
 secret=Path(os.environ['LOCALAPPDATA'],'RBotPilot.key').read_text().strip()
 req=urllib.request.Request('https://wz2100.uk/_rbot-sync',json.dumps(d).encode(),{'X-Pilot-Key':secret,'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=5) as resp:return json.load(resp)
state={};commands=queue.Queue()
def update(phase,note,found=None):
 global state
 state=dict(phase=phase,note=note,rows=encode(found or {}),version=secrets.token_hex(8))
 print(phase,note,flush=True)
def network():
 last=now();sent=None;lastfull=0
 while True:
  try:
   current=state
   cmd=sync(current if sent!=current['version'] or now()-lastfull>45 else {})
   if sent!=current['version'] or now()-lastfull>45:lastfull=now()
   last=now();sent=current['version']
   if cmd.get('action')=='pause':stop.set()
   elif cmd.get('action') in ('scan','join') and cmd['version']==state['version']:commands.put(cmd)
  except Exception as e:
   sent=None
   if now()-last>13:stop.set()
   print('Connection unavailable',type(e).__name__,flush=True)
  time.sleep(1.5)
def main():
 mutex=c.windll.kernel32.CreateMutexW(None,False,'Local\\RBotDashboardPilot')
 if not mutex or c.windll.kernel32.GetLastError()==183:raise SystemExit('Pilot already running')
 game=launch('Pilot',['--window','--resolution=1024x768'])
 for _ in range(60):
  try:handle();break
  except RuntimeError:time.sleep(.25)
 time.sleep(2)
 update('scanning','Reading the Warzone lobby. Keep the Pilot game window in front.')
 threading.Thread(target=network,daemon=True).start()
 commands.put(dict(action='scan',version=state['version']))
 found={}
 while game.poll() is None:
  try:
   if u.GetForegroundWindow()==handle() and u.GetAsyncKeyState(123)&0x8001:stop.set()
  except RuntimeError:break
  if stop.is_set() and state['phase']!='paused':update('paused','Paused. Return to Join Game, then refresh.')
  try:cmd=commands.get(timeout=.5)
  except queue.Empty:continue
  if state['version']!=cmd['version']:continue
  try:
   if cmd['action']=='scan':
    stop.clear()
    update('scanning','Bring the Pilot game to the front within 20 seconds.')
    do_menu()
    found=scan()
    update('idle',str(len(found))+' listings · Refresh for new games. Best with T1 full bases.',found)
   else:
    target,reason=found[cmd['id']]
    if reason:continue
    update('joining','Bring Pilot to the front within 20 seconds. Checking the game and Ready button…')
    foreground();join(target);waitmatch()
    update('playing','Playing as RBot. Pause to take over on the PC.')
    play()
  except Exception as e:
   update('paused',str(e)[:150]+' Open Join Game to refresh.')
if __name__=='__main__':
 try:main()
 finally:
  if state:
   try:sync(dict(phase='offline',note='Pilot closed.',rows=[],version=''))
   except Exception:pass
