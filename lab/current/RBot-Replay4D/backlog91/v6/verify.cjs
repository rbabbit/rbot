const fs=require('fs'),z=require('zlib'),assert=require('assert')
process.chdir(__dirname)
let totals=[0,0,0,0],rows=['game,edition,frames,launches,impacts,base_bytes,extra_bytes,state_mismatches']
for(let {id} of Object.values(require('../audit/index.json'))){
let f=['../','../../publish78/','../audit/'].map(p=>p+id+'.r4').find(p=>fs.existsSync(p)),size=fs.statSync(f).size
if(!fs.existsSync('out/'+id+'.v6')){rows.push([id,'legacy','','','',size,'','']);continue}
let report=JSON.parse(fs.readFileSync('out/'+id+'.report')),v=fs.readFileSync('out/'+id+'.v6'),data=JSON.parse(z.gunzipSync(v))
assert(report.framesComplete&&!report.bad&&report.bytes===v.length&&v.length+size<=32*1024*1024)
assert(data.version===6&&data.n===report.n&&data.shots.length===report.shots)
let impacts=0
for(const sh of data.shots){
 assert(sh.path[0][0]===sh.t)
 if(sh.end!=null){assert(sh.path.at(-1)[0]===sh.end);impacts++}
}
assert(report.impacts===impacts)
rows.push([id,6,data.n,data.shots.length,impacts,size,v.length,report.bad])
;[data.n,data.shots.length,impacts,v.length].forEach((v,i)=>totals[i]+=v)
}
console.log(totals);fs.writeFileSync('verification.csv',rows.join('\n'))
