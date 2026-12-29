from arena_hour import HERE,HOUR,OUT,read,sha,package
import json,zipfile,copy

def export(name,traits,policy='round2',controller='field.js',parent=None):
    dest=HOUR/name
    dest.mkdir(exist_ok=False)
    model=read(OUT/policy/'model.json')
    model['traits']=traits
    js=(HERE/controller).read_text()
    source='const T3='+json.dumps(model,separators=(',',':'),allow_nan=False)+';\n'+js
    with zipfile.ZipFile(dest/'bot.wz','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('multiplay/skirmish/rbot3.js',source)
        z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'t3-bot '+name,'js':'rbot3.js'}}))
    (dest/'params.json').write_text(json.dumps(dict(package=sha(dest/'bot.wz'),traits=traits,model=policy,parent=parent,controller=controller),indent=1))
if __name__=='__main__':
    export('joint2',dict(period=6000,interval=12000,temp={}))
    export('quick2',dict(period=1500,interval=12000,temp={}))
