"""Extract the south player's commands from one specific 4.7 replay. No private player data."""
import struct,json,zipfile
from collections import Counter
from native import sha,FIX,Path,HERE
from t4_recovery import MP

REPLAY=Path.home()/"Downloads"/"20261229_005140_multiplay_p1.wzrp"
DIGEST='b202730e406a7757dc80a7768819ec413af48bababa65285fc85d2a3437d4c87'
def uint(d,i):
    v=0
    for a,m in zip((78,95,32,70,0),(1,78,7410,237120,16598400)):
        b=d[i];i+=1
        if b<256-a:return v+b*m,i
        v+=(511-a-b)*m
    raise ValueError('invalid WZ integer')
def tile(n):
    return ((n>>1)^-(n&1))//128
def commands(raw):
    h=int.from_bytes(raw[4:8],'big')
    opts=json.loads(raw[8:8+h])['gameOptions']
    g=opts['game']
    assert g['hash']==sha(FIX/'maps/2c-RO_1v1Full_FIX.wz')
    assert g['map']=='RO_1v1Full_FIX' and (g['base'],g['power'],g['techLevel'])==(2,2,1)
    assert opts['netplay.players'][1]['position']==1 and opts['randSeed']==1015037416
    pos=h+8
    pos+=8+int.from_bytes(raw[pos+4:pos+8],'big')
    end=len(raw)-int.from_bytes(raw[-4:],'big')-8
    t=0
    while pos+4<=end:
        p,k,n=struct.unpack_from('>BBH',raw,pos)
        data=raw[pos+4:pos+4+n];pos+=4+n
        if p!=1 or not data:continue
        if k==120:t,_=uint(data,1)
        if k in (112,113,114) and data[0]==p:yield k,data,t
def extract():
    if not REPLAY.is_file():
        # Original human recording may have moved. Require the exact saved command
        # stream, the original input hash and the original packaged JS to agree.
        prev=HERE.parents[2]/'t6-scout'
        meta=json.loads((prev/'run.json').read_bytes())
        assert meta['config']['replay']==DIGEST
        snapshot=prev/'south-orders.json'
        assert sha(snapshot)=='8703b086822dd821f50b8c3eaa437bc623c904ec4818587031a2adcfd7a225de'
        assert sha(prev/'south.js')==meta['opponent_js']
        assert (prev/'south.js').read_bytes().startswith(b'const recording='+snapshot.read_bytes()+b';')
        return json.loads(snapshot.read_bytes())
    assert sha(REPLAY)==DIGEST
    with zipfile.ZipFile(MP) as z:
        ids={k:sorted(json.loads(z.read('stats/'+k+'.json'))) for k in
             ['research','structure','weapons','body','propulsion']}
    orders=[[],[]];models=[None,None];lab=[];moves=[];builds=[];rank={}
    # In this recording every new combat droid gets one individual rally order.
    # Index those separately by troop type. Group orders carry delta-coded IDs.
    counts=[0,0]
    for k,d,t in commands(REPLAY.read_bytes()):
        if k==114:
            if d[1]:
                _,j=uint(d,2);tech,_=uint(d,j)
                lab.append([t,ids['research'][tech]])
        elif k==113:
            fac,j=uint(d,1)
            if d[j]:continue
            n,z=uint(d,j+1)
            _,z=uint(d,z+n);kind,z=uint(d,z)
            assert kind in (0,10) and d[z+7]==1
            m=int(kind==10)
            spec=[ids['body'][d[z]],ids['propulsion'][d[z+2]],ids['weapons'][d[z+8]]]
            assert models[m] in (None,spec)
            models[m]=spec
            orders[m].append(t)
        else:
            typ,cmd=d[1:3]
            x,j=uint(d,3);y,j=uint(d,j)
            if typ==1:x,y=tile(x),tile(y)
            if cmd in (4,6):
                ref,j=uint(d,j);j+=2
                key=ids['structure'][ref-0xd0000]
                tx,ty=x,y
                if cmd==6:
                    x2,j=uint(d,j);y2,j=uint(d,j)
                    tx,ty=tile(x2),tile(y2)
                builds.append([t,key,x,y,tx,ty])
                continue
            assert (typ,cmd) in ((1,2),(0,3))
            n,j=uint(d,j+1);group=[];a=0
            for _ in range(n):
                delta,j=uint(d,j);a=(a+delta)&0xffffffff
                if n==1:
                    assert y in (128,132) and a not in rank
                    m=int(y==132)
                    rank[a]=counts[m]+m*1000;counts[m]+=1
                if a in rank:group.append(rank[a])
            assert len(d)==j
            if not group:
                assert n==4 and t<56000
                builds.append([t,'move',x,y,x,y]);continue
            # Store identical selections only once. Never send recorded object IDs to the engine.
            moves.append([t,cmd,x if typ else 0,y if typ else 0,group])
    assert models==[['Body5REC','HalfTrack','Cannon1Mk1'],['CyborgLightBody','CyborgLegs','CyborgFlamer01']]
    assert [len(v) for v in orders]==[100,94] and counts==[95,89] and len(lab)==18
    assert lab[0][1]=='R-Vehicle-Body05' and lab[4][1]=='R-Wpn-Flamer-Damage03'
    groups=[];seen={}
    for m in moves:
        key=tuple(sorted(m[-1]))
        if key not in seen:seen[key]=len(groups);groups.append(key)
        m[-1]=seen[key]
    return dict(orders=orders,models=models,lab=lab,builds=sorted(builds),groups=groups,moves=moves,end=606000)
def opponent(plan):
    return 'const recording='+json.dumps(plan,separators=(',',':'))+';\n'+(HERE/'t6_south.js').read_text(encoding='utf8')
if __name__=='__main__':
    z=extract();print(z['builds'],len(z['moves']),len(z['groups']),z['lab'][:2])
