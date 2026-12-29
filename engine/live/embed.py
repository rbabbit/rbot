"""Render only the verified T6 checkpoint 016 controller, with two sample seeds and numeric policy outputs."""
from pathlib import Path
import hashlib,json,re,sys,zipfile
ROOT=Path(__file__).resolve().parents[2]
ARCHIVE=ROOT/'lab/neural/t6-scout-120/checkpoints/016/T6.wz'
DIGEST='23acff326b0a58139d669c604ec4874e630811cda432afb7396a9710731aa604'
if hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()!=DIGEST:
    raise ValueError('Expected the frozen checkpoint')
s=zipfile.ZipFile(ARCHIVE).read('multiplay/skirmish/t4.js').decode()
def brain(name):
    return json.loads(re.search('const '+name+r'=(.+);',s)[1])
t,e=brain('timingBrain'),brain('t5Brain')
keys=list(e['out'])
if len(keys)!=11 or keys[-2:]!=['scout','support'] or len(t['head'])!=16:
    raise ValueError('T6 live player requires eleven policy heads and 16 timing features')
model={'timing':t,'extra':e,'keys':keys,'source':DIGEST}
app=ROOT/'server/opt/opa-3v3'
seedfile=app/'auto/live-seed.json'
data=json.dumps(model,separators=(',',':')).encode()+b'\n'
if not seedfile.exists() or seedfile.read_bytes()!=data:
    seedfile.write_bytes(data)
def once(old,new):
    global s
    if s.count(old)!=1: raise ValueError(old)
    s=s.replace(old,new)
# Keep the original feature encoders and periods. Each session receives only
# data, never script text. Signed-off weights are the origin for the drift bound.
once('let timingRandom=1253732383;', '''let timingRandom=liveSeed[0];
[timingBrain.head,timingBrain.skip,timingBrain.c]=liveSeed.slice(3,6);''')
once('let t5Rand=829245075;', '''let t5Rand=liveSeed[1];
'''+json.dumps(keys)+'''.forEach((k,i)=>{
 t5Brain.out[k]=liveSeed[6+i*2];
 t5Brain.c[k]=liveSeed[7+i*2];
});''')
once('const g2emit=(kind,row)=>dump(kind+"@"+JSON.stringify(row));','''const g2emit=(kind,row)=>{
 if(kind==="TIMING"||kind==="T5P"||kind==="T5U")
   debug("LIVE5/"+liveSeed[2]+"/"+kind+"@"+JSON.stringify(kind==="T5U"?row.slice(0,3):row));
};''')
once('function eventStartLevel(){setTimer("g2tick",500);}', '''function eventStartLevel(){
 debug("LIVE5/"+liveSeed[2]+"/START@"+JSON.stringify([me,mapWidth,mapHeight,startPositions[me].y]));
 setTimer("g2tick",500);
}''')
s='const liveSeed=__NUMERIC_BANK__;\n'+s
if ')RB47"' in s: raise ValueError('raw string delimiter')
Path(sys.argv[1]).write_bytes(('R"RB47('+s+')RB47"').encode())
print('Controller',hashlib.sha256(s.encode()).hexdigest())
