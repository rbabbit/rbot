const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({channel:'chrome'});try{for(const id of [54,78]){
const p=await b.newPage({viewport:{width:1536,height:699},deviceScaleFactor:1.25});p.setDefaultTimeout(5000);p.on('pageerror',e=>console.log(e.message));await p.goto('file:///C:/timerApp/RBot-Replay4D/publish78/Ticker'+id+'.html');await p.locator('.feed button').first().waitFor();await p.waitForTimeout(550);console.log(await p.locator('.feed').allInnerTexts(),await p.isVisible('#research'));if(id===54)await p.screenshot({path:'ticker.png'});
await p.locator('#marks button').first().click();await p.locator('.feed button').first().waitFor({state:'hidden'});await p.click('#techToggle');console.log(await p.isVisible('#research'));await p.click('#closeTech');
let r=await p.locator('#rail').boundingBox();await p.mouse.click(r.x+r.width*46/(id===54?720:1053),r.y+5);await p.click('#play');await p.locator('.feed button').first().waitFor();await p.click('#play');console.log(await p.innerText('#clock'),await p.locator('.feed').allInnerTexts());await p.close()
}}finally{await b.close()}})()
