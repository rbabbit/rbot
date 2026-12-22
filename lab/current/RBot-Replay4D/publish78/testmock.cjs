const {chromium}=require('playwright'),logs=require('./researchLogs.json'),names=require('./actualNames.json');
(async()=>{let b=await chromium.launch({channel:'chrome'});try{
for(const id of [54,78]){
let p=await b.newPage({viewport:{width:1536,height:699},deviceScaleFactor:1.25});p.on('pageerror',e=>console.log(e.message));p.setDefaultTimeout(5000);await p.goto('file:///C:/timerApp/RBot-Replay4D/publish78/ResearchLog'+id+'.html');await p.locator('.logRows button').first().waitFor();await p.waitForTimeout(400);console.log(await p.innerText('#clock'));if(id===54)await p.screenshot({path:'log54.png'});
await p.locator('.logRows button').first().click();await p.waitForTimeout(130);console.log(await p.innerText('#clock'));
await p.locator('#marks button').first().click();await p.locator('.logRows p').first().waitFor();console.log('empty',await p.locator('.logRows button').count())
let q=await p.locator('#rail').boundingBox();await p.mouse.click(q.x+q.width-2,q.y+6);await p.waitForTimeout(200);
for(let i of [0,1]){let got=await p.locator('.logRows').nth(i).locator('button').evaluateAll(bs=>bs.map(b=>[+b.dataset.jump,b.lastChild.textContent]));let expected=logs[id].filter(r=>r[1]===i).reverse().map(([t,p,k])=>[t,names[k]]);console.log(id,i,got.length,JSON.stringify(got)===JSON.stringify(expected))}await p.close()
}
}finally{await b.close()}})()
