"""Examine observed execution and fit partial-pooling regression from native unit XP."""
from population import *
import numpy as np
from collections import Counter, defaultdict

def data(job):
    for line in (job/'rbot3.0.log').open():
        tag,_,rest=line.partition('@')
        if tag in ('XP','SWITCH','TECH','UNIT','DO','FRAME'):
            yield tag,json.loads(rest)

def experience(label):
    path=HOUR/label/'feedback.json'
    if path.exists() and len(read(path))==len(rows(label)):return read(path)
    result=[]
    for row in rows(label):
        job=Path(row['job'])
        extras=defaultdict(lambda:[np.zeros((11,11)),np.zeros(11),np.zeros(11),np.zeros(3)])
        transitions=Counter(); units=Counter(); events=Counter(); timing=[]
        confirmed=Counter(); changes={}; seen=set(); now=0
        for tag,v in data(job):
            if tag=='FRAME':
                now=v[0]; seen={e[0] for e in v[2]}
            if tag=='UNIT':
                units[str(v[3])]+=1
                if ('production',v[3]) in changes:confirmed['production']+=1
            if tag=='TECH':
                if ('lab',v[1]) in changes:confirmed['lab']+=1
            if tag=='SWITCH':
                t,h,alt,sel=v[:4]
                assert alt!=sel
                transitions[(h,alt,sel)]+=1
                if len(timing)<12:timing.append(v)
            if tag=='DO':
                uid,ok,info=v
                if not ok:continue
                if info[0]=='attack':assert info[5] in seen
                events[info[0]]+=1
                if info[0] in ('lab','tank','borg') and info[1]!='wait':
                    # A completion after a switch is supporting evidence, not exact queue attribution.
                    if any(h==info[0] and s==info[1] for h,a,s in transitions):
                        changes[('lab' if info[0]=='lab' else 'production',info[1])]=now
            if tag!='XP':continue
            t,ctx,group=v
            x=np.asarray(ctx)
            for weapon,(n,g,l) in group.items():
                second=n*1.5
                xx,xg,xl,s=extras[weapon]
                xx+=np.outer(x,x)*second
                xg+=x*g;xl+=x*l
                s+=[second,g,l]
        result.append(dict(job=str(job),units=units,events=events,changed=[list(k)+[v] for k,v in transitions.items()],
            first=timing,subsequent_completions=confirmed,stats={k:[q.tolist() for q in v] for k,v in extras.items()}))
    path.write_text(json.dumps(result))
    return result

def regress(labels,loss,ridge):
    allrows=defaultdict(lambda:[np.zeros((11,11)),np.zeros(11),np.zeros(3)])
    for label in labels:
        for r in experience(label):
            for k,(xx,g,l,s) in r['stats'].items():
                block=allrows[k]
                block[0]+=xx;block[1]+=np.array(g)-loss*np.array(l);block[2]+=s
    center=np.linalg.solve(sum(v[0] for v in allrows.values())+ridge*np.eye(11),sum(v[1] for v in allrows.values()))
    result={}
    for k,(xx,xy,s) in allrows.items():
        result[k]=(np.linalg.solve(xx+ridge*np.eye(11),xy+ridge*center)-center).tolist()
    return result
def brief(label):
    samples=experience(label)
    print(label,summary(label))
    switches=Counter()
    xp=Counter()
    for row in samples:
        for h,a,s,v in row['changed']:switches[h]+=v
        for k,(_,_,_,(t,g,l)) in row['stats'].items():xp[k]+=round(g,2)
    print('Changed',switches,'XP',xp.most_common(6))
    print('Units',sum([Counter(r['units']) for r in samples],Counter()).most_common(7))
if __name__=='__main__':
    for label in sys.argv[1:]:brief(label)
