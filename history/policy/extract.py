from pathlib import Path
import os,subprocess,tempfile,shutil,sys,re,json,concurrent.futures,gzip,zipfile
root=Path(__file__).resolve().parent
T=Path.home()/'tmp.wy37k6CV7e'
data=root/'samples'
data.mkdir(exist_ok=True)
def extract(j):
 src=root.parent/'series' if j<10 else root.parent.parent/'Volley-4.7/BFC/CannonV3/series'
 i=j%10
 h=Path(tempfile.mkdtemp(prefix='rbot-observe-'))
 print(j,h,flush=True)
 (h/'replay/skirmish').mkdir(parents=True)
 shutil.copy(src/f'{i}.wzrp',h/'replay/skirmish/test.wzrp')
 f=h/'multiplay/script/mods/init.js';f.parent.mkdir(parents=True)
 f.write_text((root/'observe.js').read_text())
 (h/'speed.gdb').write_text("""set pagination off
set debuginfod enabled off
break *_Z14gameTimeUpdatebb
commands
silent
disable 1
call (void)_Z14gameTimeSetMod8Rational(66036)
continue
end
run
""")
 cmd=[str(T/'debugger/usr/bin/gdb'),'-nx','-batch','-x','speed.gdb','--args',str(T/'wz'),'--datadir='+str(T/'data'),'--configdir='+str(h),'--loadreplay=test.wzrp','--autogame','--headless','--nosound','--portmapping=false']
 with (h/'out').open('wb') as out:
  p=subprocess.Popen(cmd,cwd=h,env=dict(os.environ,HOME=str(h),LD_LIBRARY_PATH=str(T/'lib')+':'+str(T/'debugger/usr/lib/x86_64-linux-gnu')),stdout=out,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
  try:p.wait(180)
  except subprocess.TimeoutExpired:os.killpg(p.pid,15)
 save(j,h)
 print(j,'exit',p.returncode,flush=True)
def save(j,h):
 src=root.parent/'series' if j<10 else root.parent.parent/'Volley-4.7/BFC/CannonV3/series'
 raw=(h/'out').read_bytes()
 assert b'exited normally' in raw and b'error   ' not in raw, h
 org=(src/f'{j%10}.log').read_text()
 expected={(int(uid),weapon) for uid,weapon in re.findall(r'^ARMED [01] (\d+) \d+ \d+ (\S+)',org,re.M)}
 seen=set()
 end=max(map(int,re.findall(r'Game State .gameTime: (\d+)',org)))
 with gzip.open(data/f'{j}.gz','wb',compresslevel=2) as out:
  for line in raw.splitlines():
   if line.startswith(b'RB@'):
    t,p,n,rows=json.loads(line[3:])
    seen.update((row[0],row[4]) for row in rows)
    out.write(line[3:]+b'\n')
 print(j,'end',t,end,'weapons',len(seen),len(expected),'mismatch',len(seen-expected),flush=True)
 assert abs(end-t)<=2000 and not seen-expected
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(extract,range(int(sys.argv[1]),int(sys.argv[2]))))
