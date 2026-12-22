const {chromium}=require('playwright');
(async()=>{let b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader'],headless:true});try{
let p=await b.newPage({viewport:{width:1536,height:699},deviceScaleFactor:1.25});p.on('pageerror',e=>console.log(e.message));p.setDefaultTimeout(9000);
await p.goto('file:///C:/timerApp/RBot-Replay4D/'+process.argv[2]+'78.html');await p.waitForFunction(()=>loaded===terrainReady&&!dirty);
console.log(await p.evaluate(()=>{let gl=renderer.getContext();return [gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),$('map').clientWidth,renderer.info.render]}))
await p.click('#play');
console.log(await p.evaluate(async()=>{let times=[],last=performance.now();for(let i=0;i<65;i++){await new Promise(requestAnimationFrame);let t=performance.now();times.push(Math.round(t-last));last=t}times.sort((a,b)=>a-b);return [times[32],times[61],times[64],time,renderer.info.render]}));await p.click('#play');
if(process.argv[2]==='Nav'){await p.screenshot({path:'nav78.png'});let q=await p.locator('#map').boundingBox(),x=q.x+q.width*.3,y=q.y+q.height*.5;
await p.mouse.move(x,y);await p.mouse.down();await p.mouse.move(q.x+.87*q.width,y,{steps:18});await p.mouse.up();await p.waitForFunction(()=>!dirty&&tz>128);console.log(await p.evaluate(()=>[tx,tz,dist,angle]));await p.mouse.click(x,y);await p.waitForFunction(()=>tz<46);await p.mouse.move(525,320);await p.mouse.wheel(0,-280);await p.waitForFunction(()=>dist<20);await p.keyboard.down('d');await p.waitForFunction(()=>tz>48);await p.keyboard.up('d');await p.click('#wide');await p.waitForFunction(()=>mode==='wide');await p.mouse.click(x,y);await p.waitForFunction(()=>mode==='free'&&dist<40);console.log(await p.evaluate(()=>[tx,tz,dist]));await p.click('#follow');await p.click('#techToggle');await p.click('#techToggle');await p.waitForFunction(()=>shown&&mode==='follow');console.log('follow and research OK')}
}finally{await b.close()}})()

