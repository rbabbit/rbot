const {chromium}=require('playwright')
;(async()=>{
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--disable-background-networking']})
try{
let p=await b.newPage({viewport:{width:1360,height:800}})
p.on('pageerror',e=>console.log(e.stack.slice(0,400)))
p.on('response',r=>{if(!r.ok())console.log(r.status(),r.url().slice(0,90))})
p.on('console',msg=>{if(msg.type()==='error')console.log(msg.text().slice(0,180))})
for(const key of process.argv.slice(2)){
let game=Number(key)||91,mobile=key==='mobile'
await p.setViewportSize(mobile?{width:390,height:844}:{width:1360,height:800})
await p.goto('http://127.0.0.1:17917/bot/watch?game='+game+'&scene='+(mobile?'bomb':key)+'&still')
await p.waitForSelector('[data-ready="1"]',{timeout:16000})
await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))
console.log(key,await p.evaluate(()=>[clock.textContent,view.dataset.effects,gameid.textContent,document.documentElement.scrollWidth]))
await p.screenshot({path:__dirname+'/'+key+'.png'})
}
}finally{await b.close()}
})()
