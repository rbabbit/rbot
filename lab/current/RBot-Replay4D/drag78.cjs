const {chromium}=require('playwright');
(async()=>{let b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']});try{
let p=await b.newPage({viewport:{width:1536,height:699},deviceScaleFactor:1.25});p.on('pageerror',e=>console.log(e.message));p.setDefaultTimeout(8000);
await p.goto('file:///C:/timerApp/RBot-Replay4D/Nav78.html');await p.waitForFunction(()=>loaded===terrainReady&&!dirty);
await p.click('#play');let q=await p.locator('#map').boundingBox(),y=q.y+q.height*.5;
await p.evaluate(()=>{window.delays=[];let last=performance.now();function frame(){let t=performance.now();delays.push(t-last);last=t;requestAnimationFrame(frame)}requestAnimationFrame(frame)})
await p.mouse.move(q.x+q.width*.3,y);await p.mouse.down();
for(let x of [.91,.08,.91,.08])await p.mouse.move(q.x+x*q.width,y,{steps:38});await p.mouse.up();await p.waitForFunction(()=>tz<13);console.log(await p.evaluate(()=>{let d=delays.slice(1).sort((a,b)=>a-b);return [d.length,d[d.length>>1],d[Math.floor(d.length*.95)],d.at(-1),time,tz,dist,angle]}))
await p.mouse.move(725,300);await p.mouse.down();await p.mouse.move(510,305,{steps:14});await p.mouse.up();await p.waitForFunction(()=>tz>17);
await p.mouse.down({button:'right'});await p.mouse.move(580,290,{steps:12});await p.mouse.up({button:'right'});console.log(await p.evaluate(()=>[angle,tz]));await p.click('#play');await p.locator('#table78 button').filter({hasText:'13:41'}).click();await p.waitForFunction(()=>!dirty);console.log(await p.innerText('#clock'))
}finally{await b.close()}})()
