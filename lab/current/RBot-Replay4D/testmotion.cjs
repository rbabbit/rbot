(async()=>{let b=await require('playwright').chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']});try{
let p=await b.newPage({viewport:{width:1280,height:760}});p.on('pageerror',e=>console.log(e.message));p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(-500))});await p.goto('file:///C:/timerApp/RBot-Replay4D/Motion78.html');await p.waitForFunction(()=>loaded===terrainReady&&time>946.45,null,{timeout:8000});
await p.click('#play');console.log(await p.innerText('#read'));await p.screenshot({path:'motion78.png'});
console.log(await p.evaluate(()=>{let err=0,wrap=0,max=0,turn=0;for(let k=9400;k<9600;k++){let a=frames[k],b=frames[k+1];positions(k,a,b,0);for(let [id,[x,z,j]] of points){if(x!==a[j+1]/128||z!==a[j+2]/128)err++}
positions(k,a,b,.5);for(let [id,[x,z,j,yaw,aim]] of points){let i=offsets[1][id];if(i<0)continue;if(Math.abs(a[j+3]-b[i+3])>32768)wrap++;max=Math.max(max,Math.abs(yaw+a[j+3]*Math.PI/32768));if(a[j+6]!==b[i+6])turn++;if((x-a[j+1]/128)*(x-b[i+1]/128)>0||(z-a[j+2]/128)*(z-b[i+2]/128)>0)err++}}return {err,max,wrap,turn,N}}))
for(let n of ['home78','road78','battle78','inspect','wide','follow']){await p.click('#'+n,{timeout:2000});await p.waitForFunction(()=>!dirty);console.log(n,await p.innerText('#clock'));if(n==='inspect')await p.screenshot({path:'aim78.png'})}
}finally{await b.close()}})()
