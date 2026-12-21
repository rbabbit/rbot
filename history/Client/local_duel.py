from pathlib import Path
import subprocess as sp, time, os
root=Path(__file__).resolve().parent
os.chdir(root)
exe=root/"Game/bin/warzone2100.exe"
def args(p):
 return [str(exe),"--configdir="+str(root/p),"--mod_mp=RBot-Duel.wz","--nosound","--portmapping=false"]
def listening(pid=None):
 rows=sp.check_output(["netstat","-ano","-p","TCP"],creationflags=sp.CREATE_NO_WINDOW).decode(errors="ignore").splitlines()
 return any(len(c)>=5 and c[1].endswith(":24187") and (pid is None or c[-1]==str(pid)) for c in map(str.split,rows))
if listening(): raise SystemExit("Local port 24187 is busy. Close the old duel first.")
if "lobbyserver=http://127.0.0.1:19999" not in (root/"LoopHost/config").read_text(): raise SystemExit("Local host profile needs its local lobby address.")
host=sp.Popen(args("LoopHost")+["--autohost=duel.json","--headless","--gameport=24187"],creationflags=sp.CREATE_NO_WINDOW)
try:
 for _ in range(60):
  if host.poll() is not None:raise SystemExit("Local host exited. Check LoopHost/logs.")
  if listening(host.pid):break
  time.sleep(.25)
 else: raise SystemExit("Local host did not start.")
 print("Click Ready in the RBot LAN test. Close the client to end the test.")
 sp.run(args("LoopClient")+["--join=127.0.0.1:24187","--window","--resolution=1024x768"])
finally:
 try: host.wait(timeout=4)
 except sp.TimeoutExpired:host.terminate();host.wait()
