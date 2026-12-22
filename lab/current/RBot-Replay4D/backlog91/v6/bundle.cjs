const fs=require('fs'),crypto=require('crypto'),db=require('./live/verified.json'),manifest={}
process.chdir(__dirname)
for(const {id} of Object.values(require('./live/index.json'))){
 const name=id+'.r4',base=fs.readFileSync(['../','../../publish78/','../audit/'].map(d=>d+name).find(f=>fs.existsSync(f))),aux=fs.readFileSync('out/'+id+'.v6'),end=Buffer.alloc(8)
 end.writeUInt32LE(base.length);end.write('RB6',4)
 const sha=b=>crypto.createHash('sha256').update(b).digest('hex')
 const data=Buffer.concat([base,aux,end])
 if(sha(base)!==db[name].sha||data.length>32*1024*1024)throw Error(name)
 manifest[name]={old:sha(base),sha:sha(data),size:data.length}
}
fs.writeFileSync('manifest.json',JSON.stringify(manifest))
