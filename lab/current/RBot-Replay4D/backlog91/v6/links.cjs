const {chromium}=require('playwright'),fs=require('fs'),crypto=require('crypto'),assert=require('assert')
;(async()=>{
let b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--disable-background-networking','--mute-audio']})
try{
let p=await b.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true})
p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,120))});await p.goto('https://wz2100.uk/bot/watch?game=91&scene=bomb&still')
await p.waitForSelector('[data-ready="1"]')
await p.screenshot({path:'v6/mobile-live.png'})
for(const w of [390,1440]){
await p.setViewportSize({width:w,height:844})
let a=p.locator('a.getReplay:visible')
assert.equal(await a.count(),1)
let [dl]=await Promise.all([p.waitForEvent('download'),a.click()])
let hash=crypto.createHash('sha256').update(fs.readFileSync(await dl.path())).digest('hex')
assert.equal(hash,require('./live/verified.json')['91.zip'].sha)
console.log('download',w,dl.suggestedFilename())
}
await p.click('#plasma')
await p.waitForSelector('#view[data-ready="1"]')
await p.getByText('51:02',{exact:true}).waitFor()
console.log(await p.evaluate(()=>[clock.textContent,view.dataset.effects]))
}finally{await b.close()}
})()


