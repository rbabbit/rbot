from pathlib import Path
import concurrent.futures as cf,sys,os,shutil,subprocess as sp,json,time,tempfile
T=Path.home()/'tmp.wy37k6CV7e'
D=Path.cwd()
S=D.parent/'Arena/test/multiplay/skirmish'
cfg=json.loads((D.parents[1]/'Volley-4.7/BFC/CannonV2/match0/tests/test.json').read_text())
gdb=(D.parents[1]/'DumbBot-Lab/local.gdb').read_text()
label,first,second,count=sys.argv[1:]
out=D/label
out.mkdir()
def play(i):
 time.sleep(i%6*1.15)
 with tempfile.TemporaryDirectory(prefix='rb-field-') as td:
  h=Path(td)
  sk=h/'multiplay/skirmish'
  sk.mkdir(parents=True)
  (h/'tests').mkdir()
  shutil.copytree(D.parents[1]/'Volley-4.7/BFC/CannonV2/match0/maps',h/'maps')
  c=json.loads(json.dumps(cfg))
  for j,key in enumerate([first,second][::(-1 if i%2 else 1)]):
   if key=='bfc_trainer':
    for f in S.glob('bfc_trainer*'):
     (shutil.copytree if f.is_dir() else shutil.copy)(f,sk/f.name)
   else:
    src=D.parent/'Headless47/rbot3.js' if key=='original' else D/(key+'.js')
    shutil.copy(src,sk/(key+'.js'))
    (sk/(key+'.json')).write_text(json.dumps(dict(AI=dict(js=key+'.js',name=key,tip=key))))
   c['player_'+str(j)].update(ai='multiplay/skirmish/'+key+'.js',name=key)
  (h/'tests/test.json').write_text(json.dumps(c))
  (h/'local.gdb').write_text(gdb.replace('OPPONENT',c['player_0']['name']))
  cmd=[str(T/'debugger/usr/bin/gdb'),'-nx','-batch','-x','local.gdb','--args',str(T/'wz'),'--datadir='+str(T/'data'),'--configdir='+td,'--skirmish=test.json','--autogame','--headless','--nosound','--enablecmdinterface=stdin','--gamelog-output=cmdinterface','--gamelog-frameinterval=30','--portmapping=false']
  with (out/f'{i}.log').open('wb') as f:
   p=sp.Popen(cmd,cwd=h,env=dict(os.environ,HOME=td,LD_LIBRARY_PATH=f'{T}/lib:{T}/debugger/usr/lib/x86_64-linux-gnu'),stdout=f,stderr=sp.STDOUT,stdin=sp.PIPE)
   try:p.wait(530)
   except sp.TimeoutExpired:p.stdin.write(b'shutdown now\n');p.stdin.flush();p.wait(15)
  for f in h.rglob('*.wzrp'):shutil.copy(f,out/f'{i}.wzrp')
  print(i,p.returncode,flush=True)
with cf.ThreadPoolExecutor(10) as ex:list(ex.map(play,range(int(count))))
