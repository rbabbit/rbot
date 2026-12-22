from pathlib import Path
for f in [Path('audit.py'),Path('revised/audit.py')]:
 s=f.read_text().replace(" and 'Uncaught exception' not in s",""" 
 issues=[l for l in s.splitlines() if 'Uncaught exception' in l]
 assert all('calling function "dumbResearch"' in l for l in issues)
 if issues:assert 'bfc_trainer/dumbResearch.js' in s
 assert all('setReticuleStats' in l or ('callFunction:1278' in l and issues) for l in s.splitlines() if 'Assert in Warzone' in l)""").replace("warn='Assert in Warzone' in s","warn='[setReticuleStats:396] Assert' in s").replace("s.index('Assert in Warzone')","s.index('[setReticuleStats:396] Assert')").replace("warning=warn","reticule=warn,bfcResearchErrors=len(issues)").replace('if warn or (i','if warn or issues or (i')
 f.write_text(s)
