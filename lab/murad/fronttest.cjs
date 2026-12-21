const assert=require("node:assert/strict"),fs=require('fs'),vm=require('vm')
const src=fs.readFileSync(process.argv[2],'utf8')
for(const me of [0,1]){
 let records=[]
 let ctx={assert,me,gameTime:900002,debug:s=>records.push(s),startPositions:[{x:18,y:16},{x:18,y:128}],mapHeight:144,mapWidth:37,setTimer(){},DORDER_RTR:14,DROID:0,FACTORY:1,CYBORG_FACTORY:2,enumStruct(){return Array(5).fill({status:1})},BUILT:1}
 vm.runInNewContext(src+'\n'+`
released=true
function line(n,away,health=100){return Array.from({length:n},(_,i)=>({canHitGround:true,order:2,id:i,health,x:18,y:wallY+(i<away?10:-5)*Math.sign(uy)}))}
let opposition=line(76,76).map(e=>({...e,type:DROID}))
function ticks(n,a,enemies){
 for(let i=0;i<n;i++){rotateLine(a,enemies,5,false);gameTime+=500}
}
ticks(44,line(78,19),opposition)
assert.equal(frontPhase,'deploy')
assert(!regroupSince)
ticks(20,line(78,76),opposition)
assert.equal(frontPhase,'engaged')
losses+=20
ticks(18,line(35,30,48),opposition)
assert(regroupSince>0)
ticks(34,line(40,0),[])
assert.equal(regroupSince,0)
assert.equal(frontPhase,'deploy')
const wounded=line(40,39,20)
assert(Object.keys(rotateLine(wounded,opposition,5,false)).length<=5)
regroupSince=gameTime;lastGrowth=gameTime;frontPhase='rally'
ticks(185,line(19,18,52),[])
assert.equal(regroupSince,0)
`,ctx)
 console.log(me,records)
}
