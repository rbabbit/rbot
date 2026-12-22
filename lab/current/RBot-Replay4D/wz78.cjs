const fs=require('fs'),read=p=>fs.readFileSync(p,'utf8');
let h=read('Brandox3-preview.html');
let start=h.lastIndexOf('let borg=drive'),end=h.indexOf('if(hp<max',start);
if(start<0||end<start)throw Error('template');
h=h.slice(0,start)+`
let hull=-a[j+3]*Math.PI/128;
let targetAngle=t?r+Math.PI:hull;
tank(p,x,z,hull,targetAngle,kits[body+drive+n]);
height=.32;
add(round,0x0a1219,x,.002,z,drive==='CyborgLegs'?.23:.65,.006,drive==='CyborgLegs'?.25:.87,hull);
`+h.slice(end);
h=h.replace('const ground=document',()=>read('models78.js').replace('PIEDATA',()=>read('pie78.json'))+'\nconst ground=document')
.replace('cubes.count=round.count','for(let m of pool)m.count=0;cubes.count=round.count')
.replace('for(let m of [cubes,round,lights])','for(let m of [cubes,round,lights,...pool])')
.replace('dist=4.25','dist=3.15').replace('angle=-.22;pitch=.82','angle=1.56;pitch=.72').replace('UNIT PREVIEW','WZ 4.7 MODELS')
.replace('let j;for(j=0;j<a.length&&a[j]!==selected;j+=6){}if(j<a.length){tx=a[j+1]/128;tz=a[j+2]/128}', 'let j=0;for(;j<a.length&&a[j]!==selected;j+=6){}if(j<a.length){let i=0;for(;i<b.length&&b[i]!==selected;i+=6){}let v=i<b.length?u:0;tx=(a[j+1]*(1-v)+(b[i+1]||0)*v)/128;tz=(a[j+2]*(1-v)+(b[i+2]||0)*v)/128}')
h=h.replace('f=.17+u*.68','f=.35+u*.53').replace('.045,.048,Math.min(1.25,len*.26)', '.024,.024,Math.min(.47,len*.13)').replace('<button id="inspect">Twin cannon</button>','<button id="inspect">Twin cannon</button><button id="battle78">15:46 Battle</button>').replace("window.onresize=resize;", "$('battle78').onclick=()=>{playing=false;seek(946);mode='unit';selected=ids.get(161703);dist=18;angle=-Math.PI/2;pitch=.94};window.onresize=resize;")
fs.writeFileSync('WZ78.html',h);
(async()=>{let b=await require('playwright').chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']});try{
let p=await b.newPage({viewport:{width:1280,height:760}});p.on('pageerror',e=>console.log(e.message));await p.goto('file:///C:/timerApp/RBot-Replay4D/WZ78.html');await p.waitForFunction(()=>loaded===8&&!dirty,null,{timeout:5000});console.log(await p.innerText('#read'));await p.screenshot({path:'WZ78.png'});
await p.click('#play');await p.waitForFunction(()=>time>1031.5,null,{timeout:5000});await p.click('#play');
await p.click('#battle78');await p.waitForFunction(()=>!dirty);console.log(await p.innerText('#read'));await p.screenshot({path:'battle78.png'});
await p.click('#wide');await p.click('[data-t="240"]');await p.waitForFunction(()=>!dirty);console.log(await p.innerText('#clock'))
}finally{await b.close()}})()

