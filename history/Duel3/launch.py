import subprocess as sp,os,threading,json,time
app='/opt/opa-3v3'
p=sp.Popen(['/opt/rbot-pilot/duel3/arena3','--datadir='+os.getcwd(),'--configdir='+os.getcwd(),'--autohost=duel3.json','--gameport=2181','--startplayers=1','--headless','--nosound','--portmapping=false','--enablecmdinterface=stdin'],env=dict(os.environ,HOME=os.getcwd(),LD_LIBRARY_PATH='/opt/rbot-player47/lib:'+app+'/lib'),stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,errors='replace')
def poll():
 while p.poll() is None:
  time.sleep(2)
  try:p.stdin.write('status\n');p.stdin.flush()
  except BrokenPipeError:return
threading.Thread(target=poll,daemon=True).start()
last=None
for line in p.stdout:
 if line.startswith('__WZROOMSTATUS__'):
  o=json.loads(line.split('__WZROOMSTATUS__')[1].split('__ENDWZROOMSTATUS__')[0])
  data=o['data']
  status=(data.get('state'),data.get('map'),data.get('lobbyid'),[(a.get('type'),(a.get('ai') or {}).get('scriptName'),a.get('name') if a.get('type')=='bot' else None) for a in o.get('players',[])],len(o.get('specs',[])))
  if status!=last: print(status,flush=True);last=status
  if data.get('state')=='ended':
   p.stdin.write('shutdown now\n');p.stdin.flush();break
 elif 'error' in line.lower() or 'mod "' in line or 'WZEVENT: lobbyid:' in line:print(line[:220],flush=True)
p.wait(timeout=15)


