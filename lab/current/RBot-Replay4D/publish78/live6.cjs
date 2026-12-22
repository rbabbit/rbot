const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({channel:'chrome'});try{for(const id of process.argv.slice(3)){
const p=await b.newPage({viewport:{width:1536,height:699}});p.setDefaultTimeout(18000);p.on('pageerror',e=>console.log('error',e.message));p.on('response',r=>{if(r.status()>=400)console.log(r.status(),r.url())})
await p.goto('https://wz2100.uk/bot/'+process.argv[2]+'?game='+id)
await p.locator('#army0').waitFor();let r=await p.locator('#rail').boundingBox();await p.mouse.click(r.x+r.width*(id==78?834/1053:.905),r.y+5);
await p.locator('.feed img').first().waitFor()
console.log(id,await p.locator('.score').allInnerTexts(),await p.locator('.feed').allInnerTexts())
await p.click('#techToggle');await p.locator('.logRows img').first().waitFor();await p.evaluate(()=>Promise.all([...document.querySelectorAll('img.art')].map(i=>i.decode())));await p.click('#closeTech');await p.click('#cinema');await p.waitForSelector('#exitFilm',{state:'hidden'});console.log('cinema',await p.locator('#world').boundingBox());await p.keyboard.press('Escape');await p.waitForSelector('footer');await p.click('#marks button');await p.locator('#kills0').filter({hasText:/^0$/}).waitFor();await p.close()
}}finally{await b.close()}})()

