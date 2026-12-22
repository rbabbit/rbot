const {chromium}=require('playwright');
(async()=>{let b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--mute-audio']})
try{
const p=await b.newPage({viewport:{width:1440,height:900}})
p.on('pageerror',e=>console.log(e.message))
await p.goto('https://wz2100.uk/bot');await p.waitForSelector('a[href*="watch"]')
console.log((await p.locator('body').innerText()).slice(0,370),await p.locator('a[href*="watch"]').count())
await p.screenshot({path:'post600.png'})
await p.goto('https://wz2100.uk/bot/watch?game=99');await p.getByText('Replay unavailable.',{exact:false}).waitFor({timeout:6000})
console.log('short replay unavailable')
}finally{await b.close()}})()
