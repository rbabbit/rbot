const {chromium}=require('playwright');
(async()=>{let b=await chromium.launch({channel:'chrome'});try{
let p=await b.newPage({viewport:{width:1536,height:699},deviceScaleFactor:1.25});p.on('pageerror',e=>console.log('error',e.message));p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,160))});p.on('response',r=>{if(!r.ok()||r.url().endsWith('r4'))console.log(r.url(),r.status())});p.setDefaultTimeout(25000);
for(let id of process.argv.slice(2)){
await p.goto('https://wz2100.uk/bot/watch?game='+id);await p.locator('#err').waitFor({state:'hidden',timeout:18000});
console.log(await p.title(),await p.innerText('#err'),await p.innerText('#duration'));await p.click('#play');await p.waitForTimeout(1700);await p.click('#play');await p.click('#techToggle');await p.locator('#marks button').nth(3).click();await p.waitForTimeout(250);console.log(await p.innerText('#clock'),(await p.innerText('#research')).slice(0,95));await p.screenshot({path:id+'.png'});let r=await p.locator('#map').boundingBox();await p.mouse.move(r.x+12,r.y+30);await p.mouse.down();await p.mouse.move(r.x+r.width-30,r.y+25,{steps:14});await p.mouse.up();await p.click('#wide');await p.click('#follow')}
}finally{await b.close()}})()

