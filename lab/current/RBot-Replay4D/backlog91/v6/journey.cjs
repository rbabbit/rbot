const {chromium}=require('playwright'),assert=require('assert')
;(async()=>{
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--disable-background-networking','--mute-audio']})
try{
const p=await b.newPage({viewport:{width:1360,height:800}}),errors=[]
p.setDefaultTimeout(35000)
p.on('pageerror',e=>{errors.push(String(e));console.log(e.message)})
p.on('response',r=>{if(!r.ok())errors.push(r.status()+r.url())})
const until=async(fn,arg)=>{const deadline=Date.now()+50000;while(Date.now()<deadline){if(await p.evaluate(fn,arg))return;await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>r())))}throw Error(String(fn))};const go=async key=>{await p.goto('http://127.0.0.1:17917/bot/watch?game='+key);await p.waitForSelector('[data-ready="1"]')}
await go('91&demo')
for(let [k,t] of [['arty','31:03'],['bomb','47:11'],['plasma','51:02']]){
 await until(([t,k])=>clock.textContent===t&&+view.dataset.effects.split(',')[k==='arty'?0:1]>0,[t,k])
 console.log(k,await p.evaluate(()=>[clock.textContent,view.dataset.effects]))
}
await p.click('#play')
await p.click('#audioBtn')
await until(()=>listen.textContent==='Mute sound')
await p.locator('#gunVol').evaluate(e=>{e.value=39;e.dispatchEvent(new Event('input'))})
await p.click('#mixClose')
await p.click('#cinema');await p.waitForSelector('body.film')
await p.keyboard.press('Escape');await p.waitForSelector('body:not(.film)')
await p.click('#techToggle');await p.locator('#research [data-jump]').first().click()
await p.click('#wide');await p.click('#follow')
await p.click('#bomb');await until(()=>clock.textContent==='47:11'&&view.dataset.effects.split(',')[1]>0)
await p.click('#play')
console.log('controls ok',await p.evaluate(()=>[clock.textContent,audioBtn.textContent]))
await go('93')
await until(()=>listen.textContent==='Mute sound'&&gunVol.value==='39')
await until(()=>clock.textContent==='00:01')
console.log('autoplay and volume restored',errors)
assert(!errors.length)
}finally{await b.close()}
})()

