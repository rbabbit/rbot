const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const src=fs.readFileSync('../rbot2/multiplay/skirmish/rbot2.js','utf8');
const [x,y]=JSON.parse(fs.readFileSync('samples/test.json'));
for(const me of [0,1]){
 const out=[],timers=[];
 const ctx=vm.createContext({me,startPositions:[{x:22,y:16},{x:15,y:134}],mapWidth:37,mapHeight:150,gameTime:300002,
  setTimer:n=>timers.push(n),DROID:0,DORDER_RECYCLE:21,DORDER_ATTACK:3,DORDER_MOVE:2,DORDER_SCOUT:28,DORDER_STOP:1,DORDER_RTR:14,
  Stats:{Weapon:{gun:{MaxRange:960}}},orderDroidLoc:(...args)=>out.push(args),droidCanReach:()=>true});
 vm.runInContext(src,ctx);
 assert.equal(timers.length,3);
 for(const n of timers)assert.equal(typeof ctx[n],'function');
 let errors=0;
 for(let i=0;i<x.length;i++)if(ctx.infer(x[i])!==y[i])errors++;
 console.log('model export disagreements',errors,'of',x.length);
 assert(errors<3);
 const d={id:1,type:0,health:100,x:16,y:me?105:45,order:0,canHitGround:true,weapons:[{fullname:'gun',id:'Cannon1Mk1',armed:100,lastFired:0}]};
 const enemy={...d,id:2,y:d.y+(me?-11:11)};
 assert.equal(ctx.contactOrder(d,ctx.readLine([d],[]),true,false),false);
 assert.equal(ctx.contactOrder(d,ctx.readLine([d],[enemy]),true,false),true);
 assert(out.length);
 assert(out[0][2]>0&&out[0][2]<37&&out[0][3]>0&&out[0][3]<150);
}
const verify=vm.createContext({me:0,startPositions:[{x:22,y:16},{x:15,y:134}],mapWidth:37,mapHeight:150,setTimer:()=>{}});
vm.runInContext(src,verify);
let correct=0,total=0;
const matrix=Array.from({length:4},()=>[0,0,0,0]);
for(const i of [8,9]){
 const buf=fs.readFileSync('samples/'+i+'.bin');
 const rows=new Float32Array(buf.buffer,buf.byteOffset,buf.length/4);
 for(let k=0;k<rows.length;k+=17){
  const actual=rows[k+16],pred=verify.infer(rows.subarray(k,k+16));
  matrix[actual][pred]++;
  total++;if(pred===actual)correct++;
 }
}
console.log(matrix,correct,total,correct/total);
assert.equal(total,116204);
