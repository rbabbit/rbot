const fs=require('fs'),z=require('zlib'),readline=require('readline'),defs=require('./defs.json')
process.chdir(__dirname+'/..')
async function pack(id){
let f=id+'.r4',d=z.gunzipSync(fs.readFileSync([f,'../publish78/'+f,'audit/'+f].find(x=>fs.existsSync(x)))),end=d.length-4-d.readUInt32LE(d.length-4),meta=JSON.parse(d.subarray(end,-4)),a=new Uint16Array(d.buffer,d.byteOffset,end/2)
let index=new Map(meta.map((m,j)=>[m[5],j])),i=2,n=0,sum=0,alive=new Map(),s={},shots=[],lookup=new Map(),bad=0,old={},types={},impacts=0
for await(const line of readline.createInterface({input:fs.createReadStream('v6/out/'+id+'.gz').pipe(z.createGunzip()),crlfDelay:Infinity})){
let t=line[0]
if(t==='S'){
let b=line.indexOf(' ',2)+1,h=line.indexOf(' ',b),u=+line.slice(b,h),j=index.get(u)
if(j==null)continue
if(!defs.armed.includes(meta[j][2])){let tail=line.slice(line.indexOf(' ',h+1));if(old[u]===tail)continue;old[u]=tail}
}
let v=line.split(' '),time=+v[1]-102,key=+v[2]
if(t==='T'){
let g=a[i++],q=a[i++]
while(g--){let j=a[i++];sum-=alive.get(j);alive.delete(j)}
while(q--){let j=a[i],x=meta[j][5]*31+a[i+1]*17+a[i+2]*103+a[i+4]*67;sum+=x-(alive.get(j)||0);alive.set(j,x);i+=7}
if(n*100!==time||alive.size!==key||(sum>>>0)!==+v[3]){if(!bad)console.log('mismatch',id,n,time,alive.size,key,sum>>>0,v[3]);bad++}
n++
}else if(t==='D'||t==='S'){
let j=index.get(key);if(j!=null)(s[j]??=[]).push([time,...v.slice(3).map(Number)])
}else if(t==='L'){
let w=v[7],shot={t:time,w,p:+v[6],src:+v[3],target:+v[4],slot:+v[14],dest:v.slice(11,14).map(Number),path:[[time,...v.slice(8,11).map(Number)]]}
shots.push(shot);lookup.set(key,shot);types[w]=(types[w]||0)+1
}else{
let sh=lookup.get(key);if(!sh)throw Error('unknown shot')
let pt=[time,...v.slice(3,6).map(Number)]
if(time>=sh.path.at(-1)[0])sh.path.push(pt)
if(t==='I'){sh.hit=+v[6];sh.end=time;impacts++;lookup.delete(key)}
}}
shots.sort((a,b)=>a.t-b.t)
let data=z.gzipSync(JSON.stringify({version:6,n,s,shots}),{level:5}),info={id,n,bad,framesComplete:i===a.length,shots:shots.length,impacts,types,bytes:data.length}
console.log(id,n,bad,i===a.length,shots.length,impacts,data.length)
fs.writeFileSync('v6/out/'+id+'.report',JSON.stringify(info))
if(!bad&&i===a.length)fs.writeFileSync('v6/out/'+id+'.v6',data)
}
;(async()=>{for(let id of process.argv.slice(2))if(fs.existsSync('v6/out/'+id+'.gz')&&true)await pack(id)})()

