const fs=require('fs'), zlib=require('zlib'),vm=require('vm');
const inputs=vm.runInThisContext(fs.readFileSync('inputs.js','utf8')+'\ninputs;');
const stats=JSON.parse(fs.readFileSync('../../DumbBot-EngineReview/warzone2100-4.7.0/data/mp/stats/weapons.json'));
for(let j=Number(process.argv[2]);j<Number(process.argv[3]);j++){
 const m=1-j%2,sign=m===0?1:-1,actions=JSON.parse(fs.readFileSync('samples/'+j+'.json'));
 const frames=new Map();
 for(const line of zlib.gunzipSync(fs.readFileSync('samples/'+j+'.gz')).toString().trim().split('\n')){
  const [t,p,n,rows]=JSON.parse(line);
  if(!frames.has(t))frames.set(t,[[],[]]);
  for(const row of rows){
   row.push(stats[row[4]].longRange/128);
   frames.get(t)[p].push(row);
  }
 }
 const out=[];
 for(const [t,both] of frames){
  const act=actions[t],us=both[m].filter(d=>d[5]!==21),them=both[1-m];
  if(!us.length||!them.length||!act)continue;
  const front=us.map(d=>d[2]).sort((a,b)=>sign*(b-a))[Math.floor(us.length*.15)];
  for(const d of us){
   const a=act[d[0]];
   if(!a||d[5]===14||d[5]===13)continue;
   const x=inputs(d,us,them,sign,t,front);
   if(!x)continue;
   const delta=sign*(a[2]-d[2]);
   const label=a[0]===14||a[0]===13?3:delta>1?2:delta< -1?0:1;
   out.push([...x,label]);
  }
 }
 fs.writeFileSync('samples/'+j+'.bin',Buffer.from(Float32Array.from(out.flat()).buffer));
 console.log(j,out.length);
}
