const {chromium}=require('../RBot-Replay4D/node_modules/playwright'),assert=require('assert/strict');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try{
 const p=await b.newPage({viewport:{width:1440,height:860}});
 p.on('pageerror',e=>console.log(e.message));
 await p.goto('http://127.0.0.1:11625/');
 await p.locator('#tests tr').first().waitFor({timeout:5000});
 console.log(await p.locator('#state').innerText(), await p.locator('#evidence').innerText(),await p.locator('#tests').innerText());
 assert.equal(await p.locator('#mode').inputValue(),'external');
 assert.equal(await p.locator('#limit').inputValue(),'1');
 if(process.argv[2]==='train'){
    assert.equal(await p.locator('#state').innerText(),'Idle');
    await p.locator('#start').click();
    await p.getByText('Training running',{exact:true}).waitFor({timeout:6000});
 }
 if(process.argv[2]==='export'){
   await p.getByText('Idle',{exact:true}).waitFor({timeout:75000});
   await p.locator('#refresh').click();
   assert.equal(await p.locator('#versionPolicy').inputValue(),'external');
   await p.locator('#versionName').fill('ExternalTrial1');
   await p.locator('#createVersion').click();
   await p.getByText('Created ExternalTrial1',{exact:true}).waitFor({timeout:25000});
   console.log(await p.locator('#savedVersion option:checked').innerText());
 }
 await p.locator('#filter').selectOption('external');
 console.log((await p.locator('#history').innerText()).slice(0,250));
 await p.screenshot({path:'lab-check.png'});
 await p.locator('#diagnostic').scrollIntoViewIfNeeded();
 await p.locator('#diagnostic').evaluate(el=>el.scrollIntoView({block:'center'}));
 const table=await p.locator('#tests').innerText();
 assert(table.includes('Version4') && table.includes('Original GateHold'));
 assert.equal(await p.locator('#history tr').count(),Number(await p.locator('#total').innerText()));
 assert(await p.locator('#history a').first().isVisible());
 await p.screenshot({path:'evidence-check.png'});
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
