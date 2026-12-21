from ui import *
def hud(im):
 return sum(1 for r,g,b in im.crop((57,690,87,707)).getdata() if g>100 and r<85 and b<100)>15 and im.getpixel((10,753))[2]>55
def wait_for(f,limit=4):
 end=time.monotonic()+limit
 while time.monotonic()<end:
  im=snap()
  if f(im):return im
  time.sleep(.14)
 raise RuntimeError("Expected interface not visible")
def menu(x,y):
 wait_for(hud)
 click(x,y);time.sleep(.32)
def design(weapon=(886,291)):
 menu(71,734)
 click(40,269);time.sleep(.35)
 for x,y in [(887,292),(887,292),weapon]:
  click(x,y);time.sleep(.26)
 move(422,440)
 snap().save('design.png')
def research():
 menu(104,681)
 for i in range(5):
  if i:click(372+i*62,596);time.sleep(.27)
  im=snap()
  if im.getpixel((10,316))[2]<60:break
  click(*[(102,460),(40,460),(40,505),(102,364),(40,365)][i]);time.sleep(.23)
 move(420,490);snap().save('labs.png')
def army(y):
 wait_for(hud)
 key('a',True);key('u');key('p')
 click(902,y)
 move(400,400)
def opening():
 wait_for(hud,50)
 research()
 design()
 menu(71,662)
 move(293,440)
 shot()
def queue_factory(i,x=103,y=364):
 if i:
  click(372+62*i,597);time.sleep(.3)
 click(x,y);click(97,318,True);move(280,460)
def production(start=0):
 for i in range(start,5):
  wait_for(hud)
  queue_factory(i)
 snap().save('production.png')
