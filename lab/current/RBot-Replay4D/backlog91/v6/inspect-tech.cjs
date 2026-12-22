const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--mute-audio']})
try{
const p=await b.newPage({viewport:{width:1560,height:790}})
await p.goto((process.argv[2]||'https://wz2100.uk')+'/bot/watch?game=91')
await p.waitForSelector('[data-ready="1"]')
await p.click('#play')
const r=await p.locator('#rail').boundingBox()
await p.mouse.click(r.x+r.width*3139/5385,r.y+r.height/2)
await p.getByText('Plasmite Bomb',{exact:true}).first().waitFor({state:'visible',timeout:5000})
await p.evaluate(()=>Promise.all([...document.querySelectorAll('header img.art')].map(i=>i.decode())))
console.log(await p.evaluate(()=>[clock.textContent,...[...document.querySelectorAll('header img.art')].map(i=>[i.parentElement.title,i.naturalWidth,i.src.slice(-30)])]))
await p.screenshot({path:process.argv[2]?'local-research.png':'public-research.png',clip:{x:0,y:0,width:1560,height:175}})
}finally{await b.close()}})()
