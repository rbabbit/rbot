"""Instrument the unmodified GateHold strategy in a private skirmish."""
import json, zipfile, uuid
import train_external as t

def sense():
    base=(t.ROOT/'external_adapter.js').read_text()
    s=base[base.index('let labSeq'):base.index('function labProgress')]
    return s.replace('contacts=enemy.filter','const contacts=enemy.filter').replace('return {seq:', '''const own=enumStruct(me);
    const threat=contacts.filter(d=>rbY(d.y)<=48);
    const attackers=contacts.filter(d=>rbY(d.y)<=30);
    const extra=[threat.length/50,attackers.length/20,
        avg(units,d=>Number(d.health<55)),avg(own,d=>Number(d.health<80)),
        avg(units,d=>Number(rbY(d.y)>40)),avg(factories,d=>Number(structureIdle(d))),
        built("A0ResourceExtractor").length/20,built("A0PowerGenerator").length/5,
        Number(!!getResearch("R-Cyborg-Metals04",me).done),
        Number(!!getResearch("R-Vehicle-Metals04",me).done),
        Number(rbStage===2),avg(units,d=>Number(rbY(d.y)>110))];
    return {extra,seq:''')

def record():
    t.adapter() # verify source checksum
    with zipfile.ZipFile(t.BASE) as z:
        js=z.read(t.CONTROLLER).decode('utf-8-sig')
    js+=sense()+'''
function demonstrate(){
 const f=labSense();
 const steps={};
 for(const d of enumDroid(me).filter(guns)){
   const task=orders[d.id];
   if(task)steps[task.step]=(steps[task.step]||0)+1;
 }
 debug("DEMO@"+JSON.stringify({frame:f,stage:rbStage,steps}));
}
setTimer("demonstrate",10000);
'''
    job=t.RUNS/('external-'+uuid.uuid4().hex)
    job.mkdir()
    with zipfile.ZipFile(job/'bot.wz','w') as z:
        z.writestr('multiplay/skirmish/Teacher.js',js)
        z.writestr('multiplay/skirmish/Teacher.json',json.dumps({'AI':{'name':'Teacher','js':'Teacher.js'}}))
    print(job,flush=True)
    print(t.run(job))
    print(len(samples(job)))

def samples(job):
    return [json.loads(s[5:]) for s in (job/'engine.log').read_text(errors='replace').splitlines() if s.startswith('DEMO@')]

if __name__=='__main__':record()
