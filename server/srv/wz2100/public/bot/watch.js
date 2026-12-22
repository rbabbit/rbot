window.onerror=()=>fail('The 4D player could not start.')


const $=id=>document.getElementById(id);
function fail(msg){$('err').style.display='block';$('err').textContent=msg;let a=document.createElement('a');a.href='/bot';a.textContent='Back to match history';$('err').append(a)}
async function start(){
const id=new URLSearchParams(location.search).get('game');
if(!/^\d+$/.test(id))return fail('Choose a match from the replay list.');
async function load(file){let r=await fetch('/bot/'+file,{cache:'no-store'});if(!r.ok)throw Error('missing');return r}
const index=await (await load('archive/index.json')).json(),date=Object.keys(index).find(d=>String(index[d].id)===id);
if(!date||!index[date].view)return fail('This 4D replay is unavailable or has expired.');
const game=(await (await load('results.json')).json()).find(g=>g.date==date);
const names=['RBot',game?.opponent||'Opponent'];$('rival').textContent=$('army1').textContent=names[1];document.title='RBot vs '+names[1]+' · 4D';
const raw=await (await load('archive/'+id+'.r4')).arrayBuffer();
const lines=fflate.strFromU8(fflate.gunzipSync(new Uint8Array(raw))).trim().split('\n'),meta=JSON.parse(lines.pop()),frames=[],state=new Map();
for(let i=0;i<lines.length;i++){
 const [removed,changes]=JSON.parse(lines[i]);lines[i]=null;
 for(let m of removed)state.delete(m);
 for(let j=0;j<changes.length;j+=6)state.set(changes[j],changes.slice(j,j+6));
 let row=new Uint32Array(state.size*6),n=0;for(let v of state.values()){row.set(v,n);n+=6}frames.push(row);
}
const duration=frames.length/2,fmt=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
$('duration').textContent=fmt(duration);$('rail').setAttribute('aria-valuemax',duration);
const T=THREE,view=$('view'),N=frames.length,ids=new Map(meta.map((m,i)=>[m[5],i])),colors=['#35edda','#ff7944'];
let time=0,playing=false,mode='follow',dist=35,angle=-Math.PI/2,pitch=.87,tx=18.5,tz=60,selected=-1,dirty=true;
const scene=new T.Scene(),camera=new T.PerspectiveCamera(43,1,.2,500),renderer=new T.WebGLRenderer({canvas:$('world'),antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));scene.background=new T.Color(0x09121b);
scene.add(new T.HemisphereLight(0xeaf6ff,0x79849b,1.7));let sun=new T.DirectionalLight(0xfff5df,2.4);sun.position.set(-10,18,-6);scene.add(sun);
const box=new T.BoxGeometry(),cyl=new T.CylinderGeometry(.5,.5,1,8),flat=new T.MeshBasicMaterial(),solid=new T.MeshStandardMaterial({roughness:.75}),obj=new T.Object3D(),col=new T.Color();
function group(g,mat,n){const m=new T.InstancedMesh(g,mat,n);m.frustumCulled=false;m.count=0;scene.add(m);return m}
const cubes=group(box,solid,6500),round=group(cyl,solid,1800),lights=group(box,flat,3200),base=group(box,solid,2500);
function add(m,c,x,y,z,w,h,l,r=0){obj.position.set(x,y,z);obj.scale.set(w,h,l);obj.rotation.set(0,r,0);obj.updateMatrix();m.setMatrixAt(m.count,obj.matrix);m.setColorAt(m.count++,col.set(c))}
const ground=document.createElement('canvas');ground.width=37*24;ground.height=150*24;let g=ground.getContext('2d');g.fillStyle='#253443';g.fillRect(0,0,888,3600);
for(let i=0;i<37;i++)for(let j=0;j<150;j++){g.fillStyle='rgba(4,10,18,'+(.07+.12*(.5+.5*Math.sin(i*837+j*39)))+')';g.fillRect(i*24+1,j*24+1,23,23)}
g.fillStyle='#121d27';g.fillRect(0,1776,888,48);g.fillStyle='#c19f58';for(let x=0;x<888;x+=46)g.fillRect(x,1799,23,2);
for(let i=5;i<150;i+=5){g.fillStyle='#5d7484';g.fillRect(33,i*24,18,2);g.fillRect(836,i*24,18,2)}
let tex=new T.CanvasTexture(ground);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=8;
const floor=new T.Mesh(new T.PlaneGeometry(37,150),new T.MeshBasicMaterial({map:tex}));floor.rotation.x=-Math.PI/2;floor.position.set(18.5,-.02,75);scene.add(floor);
for(let x of [.3,36.7])for(let z=0;z<150;z++){add(base,0x273542,x,.13,z+.5,.7,.48,1);if(z%5===0)add(base,0x90b4c4,x,.38,z+.5,.15,.02,.5)}
let bins=Array.from({length:300},()=>[0,0]),focus=[],last=40;
for(let k=0;k<N;k++){let row=frames[k],ys=[];for(let j=0;j<row.length;j+=6)if(row[j+5]){ys.push(row[j+2]/128);bins[Math.floor(k*300/N)][meta[row[j]][0]]++}
if(ys.length)last=ys.sort((a,b)=>a-b)[ys.length>>1];else if(k<380)last=17+k*.055;focus.push(last)}
focus=focus.map((_,k,a)=>{let s=a.slice(Math.max(0,k-9),k+10);return s.reduce((x,y)=>x+y)/s.length});
let hist=$('activity').getContext('2d'),mx=Math.max(...bins.flat());bins.forEach((v,i)=>{for(let p=0;p<2;p++){hist.fillStyle=colors[p];let h=2+43*v[p]/mx;hist.fillRect(i*6,48,4,p?h:-h)}});
const mm=$('map').getContext('2d'),ring=new T.Mesh(new T.RingGeometry(.72,.79,48),new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide}));ring.rotation.x=-Math.PI/2;scene.add(ring);
const points=new Map(),next=new Map(),hit=[],ray=new T.Raycaster();
function draw(){
let k=Math.min(N-1,Math.floor(time*2)),a=frames[k],b=frames[Math.min(k+1,N-1)],u=k===N-1?0:time*2-k;
if(mode==='follow')tz=focus[k]*(1-u)+focus[Math.min(N-1,k+1)]*u;
camera.position.set(tx+Math.sin(angle)*dist*Math.cos(pitch),dist*Math.sin(pitch),tz+Math.cos(angle)*dist*Math.cos(pitch));camera.lookAt(tx,0,tz);camera.updateMatrixWorld();
points.clear();next.clear();hit.length=0;for(let j=0;j<b.length;j+=6)next.set(b[j],j);
for(let j=0;j<a.length;j+=6){let m=a[j],i=next.get(m),v=i===undefined?0:u;points.set(m,[((1-v)*a[j+1]+v*(b[i+1]||0))/128,((1-v)*a[j+2]+v*(b[i+2]||0))/128,j])}
cubes.count=round.count=lights.count=0;let anchors=[[],[]],counts=[[0,0],[0,0]];mm.fillStyle='#182634';mm.fillRect(0,0,390,100);ring.visible=false;$('read').style.display='none';
for(let [id,[x,z,j]] of points){
const [p,s,n,max,kind,unit]=meta[id],c=colors[p],hp=a[j+4],t=points.get(ids.get(a[j+5])),r=t?Math.atan2(t[0]-x,t[1]-z):Math.PI-a[j+3]*Math.PI/128;
counts[p][+s]++;mm.fillStyle=c;mm.fillRect(z*2.6,100-x*2.7,s?3:2,s?3:2);
if(Math.hypot(x-tx,z-tz)>dist*1.65)continue;
let height=.55;const dark=0x111b26,metal=0x506678;
if(s){
let w=max-.09,l=kind-.09;let wall=/Wall|Gate/.test(n),oil=/Extractor/.test(n),lab=/Research/.test(n),power=/Generator/.test(n);
height=wall?.55:oil?.85:1.24;
add(cubes,dark,x,.1,z,w,.2,l);add(cubes,metal,x,height*.47,z,w*.88,height*.72,l*.88);add(cubes,c,x,height*.84,z,w*.91,.1,l*.91);
if(wall){add(cubes,dark,x,height,z,.7,.1,.6);if(n.includes('Tower'))add(round,c,x,.87,z,.67,.57,.67)}
else if(lab||power||oil){add(round,dark,x,height,z,w*.72,.42,l*.72);add(round,lab?0xe3efff:c,x,height+.26,z,w*.57,.15,l*.57);if(oil)add(cubes,metal,x,1.26,z,.12,.78,.12)}
else{add(cubes,dark,x,height,z,w*.82,.34,l*.82);for(let i=-1;i<=1;i++)add(cubes,metal,x+w*i*.23,height+.2,z,w*.14,.14,l*.7)}
}else{
let borg=kind===5||kind===12,truck=kind===3,rocket=n.includes('Rocket');
let sn=Math.sin(r),cs=Math.cos(r);
function part(color,y,w,h,l,f=0,side=0,m=cubes){add(m,color,x+f*sn+side*cs,y,z+f*cs-side*sn,w,h,l,r)}
part(0x101923,.013,borg?.49:.95,.018,borg?.42:1.16,0,.04);
if(borg){part(dark,.16,.29,.31,.24);part(c,.36,.44,.24,.28);part(0xe3efff,.55,.2,.16,.2);part(dark,.38,.11,.12,.44,.21,.15)}
else{part(dark,.13,.83,.25,1.07);part(c,.26,.62,.24,1.03);for(let side of [-.36,.36])part(metal,.235,.13,.18,.95,0,side);
if(truck){part(0xf3d077,.48,.48,.22,.45,-.15);part(metal,.27,.89,.33,.13,.6)}
else if(rocket){for(let side of [-.16,.16]){part(dark,.5,.26,.28,.67,0,side);part(c,.52,.28,.13,.49,.01,side)}}
else{part(dark,.42,.54,.17,.54,0,0,round);part(c,.54,.45,.18,.49,0,0,round);part(0xbdd1cf,.52,.1,.1,.69,.45)}}
if(hp<max*.72)add(lights,hp<max*.35?0xff4362:0xf5cb6c,x,.86,z,.79*hp/max,.04,.055)
}
if(t){let dx=t[0]-x,dz=t[1]-z,len=Math.hypot(dx,dz),f=.17+u*.68;add(lights,p?0xffb455:0xb7ffff,x+dx*f,.52,z+dz*f,.045,.048,Math.min(1.25,len*.26),r);add(lights,0xffde88,x+dx*.88,.52,z+dz*.88,.13,.13,.13)}
let proj=new T.Vector3(x,height,z).project(camera);hit.push([proj.x,proj.y,id]);
if(proj.z<1&&proj.z>0&&Math.abs(proj.x)<1&&Math.abs(proj.y)<1)anchors[p].push([(1+proj.x)*view.clientWidth/2,(1-proj.y)*view.clientHeight/2,s,!!t]);
if(id===selected){ring.visible=true;ring.position.set(x,.07,z);ring.scale.setScalar(s?Math.max(max,kind):1);
$('read').style.display='block';$('read').innerHTML='<strong class="'+(p?'b':'a')+'">'+(n==='none'?'Truck':n.replace(/^A0/,''))+'</strong><small>'+(p?'Opponent':'RBot')+' / #'+unit+'</small><small>'+hp+(s?'':' / '+max)+' HP · '+x.toFixed(1)+', '+z.toFixed(1)+'</small>'}
}
let prior=null;
for(let p of [0,1]){
 let tag=$('army'+p),pts=anchors[p],army=pts.filter(q=>!q[2]);if(army.length)pts=army;
 tag.hidden=!pts.length;if(!pts.length)continue;
 let mid=pts.sort((a,b)=>a[0]-b[0])[pts.length>>1][0];
 let ys=pts.filter(q=>Math.abs(q[0]-mid)<85).map(q=>q[1]).sort((a,b)=>a-b);
 let pad=tag.offsetWidth/2+6,x=clamp(mid,pad,view.clientWidth-pad),y=clamp(ys[Math.floor(ys.length*.18)]-10,Math.min(96,view.clientHeight*.45),view.clientHeight-40);
 if(prior&&Math.abs(x-prior[0])<prior[2]+pad&&Math.abs(y-prior[1])<35)y+=y>view.clientHeight-85?-39:39;
 prior=[x,y,pad];tag.style.left=x+'px';tag.style.top=y+'px';
}
mm.strokeStyle='white';mm.lineWidth=2;mm.strokeRect((tz-dist*.55)*2.6,100-(tx+dist*.36)*2.7,dist*1.1*2.6,dist*.72*2.7);
for(let m of [cubes,round,lights]){m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true}
renderer.render(scene,camera);
counts.forEach(([a,b],i)=>$(i?'south':'north').textContent=a+' units · '+b+' structures');
$('clock').textContent=String(Math.floor(time/60)).padStart(2,'0')+':'+String(Math.floor(time%60)).padStart(2,'0');$('cursor').style.left=100*time/duration+'%';$('rail').setAttribute('aria-valuenow',Math.floor(time));$('outcome').textContent=time>=duration&&game?.outcome?names[game.outcome==='win'?0:1]+' wins':'';$('outcome').classList.toggle('end',time>=duration);
$('follow').classList.toggle('on',mode==='follow');$('wide').classList.toggle('on',mode==='wide');$('play').textContent=playing?'Ⅱ Pause':'▶ Play';dirty=false}
const clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
function seek(t){time=clamp(t,0,duration);if(time>=duration)playing=false;dirty=true}
function reset(){tx=15;angle=-Math.PI/2;pitch=.87;dist=Math.max(41,48/camera.aspect);mode='follow';dirty=true}
function resize(){camera.aspect=view.clientWidth/view.clientHeight;camera.updateProjectionMatrix();renderer.setSize(view.clientWidth,view.clientHeight);if(mode==='wide')$('wide').click();dirty=true}
$('wide').onclick=()=>{reset();tx=18.5;mode='wide';pitch=1.52;tz=75;dist=Math.max(63,205/camera.aspect)};
$('follow').onclick=$('reset').onclick=reset;
$('play').onclick=()=>{if(time>=duration)time=0;playing=!playing;dirty=true}
$('prev').onclick=()=>seek(time-10);$('next').onclick=()=>seek(time+10);
const totals=bins.map(v=>v[0]+v[1]),peak=totals.indexOf(Math.max(...totals));
let marks=[[0,'Start'],[duration*.25,'25%'],[duration*.5,'Halfway'],[duration*.75,'75%'],[Math.max(0,duration-30),'Endgame']];
if(totals[peak])marks.push([time=Math.max(0,duration*peak/300-1),'Peak fire']);
for(let [t,title] of marks.sort((a,b)=>a[0]-b[0])){if(duration<60&&title==='Endgame')continue;let btn=document.createElement('button');btn.dataset.t=t;btn.textContent=fmt(t)+' '+title;$('marks').append(btn)}
document.querySelectorAll('[data-t]').forEach(e=>e.onclick=()=>{reset();seek(+e.dataset.t)});
$('map').onclick=e=>{let box=e.target.getBoundingClientRect();reset();mode='free';tz=(e.clientX-box.left)/box.width*150;tx=37-(e.clientY-box.top)/box.height*37};
let scrubbing=false;function scrub(e){let b=$('rail').getBoundingClientRect();seek((e.clientX-b.left)/b.width*duration)}
$('rail').onpointerdown=e=>{e.currentTarget.setPointerCapture(e.pointerId);scrubbing=true;scrub(e)};$('rail').onpointermove=e=>{if(scrubbing)scrub(e)};$('rail').onlostpointercapture=()=>scrubbing=false;
let drag=null,canvas=$('world');canvas.oncontextmenu=e=>e.preventDefault();
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,angle,pitch,tx,tz,e.button===2||e.shiftKey]};
canvas.onpointermove=e=>{if(!drag)return;let [x,y,a,p,h,v,pan]=drag,dx=e.clientX-x,dy=e.clientY-y;if(pan){mode='free';let f=dist*.85/view.clientHeight;tx=clamp(h-f*(dx*Math.cos(a)+dy*Math.sin(a)),0,37);tz=clamp(v+f*(dx*Math.sin(a)-dy*Math.cos(a)),0,150)}else{angle=a-dx*.008;pitch=clamp(p+dy*.007,.17,1.56)}dirty=true};
canvas.onpointerup=e=>{if(drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){let b=canvas.getBoundingClientRect(),best=26;selected=-1;for(let [x,y,id] of hit){let d=Math.hypot((x+1)*b.width/2-e.clientX+b.left,(1-y)*b.height/2-e.clientY+b.top);if(d<best){best=d;selected=id}}dirty=true}drag=null};
canvas.onwheel=e=>{e.preventDefault();dist=clamp(dist*Math.exp(e.deltaY*.001),4,Math.max(160,210/camera.aspect));if(mode==='wide')mode='free';dirty=true};
window.onkeydown=e=>{if(e.target.tagName==='SELECT')return;if(e.code==='Space'){e.preventDefault();$('play').click()}if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();seek(time+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?10:.5))}if(e.key==='Escape'){selected=-1;dirty=true}};
let lastTick=performance.now();function tick(now){if(playing)seek(time+Math.min(now-lastTick,120)/1000*parseFloat($('speed').value));lastTick=now;if(dirty)draw();requestAnimationFrame(tick)}
window.onresize=resize;resize();reset();if(!totals[peak])$('wide').click();draw();$('err').style.display='none';requestAnimationFrame(tick)
}
start().catch(e=>{console.error(e);fail('Replay could not load. Check WebGL and refresh the page.')})
