const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const code=fs.readFileSync(__dirname+'/multiplay/skirmish/rbot.js','utf8');
for (const me of [0,1]){
 const timers=[],orders=[];
 const ctx=vm.createContext({me,startPositions:[{x:22,y:16},{x:15,y:134}],mapWidth:37,mapHeight:150,
  gameTime:10000, setTimer:(n,t)=>timers.push(n), DORDER_ATTACK:3,DORDER_MOVE:2,DORDER_SCOUT:28,DORDER_STOP:1,
  DORDER_RECYCLE:21,DROID:0,Stats:{Weapon:{light:{MaxRange:960}}},
  orderDroidObj:(...x)=>{orders.push(x);return true},orderDroid:(...x)=>orders.push(x),assert});
 vm.runInContext(code,ctx);
 assert.equal(timers.length,3);
 for(const k of timers)assert.equal(typeof ctx[k],'function');
 vm.runInContext(`
 const p=tile(44,0);
 assert(Math.abs(depth(p)-44)<1);
 assert.deepEqual(tile(0,0),{x:home.x,y:home.y});
 const d={id:7,player:me,type:DROID,x:12,y:20,health:100,weapons:[{fullname:'light',id:'Cannon1Mk1',lastFired:0,armed:100}]};
 assert.equal(rangeOf(d),7.5);
 const out={e:{x:20,y:20,id:32,health:80},count:0,capacity:3,priority:0};
 const near={e:{x:15,y:20,id:31,health:80},count:0,capacity:3,priority:9};
 assert.equal(choose(d,7.5,[out,near]),near);
 out.e.x=19;assert.equal(choose(d,7.5,[out,near]),out);
 out.count=8;assert.equal(choose(d,7.5,[out,near]),near);
 observe([d],[near.e]);engage(d,near);d.order=DORDER_ATTACK;
 gameTime+=3500;assert.equal(engage(d,near),false);
 d.weapons[0].lastFired=gameTime;d.health=72;observe([d],[]);
 assert.equal(sector(d).shots,1);assert.equal(sector(d).hurt,28);
 assert.equal(sector(d).dealt,0);assert(engage(d,near));
 moveTo(d,d,DORDER_MOVE);assert.equal(instructions[7],undefined);
 const group=Array.from({length:60},(_,i)=>({...d,id:100+i,...p}));
 const contact={...d,id:80,...tile(50,0)};
 sector(p).hurt=800;decide(group,[contact]);assert.equal(stance,'withdraw');
 const anchor=fallback;gameTime+=500;decide(group,[contact]);assert.equal(fallback,anchor);
 decide(group,[{...contact,...tile(14,0)}]);assert.equal(stance,'defend');
 `,ctx);
 assert.equal(orders.length,2);
}
console.log('Both orientations passed isolated decision checks');
