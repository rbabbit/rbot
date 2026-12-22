const fs=require('fs'),read=p=>fs.readFileSync(p,'utf8');
let h=read('WZ78.html')
let a=h.lastIndexOf('const [pies,pages,kits]='),b=h.lastIndexOf('let bins=');
let models=read('models78.js').replace('pages,kits','pages,kits,tiles,groundImages').replace('aim,kit)','aim,kit,building=false)').replace('scale=1/118','scale=building?1/128:1/118').replace('place(drive,hull,x,.01,z)','place(drive,hull,x,building?0:.01,z)').replace('PIEDATA',()=>read('full78.json'));
if(a<0||b<a)throw Error('template')
h=h.slice(0,a)+models+read('land78.js')+h.slice(b);
a=h.lastIndexOf('let w=max-.09');b=h.lastIndexOf('let hull=-a[j+3]');
if(a<0||b<a)throw Error('buildings')
h=h.slice(0,a)+`
let facing=-a[j+3]*Math.PI/128;
height=/Wall|Gate|Extractor/.test(n)?.55:1;
tank(p,x,z,facing,t?r+Math.PI:facing,kits[n],true)
}else{
`+h.slice(b);
h=h.replace('Unit #\'+unit','\'+(s?"Structure":"Unit")+" #"+unit').replace('<button class="on" id="follow">','<button id="home78">Base</button><button id="road78">Road</button><button class="on" id="follow">')
.replace("window.onresize=resize;resize();$('inspect').click();draw()",`
function frame78(t,x,z,d,ang,pit){playing=false;seek(t);selected=-1;mode='free';tx=x;tz=z;dist=d;angle=ang;pitch=pit}
$('home78').onclick=()=>frame78(12,18,14.4,23.6,0,.88);
$('road78').onclick=()=>frame78(420,18.5,75,25,-Math.PI/2,.98);
window.onresize=resize;resize();$('home78').click();draw()`)
.replace('WZ 4.7 MODELS','RO DUEL').replace('RO DUEL','RBOT VS BRANDOX3').replace('nav{top:15px','nav{max-width:94%;overflow:auto;white-space:nowrap;top:15px')
h=h.replace('13.6,22,.04','14.4,23.6,0').replace('dist=d;angle=ang','dist=Math.max(d,39/camera.aspect);angle=ang');fs.writeFileSync('Arena78.html',h);
(async()=>{let b=await require('playwright').chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']});try{
let p=await b.newPage({viewport:{width:1280,height:760}});p.on('pageerror',e=>console.log(e.message));await p.goto('file:///C:/timerApp/RBot-Replay4D/Arena78.html');await p.waitForFunction(()=>loaded===terrainReady&&!dirty,null,{timeout:6500});
for(let n of ['home78','road78','battle78','inspect']){
await p.click('#'+n,{timeout:2000});await p.waitForFunction(()=>!dirty);await p.screenshot({path:n+'full.png'});console.log(await p.innerText('#clock'))}
await p.click('#play');await p.waitForFunction(()=>time>1031.5,null,{timeout:5000});await p.click('#play');await p.click('#wide');await p.click('#home78');await p.waitForFunction(()=>!dirty);
let xy=await p.evaluate(()=>{let q=hit.find(([x,y,id])=>meta[id][2]==='A0LightFactory'&&meta[id][0]===0),r=canvas.getBoundingClientRect();return [r.left+(q[0]+1)*r.width/2,r.top+(1-q[1])*r.height/2]});await p.mouse.click(...xy);await p.waitForFunction(()=>!dirty);console.log(await p.innerText('#read'))
}finally{await b.close()}})()


