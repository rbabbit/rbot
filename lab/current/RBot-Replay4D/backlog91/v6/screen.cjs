const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert')
process.chdir(__dirname)
;(async()=>{
const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--disable-background-networking','--mute-audio']})
try{
const direct=process.argv.includes('live'),url=direct?'https://wz2100.uk/bot':'http://127.0.0.1:17917/bot',errors=[]
const p=await browser.newPage({viewport:{width:1440,height:840}})
p.on('pageerror',e=>{console.log(String(e));errors.push(e.message)})
p.on('response',r=>{if(!r.ok()&&r.status()!==304){console.log(r.status(),r.url());errors.push(r.status())}})
if(!direct)await p.route('**/*',async rt=>{
 let u=new URL(rt.request().url()),s=u.pathname
 if(s==='/bot/watch')return rt.fulfill({path:'watch.prod',contentType:'text/html; charset=utf-8'})
 if(s.startsWith('/bot/v5/replay6/'))return rt.fulfill({path:'prod/'+s.split('/').at(-1)})
 if(s.endsWith('.r4'))return rt.fulfill({path:s.split('/').at(-1).replace('r4','future'),contentType:'application/octet-stream'})
 return rt.continue()
})
if(direct){
await p.goto(url)
await p.waitForSelector('#feed a.watch')
assert(!await p.locator('#feed .dl').count())
await p.screenshot({path:'battle-log.png'})
console.log('battle log',await p.locator('#feed a.watch').count())
}
for(const id of process.argv.slice(2).filter(x=>/^\d+$/.test(x))){
 await p.goto(url+'/watch?game='+id+(id==='91'?'&scene=arty&still':''))
 await p.waitForSelector('[data-ready="1"]',{timeout:40000})
 let info=await p.evaluate(()=>[gameid.textContent,clock.textContent,view.dataset.effects,document.querySelector('.getReplay').getAttribute('href'),document.querySelector('.getReplay').getBoundingClientRect().x])
 console.log(id,info.join(' '))
 assert(info[0].includes('V6')&&info[3]==='/bot/archive/'+id+'.zip'&&info[4]>0)
 if(['63','84','91','92'].includes(id))await p.screenshot({path:(direct?'live':'trial')+id+'.png'})
}
assert(!errors.length)
}finally{await browser.close()}
})()

