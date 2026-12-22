const {chromium}=require('playwright'),assert=require('assert')
process.chdir(__dirname)
;(async()=>{
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--disable-background-networking','--mute-audio']})
try{
const p=await b.newPage({viewport:{width:1000,height:620}})
let errors=[]
p.on('pageerror',e=>{errors.push(e.message);console.log(e.stack.slice(0,280))})
p.on('response',r=>{if(!r.ok())console.log(r.url(),r.status())})
await p.route('**/replay6/watch2.js',async r=>{let reply=await r.fetch(),s=await reply.text();s=s.replace('window.onresize=resize;',`window.check={plan,chapters,seek(t,i){playing=false;time=t;override6=i===null?null:chapters[i];draw();return [view.dataset.shot,view.dataset.pose,view.dataset.effects]},start(){playing=true}};window.onresize=resize;`);await r.fulfill({response:reply,body:s})})
await p.goto('http://127.0.0.1:17918/bot/watch?game=91&cinema')
await p.waitForSelector('[data-ready="1"]',{timeout:12500})
let times=await p.evaluate(()=>check.chapters.map(x=>x.at))
console.log(times)
for(let i=0;i<times.length;i++){
 let t=times[i],a=await p.evaluate(([t,i])=>check.seek(t,i),[t,i])
 console.log(i,a.join(' '))
 await p.screenshot({path:'take'+i+'.png'})
}
console.log(await p.evaluate(()=>check.plan.reduce((acc,x)=>{let k=x.wide?'wide':x.type;acc[k]=(acc[k]||0)+1;return acc},{})))
for(const t of [0,4,18,34,1044,1863,2831,3062,5384]){
 const pose=await p.evaluate(t=>check.seek(t,null),t);assert(!/NaN/.test(pose[1]));console.log(t,...pose)
}
await p.keyboard.press('Escape');await p.waitForSelector('body:not(.film)')
await p.click('#bomb');await p.click('#cinema');await p.waitForSelector('body.film')
await p.waitForSelector('[data-shot="strike"]',{timeout:4500})
console.log(await p.evaluate(()=>[view.dataset.shot,view.dataset.pose,clock.textContent]))
assert(!errors.length)
}finally{await b.close()}
})()

