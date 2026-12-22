const {chromium}=require('playwright');
(async()=>{let b=await chromium.launch({channel:'chrome'});try{
let p=await b.newPage({viewport:{width:1536,height:699},deviceScaleFactor:1.25});p.on('pageerror',e=>console.log(e.message));p.setDefaultTimeout(8500);
await p.goto('file:///C:/timerApp/RBot-Replay4D/Heading78.html');await p.waitForFunction(()=>loaded===terrainReady&&!dirty);
await p.screenshot({path:'heading78.png'});
console.log(await p.evaluate(()=>{
let m=new T.Matrix4(),vec=new T.Vector3(),res=[[0,0,0,0],[0,0,0,0]],orig=tank;
tank=function(...args){
 orig(...args);let [p,x,z,h,a,kit,s]=args;if(s||!kit[3])return;
 let id=Array.from(points).find(([id,q])=>q[0]===x&&q[1]===z&&meta[id][0]===p&&!meta[id][1])?.[0];if(id===undefined||!meta[id][2].startsWith('Cannon'))return;
 let k=Math.floor(time*10),row=frames[k],b=frames[k+1],j=points.get(id)[2],i=offsets[1][id],t=offsets[1][row[j+5]-1];
 function test(key,i,slot){if(!(i>=0))return;let dx=b[i+1]-x*128,dz=b[i+2]-z*128,d=Math.hypot(dx,dz);if(d<9)return;let mesh=batches[key][p];mesh.getMatrixAt(mesh.count-1,m);vec.set(0,0,-1).transformDirection(m);res[p][slot]++;res[p][slot+1]+=((vec.x*dx+vec.z*dz)/d>.85)}
 test(kit[0],i,0);test(kit[3],t,2)
};
mode='wide';dist=155;tz=75;pitch=1.52;angle=-Math.PI/2;
for(let k=9880;k<9900;k++){seek(k/10);draw()}tank=orig;return res
}));await p.click('#play');await p.waitForFunction(()=>time>990.5);await p.click('#play');await p.click('#techToggle');console.log(await p.innerText('#clock'))
}finally{await b.close()}})()
