const {chromium}=require('playwright');
(async()=>{const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--mute-audio']})
try{
const p=await browser.newPage({viewport:{width:960,height:580}})
p.on('pageerror',e=>console.log(e.message))
async function probe(label){
 const v=await p.evaluate(async()=>{const out=[],c=document.querySelector('#map').getContext('2d'),rail=document.querySelector('#rail'),start=+rail.ariaValueNow;
 const until=performance.now()+15000;
 while(performance.now()<until){
 await new Promise(r=>requestAnimationFrame(r))
 const t=+rail.ariaValueNow;if(out.at(-1)?.[0]===t)continue;
 const a=c.getImageData(0,0,390,100).data;let x=0,y=0,n=0;for(let i=0;i<a.length;i+=4)if(a[i]===255&&a[i+1]===255&&a[i+2]===255){x+=(i/4)%390;y+=Math.floor(i/1560);n++}
 out.push([t,Math.round(x/n),Math.round(y/n)]);if(t>=start+3)break
 }return out})
 console.log(label,v)
}
for(const suffix of ['','&scene=bomb&still']){
await p.goto('https://wz2100.uk/bot/watch?game=91'+suffix)
await p.waitForSelector('[data-ready="1"]')
if(!suffix){await p.click('#arty');await p.click('#follow');await probe('Follow');await p.click('#bomb')}
await p.click('#cinema');await p.waitForSelector('body.film');await probe(suffix||'regular after bomb')
await p.screenshot({path:'v6/cinema'+(suffix?'scene':'regular')+'.png'})
}
}finally{await browser.close()}})()
