// Executed against the actual generated opponent, outside the game.
const assert=require('node:assert/strict');
const me=1, mapHeight=150, mapWidth=37, DORDER_MOVE=2, DORDER_ATTACK=3, DORDER_RECYCLE=5, DORDER_RTR=14,
 DROID_CONSTRUCT=10,DROID_CYBORG=5,FACTORY=1,CYBORG_FACTORY=2,RESEARCH_LAB=3,BUILT=1;
const getResearch=()=>({done:true}),componentAvailable=()=>true,structureIdle=()=>true;
let gameTime=0,own=[],orders=[],made=[],seen=[],open=true,reachable=true;
const shops=Array.from({length:5},(_,n)=>({id:2000+n,status:BUILT,modules:2}));
const enumStruct=(p,k)=>open&&k===CYBORG_FACTORY?shops:[],enumDroid=p=>own;
const dump=x=>seen.push([x.split('@')[0],JSON.parse(x.split('@')[1])]);
const buildDroid=f=>{made.push([gameTime,f.id]);return true;};
const droidCanReach=()=>reachable,orderDroidLoc=(d,o,x,y)=>{orders.push([d.id,x,y]);return true;};
for(gameTime=8252;gameTime<10200;gameTime+=250)factories();
assert.equal(made.length,5);assert.equal(new Set(made.map(r=>r[1])).size,5);
open=false;buildIdx=recording.builds.length;
function add(id,y=100){
 const d={id,y,x:16,health:100,player:me,droidType:id%2?DROID_CYBORG:0,weapons:[{id:id%2?"CyborgFlamer01":"Cannon1Mk1"}]};
 [d.body,d.propulsion]=recording.models[id%2];
 eventDroidBuilt(d,shops[id%shops.length]);own.push(d);return d;
}
for(let n=0;n<119;n++)add(n);
own.push({id:5000,player:me,droidType:DROID_CONSTRUCT,health:100,weapons:[]});
own.push({id:5001,player:me,health:100,weapons:[{id:"CyborgCannon"}]});
const last=add(119,130);
for(gameTime=180000;gameTime<=720000;gameTime+=1000)southTick();
assert.equal(wave,null);assert.ok(orders.every(x=>x[2]>=75));
last.y=100;last.order=DORDER_RTR;southTick();assert.equal(wave,null);
last.order=0;last.health=0;southTick();assert.equal(wave,null);
last.health=100;reachable=false;southTick();assert.equal(wave,null);
reachable=true;orders=[];southTick();
assert.equal(wave.members.size,120);assert.equal(orders.length,120);
assert.ok(orders.every(r=>r[2]<75));
assert.equal(seen.filter(v=>v[0]==="SPUSH").length,1);
for(const d of own)d.y=68;
gameTime+=5100;southTick();
assert.equal(wave.crossed.size,120);
own=[];gameTime+=500;southTick();assert.equal(wave,null);
for(let i=0;i<119;i++)add(6000+i);
gameTime+=120000;orders=[];southTick();
assert.ok(orders.every(r=>r[2]>=75));assert.equal(wave,null);
add(6119);gameTime+=500;southTick();assert.equal(wave.members.size,120);
console.log(JSON.stringify({sample:seen.filter(r=>r[0]==="SBUILT").slice(0,3).map(r=>r[1]),factories:made.length,pushes:serial,minimum:minPush,route:recording.moves[opener].slice(0,4)}));
