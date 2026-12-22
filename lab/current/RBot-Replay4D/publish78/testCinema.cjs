const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({channel:'chrome'});try{for(const id of [78,54]){
const p=await b.newPage({viewport:{width:1536,height:699}});p.setDefaultTimeout(6000);p.on('pageerror',e=>console.log(e.message));await p.goto('file:///C:/timerApp/RBot-Replay4D/publish78/Cinema'+id+'.html');await p.locator('.feed button').first().waitFor()
await p.click('#wide');await p.click('#cinema');await p.waitForSelector('#exitFilm',{state:'hidden'});console.log(id,await p.locator('#world').boundingBox(),await p.innerText('#clock'),await p.isVisible('header'));if(id===78)await p.screenshot({path:'cinema.png'})
await p.keyboard.press('Escape');await p.waitForSelector('#wide.on');await p.keyboard.press('c');await p.click('#exitFilm');await p.waitForSelector('#wide.on');console.log(await p.isVisible('footer'),await p.innerText('#play'));await p.close()
}}finally{await b.close()}})()
