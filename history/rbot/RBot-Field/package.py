from pathlib import Path
import json,zipfile,sys,shutil
src=Path(sys.argv[1]+'.js')
dst=Path('local')
shutil.copyfile(src,dst/'aggressive.js')
shutil.copyfile('../Headless47/rbot3.js',dst/'rbot3.js')
text=src.read_text()
assert ')RB47"' not in text
inc='R"RB47('+text+')RB47"\n'
(dst/'rbot-controller.inc').write_text(inc)
(Path.home()/'rb47-field/src/src/rbot-controller.inc').write_text(inc)
with zipfile.ZipFile(dst/'RBot-Aggressive.wz','w',zipfile.ZIP_DEFLATED) as z:
 z.write(src,'multiplay/skirmish/aggressive.js')
 z.writestr('multiplay/skirmish/aggressive.json',json.dumps({'AI':{'js':'aggressive.js','name':'RBot Aggressive','tip':'Cannon hover assault with cyborg support for RO 1v1 Full FIX'}}))
