"""Compact observations for iteration. No hidden state fed to the player."""
from arena_hour import *
from collections import Counter,defaultdict

def report(job):
    text=(job/'engine.log').read_text(errors='replace')
    return json.JSONDecoder().raw_decode(text.rsplit('__REPORTextended__',1)[1])[0]
def sample(job):
    t=0
    units=Counter()
    budget=Counter()
    contacts={}
    moved=Counter()
    by={}
    alive=[]
    tech=[]
    engaged=set()
    seen=set()
    origins=[]
    with (job/'rbot3.0.log').open() as fp:
        for ln in fp:
            tag,_,data=ln.partition('@')
            if tag=='FRAME':
                t,state,enemies=json.loads(data)
                alive.append((t,state[3]*150,state[4]*30,state[1]*3000))
                seen=set()
                for item in enemies:
                    if isinstance(item,int):
                        seen.add(item)
                    else:
                        uid,x,y,gun,body,drive=item
                        seen.add(uid)
                        if gun!='s':
                            contacts.setdefault(uid,[t,gun,body,drive,y])
            if tag=='UNIT':
                time_,uid,f,wep=json.loads(data)
                units[str(wep)]+=1
            if tag in ('DO','T3'):
                uid,ok,info=json.loads(data)[-3:]
                op=info[0]
                if not ok:
                    moved['rejected-'+op]+=1
                    continue
                if op in ('tank','borg','build','lab'):
                    budget[(op,info[1])]+=1
                if op not in ('move','scout','attack','rtr','keep','stop'):continue
                if op=='attack':
                    assert info[5] in seen
                    engaged.add(uid)
                moved[op]+=1
                if uid in by:
                    prev=by[uid]
                    if (prev[4]-prev[2])*(info[4]-info[2])<0:moved['reversal']+=1
                    if info[7]>prev[7]:moved['shot']+=1
                    if prev[1:3]!=info[1:3]:moved['displaced']+=1
                by[uid]=info
                origins.append(info[2])
    return dict(units=dict(units),orders=dict(moved),maxY=max(origins,default=0),peak=max([a[1] for a in alive] or [0]),contacts=list(contacts.values()),spend=[list(k)+[v] for k,v in budget.items()])
def review(label):
    info=[]
    for row in rows(label):
        job=Path(row['job'])
        cache=HOUR/label/('view-'+job.name+'.json')
        if not cache.exists():
            cache.write_text(json.dumps(sample(job)))
        info.append(read(cache))
    if not info:return
    print(label,summary(label))
    print('Units',sum([Counter(x['units']) for x in info],Counter()).most_common(9))
    print('Actions',sum([Counter(x['orders']) for x in info],Counter()).most_common(12))
    print('Peak/maxY',[(round(x['peak']),x['maxY']) for x in info])
    print('Visible',Counter(item[1] for x in info for item in x['contacts']).most_common(10))
if __name__=='__main__':
    for label in sys.argv[1:]:review(label)
