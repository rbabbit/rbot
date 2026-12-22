const {chromium}=require('playwright'),assert=require('assert')
;(async()=>{
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--mute-audio']})
try{
const p=await b.newPage({viewport:{width:920,height:520}})
let errors=[]
p.on('pageerror',e=>errors.push(e.message))
p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+r.url())})
p.setDefaultTimeout(25000)
const read=()=>p.evaluate(()=>{let d=document.getElementById('view').dataset;return [d.shot,d.pose,document.getElementById('clock').textContent,d.effects]})
const ids=Object.values(require("./filtered-battle-index.json")).filter(x=>x.view&&!Object.values(require("./battle-index.json")).some(y=>y.id===x.id&&y.view)).map(x=>x.id)
for(const id of ids){
errors=[]
try{
await p.goto('https://wz2100.uk/bot/watch?game='+id,{waitUntil:'domcontentloaded'})
await p.waitForSelector('[data-ready="1"]')
assert(await p.locator('script[src*="cinema-9879ed297f5f"]').count())
for(const k of id===91?['bomb','arty','plasma']:['opening']){
if(k!=='opening')await p.click('#'+k);else await p.getByText('Peak fire').first().click()
await p.click('#cinema');await p.waitForSelector('body.film')
const a=await read()
let z=a,start=Date.now()
while((z[2]===a[2]||!z[1]||z[1]===a[1])&&Date.now()-start<3200){await p.waitForTimeout(150);z=await read()}
console.log(id,k,z[0],z[2],a[1]===z[1]?'held':'moving');assert(z[1].endsWith(",-1.571")&&z[0]&&(z[1]!==a[1]||z[0]==='formation'||z[0]==='base')&&!z[1].includes('NaN')&&z[2]!==a[2])
if(id===91){await p.waitForTimeout(1550);await p.screenshot({path:'battle-site-'+k+'.png'});console.log(k,await read())}
await p.keyboard.press('Escape');await p.waitForSelector('body:not(.film)')
}
console.log(id,errors.length?errors:'OK')
}catch(e){console.log(id,'FAILED',e.message.slice(0,190),errors)}
}
}finally{await b.close()}
})()



