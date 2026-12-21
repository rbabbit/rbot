from playwright.sync_api import sync_playwright
from pathlib import Path
import json
root=Path('response-local').resolve()
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="msedge",headless=True)
 p=b.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 actions=[]
 mock=dict(version='1',style='current',enabled=False,selected='rbot',rooms=[],played=0,hosted=0,history=[],rbot=dict(wins=0,losses=0),player=dict(active=False,phase='Idle',target='',note='',rows=[dict(id='fixture',name='LAN',host='Local',map='RO',players='1/2',reason='')],checked=1999999999,scanning=False,error=''))
 def handle(route):
  req=route.request
  name=req.url.split('?')[0].split('/')[-1]
  if name=='control':actions.append(req.post_data_json)
  if name in ['control','status']:route.fulfill(json=mock)
  elif name in ['lobby','style.css','app.js','maps.json']:route.fulfill(path=root/'panel'/('index.html' if name=='lobby' else name))
  else:route.abort()
 p.route('**/*',handle)
 p.on('dialog', lambda d:d.accept())
 p.goto('http://127.0.0.1/lobby')
 p.wait_for_selector('#pcRows button')
 assert p.input_value('#style')=='aggressive'
 for w in [390,1150]:
  p.set_viewport_size(dict(width=w,height=780))
  for style in ['current','aggressive']:
   mock.update(enabled=True,style=style,rooms=[dict(port=2181,key='rbot',phase='playing',registered=True)])
   p.evaluate('s=>render(s)',mock)
   assert style in p.inner_text('#rooms').lower() and p.input_value('#style')==style
   assert p.evaluate('document.documentElement.scrollWidth')==w
  mock.update(enabled=False,rooms=[],style='current')
  p.evaluate('s=>render(s)',mock)
  assert p.input_value('#style')=='aggressive'
 for style in ['current','aggressive']:
  p.select_option('#style',style)
  for sel in ['#host','#pcRows button']:
   with p.expect_response('**/control'):p.click(sel,timeout=4000)
   assert actions[-1]['style']==style,actions
 print(actions,errors)
 assert not errors
 b.close()
