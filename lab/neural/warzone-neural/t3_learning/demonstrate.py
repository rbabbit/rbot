"""Instrument a disposable copy of t3-bot to collect missing imitation features."""
from model import OUT, sha
import train_external as base
import credit, zipfile, json, uuid, concurrent.futures

def demo(_):
    teacher=OUT.parent/'t3-bot.wz'
    assert sha(teacher)=='96cb5ad812e75672f4a68cc75d85ca79b8c98799a32c5b84bb86e308b8c4a233'
    entry='multiplay/skirmish/rbot3.js'
    with zipfile.ZipFile(teacher) as z:
        src=z.read(entry).decode()
        manifest=z.read(entry+'on')
    hooks={
        'debug("LAB_PRODUCE@':'dump("SPEC@"+JSON.stringify([labApplied,role,spec.args[1],spec.args[2]]));',
        'debug("LAB_ORDER@':'recordTargets(reply.seq,d,targets,enemy,kind);',
        'debug("LAB_FOCUS@':'recordTargets(labApplied,d,targets,e,DORDER_ATTACK);',
        'debug("LAB_RESEARCH@':'dump("TOPIC@"+JSON.stringify([labApplied,item.id,[item.id,...available.keys()]]));'}
    for prefix,hook in hooks.items():
        assert src.count(prefix)==1
        src=src.replace(prefix,hook+prefix)
    src+="""
function recordTargets(seq,d,objects,chosen,kind){
    const opts=objects.map(o=>[o.id,o.x,o.y,o.health,Number(o.type===STRUCTURE),
        Number(!!o.canHitGround),Number(o.droidType===DROID_CONSTRUCT),Number(o.stattype===FACTORY)]);
    dump("TACTIC@"+JSON.stringify([seq,d.x,d.y,d.health,d.range,Number(!!d.canHitGround),kind,chosen?chosen.id:null,opts]));
}
"""
    job=base.RUNS/('external-'+uuid.uuid4().hex)
    job.mkdir()
    with zipfile.ZipFile(job/'bot.wz','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(entry,src)
        z.writestr(entry+'on',manifest)
    print('Teacher',job,flush=True)
    result=base.run(job)
    score=credit.native_score(job,result)
    (OUT/'teacher'/(job.name+'.json')).write_text(json.dumps(dict(job=str(job),score=score,package=sha(job/'bot.wz'))))
    print(score)

if __name__=='__main__':
    (OUT/'teacher').mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(demo,range(3)))
