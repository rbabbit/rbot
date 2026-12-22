const fs=require('fs'),read=p=>fs.readFileSync(p,'utf8');
let h=read('viewer.html').replaceAll('BFC Rox','Brandox3').replace('RBot / Replay 01','RBot vs Brandox3 | Unit preview').replace('REPLAY &nbsp; / &nbsp; 01','UNIT PREVIEW &nbsp; / &nbsp; 78').replaceAll('1041','1052.5').replace('10.41','10.525').replace('17:21','17:33').replace('RBot wins · 218–94 kills','Brandox3 wins').replace('04:00 Contact','04:00 Battle').replace('time=825','time=1031').replace('</nav>','<button id="inspect">Twin cannon</button></nav>').replace('</style>',`#read{min-width:254px;padding:17px;background:#07111bf5;box-shadow:0 8px 25px #0005}#read strong{display:block;font-size:21px;margin:8px 0 3px}#read small{letter-spacing:.5px;font-size:13px}#read em{font:600 12px Consolas;letter-spacing:1px}#read section{border-radius:5px;height:5px;margin:13px 0 8px;background:#344353;overflow:hidden}#read section div{height:100%}#read span{float:right;color:white}@media(max-width:800px){#read{min-width:185px;padding:8px}#read strong{font-size:16px}nav{max-width:96%;overflow:auto;white-space:nowrap}}</style>`).replace('const scene=', 'const names='+read('names78.json')+';const scene=')
.replace('const [p,s,n,max,kind,unit]=meta[id],','const [p,s,n,initial,kind,unit,body,drive,changes]=meta[id],max=s?initial:(changes.filter(v=>v[0]<=k).at(-1)?.[1]||initial),')
.replace('let borg=kind===5||kind===12,truck=kind===3','let borg=drive==="CyborgLegs",truck=kind===3')
.replace(/if\(borg\)\{part[\s\S]*?if\(hp<max/, `
if(borg){
 for(let d of [-1,1]){part(metal,.16,.103,.28,.14,d*.07,d*.106);part(dark,.055,.14,.09,.21,d*.07,d*.106);part(c,.45,.14,.18,.24,0,d*.195)}
 part(c,.36,.31,.26,.27);part(dark,.57,.21,.19,.23);part(0xbafaff,.59,.17,.06,.06,.11);part(metal,.39,.12,.12,.45,.2,.18);part(n.includes("Flamer")?0xffb130:dark,.39,.14,.145,.1,.45,.18)
}else{
 let heavy=body==='Body11ABT',w=heavy?.43:.35;
 for(let d of [-1,1]){
 part(dark,.165,.22,.30,drive==='HalfTrack'?.77:.44,-.21,d*w);
 part(metal,.32,.19,.05,.77,-.21,d*w);
 for(let i=0;i<6;i++)part(dark,.36,.205,.045,.055,-.54+i*.126,d*w);
 part(dark,.16,.208,.30,.31,.37,d*w);part(c,.344,.22,.074,1.11,-.02,d*w);
 part(0xccfaff,.304,.135,.072,.035,.55,d*w);part(0xe33929,.29,.12,.06,.04,-.58,d*w)}
 part(metal,.21,w*1.8,.26,1.12);part(c,.35,w*1.8,.18,1.04);part(dark,.45,.45,.03,.18,-.411);
 for(let i=-1;i<=1;i++)part(metal,.47,.034,.025,.16,-.41,i*.11);
 if(truck){part(0xffcc56,.55,.53,.21,.39,-.17);part(metal,.3,.94,.39,.14,.61)}
 else{
 sn=Math.sin(r);cs=Math.cos(r);
 const twin=n.includes('Twin')||n==='MG2Mk1',mg=n==='MG2Mk1';
 part(dark,.465,.62,.16,.62,0,0,round);part(c,.587,.64,.215,.60,-.054);part(c,.61,.52,.15,.16,.276);part(metal,.708,.29,.045,.27,-.1,-.083,round);part(dark,.70,.13,.09,.15,-.07,.183);part(0xbefafa,.71,.10,.047,.032,.014,.183);
 for(let d of twin?[-.138,.138]:[0]){
 let L=mg?.49:n.includes('AUTO')?.93:twin?.79:.68,b=mg?.048:.088;
 part(dark,.587,b*1.8,b*1.8,.278,.336,d);part(0xc9dae4,.587,b,b,L,.31+L/2,d);part(metal,.587,b*1.42,b*1.42,.139,.31+L,d);part(0x071018,.587,b,b,.015,.386+L,d)
 }
}}
if(hp<max`).replace('let sn=Math.sin(r),cs=Math.cos(r);','let hull=Math.PI-a[j+3]*Math.PI/128,sn=Math.sin(hull),cs=Math.cos(hull);').replace('w,h,l,r)}','w,h,l,Math.atan2(sn,cs))}')
.replace(/\$\('read'\).innerHTML=.*$/m,`
let title=n==='none'?(kind===3?'Construction Truck':'Cyborg Engineer'):names[n]||n;
let detail=s?'Structure':drive==='CyborgLegs'?names[body]:names[body]+'  •  '+names[drive];
let ratio=Math.round(hp/max*100);
$('read').innerHTML='<em style="color:'+c+'">'+(p?'BRANDOX3  /  SOUTH':'RBOT  /  NORTH')+'</em><strong>'+title+'</strong><small>'+detail+'</small>'+(s?'':'<section><div style="background:'+c+';width:'+ratio+'%"></div></section>')+'<small>' + hp+(s?'':' / '+max)+' HP <span>'+(s?'':ratio+'%')+'</span></small><small>Unit #'+unit+'</small>'}`)
.replace('camera.position.set','if(mode==="unit"){let j;for(j=0;j<a.length&&a[j]!==selected;j+=6){}if(j<a.length){tx=a[j+1]/128;tz=a[j+2]/128}else reset()}camera.position.set')
.replace('window.onresize=resize;resize();reset();draw()',`$('inspect').onclick=()=>{playing=false;seek(1031);mode='unit';selected=ids.get(161775);angle=-.22;pitch=.82;dist=4.25};window.onresize=resize;resize();$('inspect').click();draw()`)
.replace('add(m,color,x+f*sn+side*cs,y,z+f*cs-side*sn,w,h,l,','add(m,color,x+.77*(f*sn+side*cs),y*.8,z+.77*(f*cs-side*sn),w*.77,h*.8,l*.77,').replace('/*THREE*/',()=>read('node_modules/three/build/three.min.js')).replace('/*ZIP*/',()=>read('node_modules/fflate/umd/index.js')).replace('DATA64',()=>read('test78.b64'));
fs.writeFileSync('Brandox3-preview.html',h);
(async()=>{let b=await require('playwright').chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']});try{let p=await b.newPage({viewport:{width:1280,height:760}});p.on('pageerror',e=>console.log(e.message));await p.goto('file:///C:/timerApp/RBot-Replay4D/Brandox3-preview.html');console.log(await p.innerText('#read'));await p.screenshot({path:'preview78.png'});await p.click('#play',{timeout:3000});await p.waitForFunction(()=>time>1031.5,null,{timeout:5000});await p.click('#play');await p.click('#wide');await p.click('[data-t="240"]');await p.waitForFunction(()=>document.getElementById('clock').textContent==='04:00',null,{timeout:3000});console.log(await p.innerText('#clock'))}finally{await b.close()}})()


