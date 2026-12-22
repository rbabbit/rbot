const vm=require('vm'),assert=require('assert'),s=require('fs').readFileSync('controller.js','utf8')
const chat=s.slice(s.indexOf('// Banter uses'),s.indexOf('// Isolated movement'))
let past='', pool
function run(name,memory){
 let out=[],ids=[],p={Math,playerData:[{}, {name,isHuman:true}],chat:(i,t)=>{out.push(t);return true},debug:s=>ids.push(s.split(' ')[1]),setTimer:()=>{},gameTime:5000,me:0,ALL_PLAYERS:-1,maxPlayers:2,isMultiplayer:true,FACTORY:1,CYBORG_FACTORY:2,built:()=>[]}
 vm.createContext(p);vm.runInContext(chat.replace('RBCHATMEM',memory).replace('RBCHATSEED','1')+';this.pool=rbPhrases;',p);pool=p.pool
 p.battleChat();return {out,ids,p}
}
for(let i=0;i<12;i++){
 const {ids,out}=run('МУРАД','L'+past)
 assert(!past.match(/../g)?.includes(ids[0]) && parseInt(ids[0],16)>=24 && parseInt(ids[0],16)<36)
 past+=ids[0]
}
assert.equal(run('Another','L'+past).ids[0],past.slice(0,2))
const a=run('МУРАД','N')
assert(a.out[0].includes('МУРАД'))
const b=run('Zed','N')
assert(b.out[0].includes('Zed'))
for(let i=0;i<6;i++){
 b.p.gameTime+=179999;b.p.rbLine(['air','factory','base','quiet','contact','losses'][i])
 assert.equal(b.out.length,Math.min(i+1,4))
 b.p.gameTime++;b.p.rbLine(['air','factory','base','quiet','contact','losses'][i])
}
assert.equal(b.out.length,4);assert.equal(b.out.filter(x=>x.includes('Zed')).length,1)
console.log('PASS names, cooldown, four-line limit, repeat selection')

for (const event of ['air','breach','contact','advance','base','losses','quiet','factory','withdraw']){
 const {p,out,ids}=run('Zed','N')
 const enemy=y=>Array.from({length:10},(_,i)=>({type:1,id:i,y,isVTOL:event==='air'}))
 let foes=enemy(event==='breach'?7:39)
 if(['advance','quiet','factory','losses'].includes(event))foes=[]
 Object.assign(p,{DROID:1,home:{x:0,y:0},goal:{x:0,y:130},mapWidth:35,mapHeight:150,ENEMIES:4,enumRange:()=>foes,guns:()=>true,enumDroid:()=>Array(32).fill({y:event==='base'?125:55}),depth:d=>d.y,uy:1,wallY:40,span:130,killed:0,losses:0,released:['advance','base'].includes(event),distance:(a,b)=>Math.abs(a.y-b.y)})
 p.gameTime=184000
 p.built=()=>[1];p.battleChat()
 if(event==='factory')p.built=()=>[]
 if(event==='losses')p.losses=10
 if(event==='withdraw')foes=enemy(55)
 p.gameTime=event==='quiet'?780000:187000
 p.battleChat()
 assert(pool[event].some(x=>x[0]===ids[1]),event+' '+JSON.stringify(out))
}
console.log('PASS nine battlefield triggers')
