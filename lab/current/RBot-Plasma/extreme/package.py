from pathlib import Path
import zipfile,hashlib,subprocess
source=Path('e.js').read_bytes()
assert all(source==Path(n+'.js').read_bytes() for n in ('holdE','airE'))
Path('../RBot-Extreme.js').write_bytes(source)
summary=subprocess.check_output(['python3','audit.py','e','holdE','airE']).decode()
notes="""RBot Extreme • local Warzone 2100 4.7 tests
RO_1v1Full_FIX, full base, T1, high power, no alliances, no scavengers.
e/0 and e/1 are scripted Brandox3-style opposition, seeds 914000 and 914001, mirrored RBot starts.
holdE/0 uses the same opening with a defensive opponent after 18:20 to test the extended build.
airE/0 uses a VTOL rush opponent. No player replay is scored as an AI match.
The local harness adds truck loss logging. Counts for plasma and fortresses include destroyed buildings.
Peak counts are snapshots every 30 simulated seconds. AIR100 records the actual launch, BOMB records the first building orders.
No verdict means a partial test. A replay stopped by the test harness may terminate without a result.
The Python harness expects the existing local WSL environment and arena helper.
e/1 was stopped after eight minutes following the first base attacks. It had no verdict.
The holdE aircraft trace is a native replay playback. SHOT captures lastFired changes and the associated target ID.
The 85 observed shots all had structure targets. The replay includes a total of 105 planes, including replacements.
The air test ended before plasma. The two Brandox3 simulations logged 27 and 33 flamer bunkers before the plasma transition.
SHA256 """+hashlib.sha256(source).hexdigest()+'\n'+summary+subprocess.check_output(['python3','metrics.py']).decode()
Path('Results.txt').write_text(notes)
with zipfile.ZipFile('../RBot-Extreme-tests.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['../RBot-Extreme.js','Results.txt','audit.py','metrics.py','monitor.py','verify.awk','verify.sh','holdE/aircraft-trace.txt','run.py','brand.js','hold.js','rush.js','e.js','holdE.js','airE.js']:
  z.write(f,Path(f).name)
 for folder in ['e','holdE','airE']:
  for f in Path(folder).iterdir():
   if f.stat().st_size and f.suffix in ['.log','.frames','.wzrp']:z.write(f)
with zipfile.ZipFile('../RBot-Extreme-tests.zip') as z:assert z.testzip() is None
print(summary)
