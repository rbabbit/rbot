"""Local Warzone 4.7 experiment. Fixed BFC opponent, three immutable packages."""
import sys,re,zipfile,json,subprocess,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'hour'))
import arena_hour as ar
ROOT=ar.HOUR=ar.OUT.parent/'cannon25'
SOURCE='2ab51a729359639b2f37663b369450506f3b423a116e64d29e18e894cfbb473b'
ZIP=(Path.home()/'Downloads')/(SOURCE+'.zip')
def original():
    assert ar.sha(ZIP)==SOURCE
    with zipfile.ZipFile(ZIP) as z:
        def load(name):
            return z.read('multiplay/skirmish/'+name).decode('utf8')
        code=load('dumb25a.js')
        code,n=re.subn(r'include\(_PATH\s*\+\s*"([a-zA-Z0-9_.]+\.js)"\)',lambda m:'\n;\n'+load('dumb25a/'+m[1])+'\n;\n',code)
        assert n==9
        # Player zero in the local harness is called Player. Supply the original -1 schema option directly.
        code=code.replace('const argv = argParse()','const argv = argParse()\nargv.schema=argEnum.schema.CANNON')
        code=code.replace('if (isMultiplayer || !DEBUG)return','dump("CONFIG@"+JSON.stringify([me,dumbSchema,mapWidth,mapHeight,enumDroid(me).length,home.x,home.y]));\n    if (isMultiplayer || !DEBUG)return')
        assert 'argv.schema=argEnum.schema.CANNON' in code
        code+='\nfunction eventDroidBuilt(d,f){if(d.player===me)dump("UNIT@"+JSON.stringify([gameTime,d.id,f?f.id:null,d.weapons.length?d.weapons[0].id:d.droidType]));}\n'
        return code
def package(label,code):
    folder=ROOT/label
    folder.mkdir(exist_ok=True)
    assert not (folder/'bot.wz').exists()
    js=folder/'rbot3.js'
    js.write_bytes(code.encode('utf8'))
    subprocess.run(['node','--check',str(js)],check=True)
    with zipfile.ZipFile(folder/'bot.wz','x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('multiplay/skirmish/rbot3.js',code)
        z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'Dumbot Cannon '+label,'js':'rbot3.js'}}))
    print('Package',label,ar.sha(folder/'bot.wz'),flush=True)
def play(label,count):
    dest=ROOT/label
    assert len(ar.rows(label))+count<=dict(original=10,feedback=5,updated=10)[label]
    ar.games([(label,label)]*count)
    print(label,ar.summary(label))
if __name__=='__main__':
    label=sys.argv[1]
    if label=='original' and not (ROOT/'original/bot.wz').exists():package(label,original())
    play(label,int(sys.argv[2]))