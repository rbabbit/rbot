const {chromium}=require('playwright'),assert=require('assert')
;(async()=>{
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--disable-background-networking','--mute-audio']})
try{
const p=await b.newPage({viewport:{width:960,height:540}})
let errors=[]
p.on('pageerror',e=>errors.push(e.message))
await p.route('**/*',r=>r.request().url().startsWith('http://127.0.0.1:17921/')?r.continue():r.abort())
await p.goto('http://127.0.0.1:17921/bot/watch?game=91&cinema&highlights')
await p.waitForSelector('[data-ready="1"]',{timeout:18000})
await p.evaluate(()=>{const speed=document.getElementById("speed"); speed.selectedIndex=3;console.log(speed.value)});const read=()=>p.evaluate(()=>{let d=document.getElementById('view').dataset;return [d.shot,d.pose,document.getElementById('clock').textContent,d.effects]})
let last='',log=[],start=Date.now()
while(Date.now()-start<185000){
let [s,a,t,e]=await read()
const chapter=t.split(':')[0];if(chapter!==last){console.log(s,t,a,e);last=chapter;log.push([chapter,new Set()]);if(log.length>5&&chapter==="17")break}
log.at(-1)[1].add(a)
await p.waitForTimeout(160)
}
console.log(log.map(x=>x[1].size))
assert.equal(log.map(x=>x[0]).join(),'17,30,31,47,50,51,06,17')
assert(log.slice(0,-1).every(x=>x[1].size>1))
await p.keyboard.press('Escape');await p.waitForSelector('body:not(.film)')
await p.mouse.move(390,320);await p.mouse.down();await p.mouse.move(515,290,{steps:5});await p.mouse.up()
await p.keyboard.press('c');await p.waitForSelector('body.film',{timeout:3000})
await p.setViewportSize({width:390,height:844})
await p.mouse.move(180,430)
await p.screenshot({path:'battle-mobile.png'})
await p.click('#exitFilm',{timeout:3500})
await p.waitForSelector('body:not(.film)')
console.log('controls',errors);assert(!errors.length)
}finally{await b.close()}
})()



