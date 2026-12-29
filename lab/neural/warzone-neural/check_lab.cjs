const {chromium}=require('../RBot-Replay4D/node_modules/playwright'),assert=require('node:assert/strict'),fs=require('node:fs');
(async()=>{
 const b=await chromium.launch({channel:'chrome'});
 try{
 const port=Number(process.argv[2]||11625),root='http://127.0.0.1:'+port+'/';
 const p=await b.newPage({viewport:{width:1440,height:980}});
 const errors=[];
 p.on('pageerror',e=>{console.log(e);errors.push(e.message)});
 p.on('console',m=>{if(m.type()==='error')console.log(m.text())});
 p.setDefaultTimeout(4500);
 await p.goto(root);
 await p.locator('#tests tr').first().waitFor({timeout:4500});
 console.log(await p.locator('#state').innerText(),await p.locator('#version').innerText());
 for(const [width,height] of [[1440,980],[390,844],[1024,768],[1280,820]]){
  await p.setViewportSize({width,height});await p.screenshot({path:'new-'+width+'.png'});
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 }
 const base=new URL(p.url()).origin;
 const status=await (await p.request.get(base+'/status')).json();
 assert(!status.running);
 assert(await p.locator('.tank').evaluate(i=>i.naturalWidth>0));
 await p.locator('#learning button').click();
 assert.match(await p.locator('#details').innerText(),/Accepted unit orders/);
 await p.keyboard.press('Escape');
 await p.locator('#viewAll').click();
 assert.equal(await p.locator('#filter').inputValue(),'combined');
 await p.selectOption('#filter','all');
 await p.locator('[data-page="1"]').click();
 assert.match(await p.locator('#pages').innerText(),/Page 2/);
 await p.locator('nav a[href="#overview"]').click();
 for(let k of Object.keys(status.checkpoints)){
  await p.selectOption('#mode',k);
  assert.equal(await p.locator('#total').textContent(),String(status.history.filter(r=>r.mode===k).length));
  assert.equal(await p.locator('#steps').textContent(),status.checkpoints[k].steps.toLocaleString('en-GB'));
 }
 await p.selectOption('#mode','external');
 await p.locator('#modelLink').click();
 await p.locator('#versions').waitFor();
 await p.screenshot({path:'versions-check.png'});
 await p.selectOption('#versionPolicy','external');
 assert.match(await p.locator('#modelInfo').innerText(),/ExternalTrial1/);
 for(let selector of ['#versionList a','#recent a','#tests a']){
  const url=await p.locator(selector).first().getAttribute('href');
  const r=await p.request.get(base+url);assert(r.ok()&&(await r.body()).length>100);
 }
 await p.locator('nav a[href="#mp"]').click();
 assert.match(await p.locator('#mpBot').innerText(),/GateHoldJoint2/);
 await p.selectOption('#mpBot','ee8265f6ca5649c3ab82c0a83b5b662e');
 await p.locator('#syncVps').click();
 await p.locator('#mpMsg.ok').waitFor({timeout:25000});
 assert.match(await p.locator('#mpStatus').innerText(),/Host slots/);
 for(const [width,height] of [[1440,1000],[390,844]]){
   await p.setViewportSize({width,height});await p.screenshot({path:'mp-'+width+'.png',fullPage:true});
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 }
 await p.setViewportSize({width:1280,height:820});
 await p.locator('nav a[href="#logs"]').click();
 await p.locator('#log').waitFor();
 await p.locator('nav a[href="#overview"]').click();
 // Local browser fixtures only. Never start a match, upload or change a checkpoint.
 const simulated={...status,running:true,started:Date.now()/1000,mode:'external',limit:5,live:{seconds:78,age_seconds:1,last:{seq:8,power:800,units:12,accepted:9,eligible:12,action:[1,3,1,0,1,1],target:[11,75]}}};
 const posts=[];
 await p.route('**/status',r=>r.fulfill({json:simulated}));
 await p.route('**/start/*',r=>{posts.push(r.request().postDataJSON());return r.fulfill({json:{ok:true}})});
 await p.route('**/stop',r=>{simulated.stopping=true;return r.fulfill({json:{ok:true}})});
 await p.locator('[data-limit="5"]').click();
 await p.locator('#start').click();
 await p.locator('#live').waitFor();
 assert.equal(posts[0].limit,5);
 assert.match(await p.locator('#live').innerText(),/11, 75/);
 assert(await p.locator('#mode').isDisabled());
 await p.screenshot({path:'live-fixture.png'});
 await p.locator('#stop').click();
 await p.getByText('Stopping',{exact:true}).waitFor();
 console.log('Verified',base,'all modes, match details, pages, live fixture and downloads');
 assert.deepEqual(errors,[]);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
