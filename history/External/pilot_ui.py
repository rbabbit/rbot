import ctypes as c,ctypes.wintypes as w,subprocess as sp,time,sys,os,json
from pathlib import Path
from PIL import Image,ImageGrab,ImageChops,ImageStat
root=Path(__file__).resolve().parent
os.chdir(root)
u=c.windll.user32
u.SetProcessDPIAware()
exe=root/'Game/bin/warzone2100.exe'
def launch(name,args,hide=False):
 p=sp.Popen([str(exe),'--configdir='+str(root/name),'--nosound','--portmapping=false']+args,creationflags=sp.CREATE_NO_WINDOW if hide else 0)
 Path(name+'.pid').write_text(str(p.pid))
 return p
import threading
stop=threading.Event()
def handle():
 pid=int(Path('Pilot.pid').read_text())
 wins=[]
 @c.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
 def check(h,l):
  n=w.DWORD()
  u.GetWindowThreadProcessId(h,c.byref(n))
  if n.value==pid and u.IsWindowVisible(h):
   r=w.RECT();u.GetClientRect(h,c.byref(r))
   if r.right==1024 and r.bottom==768:wins.append(h)
  return True
 u.EnumWindows(check,0)
 if len(wins)!=1:raise RuntimeError('Game window unavailable or unexpected size')
 return wins[0]
def guard():
 if stop.is_set():raise RuntimeError('Paused')
 h=handle()
 if u.GetForegroundWindow()!=h or u.GetAsyncKeyState(0x7b)&0x8000:raise RuntimeError('Stopped on focus loss or F12')
 return h
def origin():
 p=w.POINT();u.ClientToScreen(guard(),c.byref(p))
 return p.x,p.y
def snap():
 x,y=origin()
 im=ImageGrab.grab((x,y,x+1024,y+768));guard()
 return im
def move(x,y):
 a,b=origin();assert 0<=x<1024 and 0<=y<768
 u.SetCursorPos(a+x,b+y);time.sleep(.069)
def click(x,y,right=False,n=1):
 move(x,y)
 for _ in range(n):
  h=guard();p=w.POINT();u.GetCursorPos(c.byref(p))
  if u.WindowFromPoint(p)!=h:raise RuntimeError('Window covered')
  u.mouse_event(8 if right else 2,0,0,0,0)
  try:time.sleep(.052)
  finally:u.mouse_event(16 if right else 4,0,0,0,0)
  time.sleep(.062)
def key(k,ctrl=False):
 guard()
 if ctrl:u.keybd_event(17,0,0,0)
 v=ord(k.upper()) if isinstance(k,str) else k
 try:
  u.keybd_event(v,0,0,0);time.sleep(.07)
 finally:
  u.keybd_event(v,0,2,0)
  if ctrl:u.keybd_event(17,0,2,0)
 time.sleep(.13)
def shot():
 time.sleep(.23);snap().save('screen.png')

