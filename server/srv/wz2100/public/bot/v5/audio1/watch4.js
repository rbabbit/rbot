const $=id=>document.getElementById(id), id=new URLSearchParams(location.search).get('game');
const esc=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;");
function decode(raw){
 const data=fflate.gunzipSync(new Uint8Array(raw)),dv=new DataView(data.buffer,data.byteOffset,data.length);
 if(dv.getUint32(0,true)!==0x354252)throw Error('format');
 const end=data.length-4-dv.getUint32(data.length-4,true),meta=JSON.parse(fflate.strFromU8(data.subarray(end,-4)));
 const src=new Uint16Array(data.buffer,data.byteOffset,end/2),state=new Map(),travel=new Float32Array(meta.length);
 const chunk=96, checkpoints=[], cache=new Map(), bins=Array.from({length:300},()=>[0,0]),focus=[],shots=new Set();
 let i=2,n=0,last=40;
 function apply(scan){
  const gone=src[i++],changed=src[i++];
  if(i+gone+changed*7>src.length)throw Error('frame bounds');
  for(let j=0;j<gone;j++){let id=src[i++];state.delete(id);if(scan)shots.delete(id)}
  for(let j=0;j<changed;j++,i+=7){
   let id=src[i],old=state.get(id);
   if(id>=meta.length)throw Error('unit');
   if(old!==undefined&&!meta[id][1])travel[id]+=Math.hypot(src[i+1]-src[old+1],src[i+2]-src[old+2])/128;
   state.set(id,i);
   if(scan){if(src[i+5])shots.add(id);else shots.delete(id)}
  }
 }
 // Record compact checkpoints with offsets into the original delta stream.
 let cursor=2;
 while(cursor<src.length){
  if(cursor+2>src.length||++n>72001)throw Error('frame count');
  cursor+=2+src[cursor]+7*src[cursor+1]
 }
 if(!n||cursor!==src.length||meta.length>15000)throw Error('format');
 for(let k=0;k<n;k++){
  if(k%chunk===0)checkpoints.push([i,Uint32Array.from(state.values()),travel.slice()]);
  apply(true);
  const ys=[];
  for(const id of shots){ys.push(src[state.get(id)+2]/128);bins[Math.floor(k*300/n)][meta[id][0]]++}
  if(ys.length)last=ys.sort((a,b)=>a-b)[ys.length>>1];else if(k<1900)last=17+k*.011;
  focus.push(last)
 }
 function at(k){
  if(k<0||k>=n)return;
  const block=Math.floor(k/chunk);
  if(!cache.has(block)){
   const [start,offsets,distances]=checkpoints[block];
   i=start;state.clear();travel.set(distances);
   for(const off of offsets)state.set(src[off],off);
   const rows=[];
   for(let l=block*chunk;l<Math.min(n,(block+1)*chunk);l++){
    apply(false);
    let row=new Uint16Array(state.size*7),path=new Float32Array(state.size),p=0;
    for(const off of state.values()){
     path[p/7]=travel[src[off]];
     for(let j=0;j<7;j++)row[p++]=src[off+j]
    }
    rows.push({row,path})
   }
   if(cache.size>=3)cache.delete(cache.keys().next().value);
   cache.set(block,rows)
  }
  return cache.get(block)[k%chunk]
 }
 return {meta,frames:{length:n},at,bins,focus}
}
async function start(){
 if(!/^\d{1,12}$/.test(id))throw Error('game');
 const get=async url=>{let r=await fetch('/bot/'+url);if(!r.ok)throw Error(url);return r};
 const json=async url=>(await get(url)).json();
 const [index,results]=await Promise.all([json('archive/index.json'),json('results.json')]);
 const date=Object.keys(index).find(d=>String(index[d].id)===id);
 if(!date||!index[date].view)throw Error('match');
 const game=results.find(g=>g.date==date),rival=game?.opponent||'Opponent';
 $('rival').textContent=rival;$('gameid').textContent='4D REPLAY  /  '+id;document.title='RBot vs '+rival+' · 4D';
 const [{meta,frames,at,bins,focus},assets,stats,techNames,catalog]=await Promise.all([
 get('archive/'+id+'.r4').then(r=>r.arrayBuffer()).then(decode),json('v5/long/models.json'),
 json('archive/'+id+'.json.gz').catch(()=>null),json('archive/tech.json').catch(()=>({})),json('v5/six/catalog.json')]);
 
 const events78=stats?.events||[],scores=stats?.scores||[],researchArt=catalog.art;
 const [bodies,drives,weapons]=catalog.power;
 const costs=meta.map(([p,s,w,h,k,id,b,d])=>s||w==='none'?0:Math.floor(bodies[b]*(100+drives[d])/100)+weapons[w]);

 const [pies,pages,kits,tiles,groundImages,names]=assets;
 const duration=Math.max(.1,frames.length/10),fmt=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
 $('duration').textContent='/ '+fmt(duration);$('rail').setAttribute('aria-valuemax',duration);
 const byHull={},byGun={};
for(const m of meta){if(m[1])continue;const [, ,wp,,,,body,drive]=m,kit=kits[body+drive+wp];if(kit){byHull[body+drive]=kit;byGun[wp]=kit}}
for(const m of meta){if(m[1])continue;const [,,wp,,,,body,drive]=m,key=body+drive+wp;
if(!kits[key]&&byHull[body+drive]&&byGun[wp])kits[key]=byHull[body+drive].slice(0,2).concat(byGun[wp].slice(2))}
const outcome=game?.outcome==='win'?'RBot wins':game?.outcome==='loss'?rival+' wins':'Replay ended';
 const T=THREE,view=$('view'),
N=frames.length,ids=new Map(meta.map((m,i)=>[m[5],i])),colors=['#35edda','#ff7944'];
let time=0,playing=false,mode='follow',dist=35,angle=-Math.PI/2,pitch=.87,tx=18.5,tz=60,selected=-1,dirty=true;
const scene=new T.Scene(),camera=new T.PerspectiveCamera(43,1,.2,500),renderer=new T.WebGLRenderer({canvas:$('world'),antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,1.25));scene.background=new T.Color(0x09121b);
scene.add(new T.HemisphereLight(0xeaf6ff,0x79849b,1.7));let sun=new T.DirectionalLight(0xfff5df,2.4);sun.position.set(-10,18,-6);scene.add(sun);
const box=new T.BoxGeometry(),cyl=new T.CylinderGeometry(.5,.5,1,8),flat=new T.MeshBasicMaterial(),solid=new T.MeshStandardMaterial({roughness:.75}),obj=new T.Object3D(),col=new T.Color();
function group(g,mat,n){const m=new T.InstancedMesh(g,mat,n);m.frustumCulled=false;m.count=0;scene.add(m);return m}
const cubes=group(box,solid,6500),round=group(cyl,solid,1800),lights=group(box,flat,3200),base=group(box,solid,2500);
function add(m,c,x,y,z,w,h,l,r=0){obj.position.set(x,y,z);obj.scale.set(w,h,l);obj.rotation.set(0,r,0);obj.updateMatrix();m.setMatrixAt(m.count,obj.matrix);m.setColorAt(m.count++,col.set(c))}
const batches={},materials={},geo={};
let loaded=0;
for(const [name,images] of Object.entries(pages)){
 materials[name]=images.map(data=>{
 const map=new T.TextureLoader().load(data,()=>{loaded++;dirty=true},undefined,()=>{loaded++;dirty=true;console.warn('Texture unavailable')});
 map.flipY=false;map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
 return new T.MeshLambertMaterial({map,side:T.DoubleSide,alphaTest:.4})
 })
}
for(const [name,[v,uv,tex]] of Object.entries(pies)){
 let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();
 batches[name]=materials[tex].map(mat=>group(g,mat,320))
}
const pool=Object.values(batches).flat();
function tank(p,x,z,hull,aim,kit,building=false,path=0,gait=0){
 if(!kit){add(cubes,colors[p],x,.29,z,.74,.56,.9,hull);return}let [shell,drive,tr,gun]=kit,scale=building?1/128:1/118;
 function place(name,rot,x,y,z){
 if(!name)return [x,y,z];
 let m=batches[name][p];if(m.userData.stride)m.userData.stride.setXY(m.count,path,gait);
 obj.position.set(x,y,z);obj.scale.setScalar(scale);obj.rotation.set(0,rot,0);obj.updateMatrix();m.setMatrixAt(m.count++,obj.matrix);
 let [dx,dz,dy]=pies[name][3][0]||[0,0,0];
 return [x+scale*(dx*Math.cos(rot)+dz*Math.sin(rot)),y+scale*dy,z+scale*(dz*Math.cos(rot)-dx*Math.sin(rot))]
 }
 let alt=/vtl/i.test(drive||'')?1.55:.01;let anchor=place(shell,hull,x,alt,z);place(drive,hull,x,building?0:alt,z);
 place(gun,aim,...place(tr,aim,...anchor))
}
const terrainReady=Object.keys(groundImages).length+2*Object.keys(pages).length;
for(const [name,src] of Object.entries(groundImages)){
 const key=+name, decal=key<80, map=new T.TextureLoader().load(src,()=>{loaded++;dirty=true},undefined,()=>{loaded++;dirty=true;console.warn('Texture unavailable')});
 map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;map.wrapS=map.wrapT=T.RepeatWrapping;
 const g=new T.BufferGeometry(),v=[],uv=[];
 for(let z=0;z<149;z++)for(let x=0;x<36;x++){
  let n=z*37+x,code=tiles[n][0],id=code&511,rot=(code>>12)&3;
  if(key!==(decal?id:id===22?84:id===71?85:83))continue;
  for(let i of [0,3,2,0,2,1]){
   let X=x+Number(i===1||i===2),Z=z+Number(i>=2);
   v.push(X,(tiles[Z*37+X][1]-256)/128-.018+(decal?.008:0),Z);
   if(decal){let j=(i+4-rot)%4;uv.push([0,1,1,0][j],[1,1,0,0][j])}
   else{let repeat=key===85?6.4:5;uv.push(X/repeat,1-Z/repeat)}
  }
 }
 g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();
 scene.add(new T.Mesh(g,new T.MeshLambertMaterial({map,color:key===85?0x886651:0xbababa,transparent:decal,depthWrite:!decal,side:T.DoubleSide})))
}
for(const [name,meshes] of Object.entries(batches)){
 let legs=/bd_std/i.test(name),tracks=/htr\d/i.test(name);
 if(!legs&&!tracks)continue;
 for(let mesh of meshes){
 mesh.geometry=mesh.geometry.clone();mesh.material=mesh.material.clone();
 const stride=new T.InstancedBufferAttribute(new Float32Array(640),2);
 mesh.geometry.setAttribute('stride',stride);mesh.userData.stride=stride;
 mesh.material.customProgramCacheKey=()=>legs?'walking':'rolling';
 mesh.material.onBeforeCompile=shader=>{
 shader.vertexShader='attribute vec2 stride; varying vec4 motion;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
 motion=vec4(position.xyz,stride.x);
 ${legs?`float cycle=stride.x*12.0+step(0.0,position.x)*3.14159;
 float amount=(1.0-smoothstep(2.0,26.0,position.y))*stride.y;
 transformed.z+=sin(cycle)*7.0*amount;transformed.y+=max(0.0,cos(cycle))*5.0*amount;`:''}`);
 if(tracks)shader.fragmentShader='varying vec4 motion;\n'+shader.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
 if(motion.y<14.0 && motion.z>-10.0 && abs(normal.x)>0.1){
 float d=motion.z-motion.w*118.0;
 diffuseColor.rgb*=0.78+0.22*smoothstep(0.04,0.22,abs(fract(d/7.0)-0.5));}`.replace(' && abs(normal.x)>0.1',''))
 }
 }
}

function spline(l,a,b,r,u){
 const d=b-a;if(!d)return a;
 const tangent=(x,y)=>x*y<=0?0:2*x*y/(x+y);
 return a+u*(u*(3-2*u)*d+(1-u)*((1-u)*tangent(a-l,d)-u*tangent(d,r-b)))
}
const offsets=Array.from({length:3},()=>new Int32Array(meta.length));
function positions(k,a,b,u){
 const left=at(Math.max(0,k-1))?.row,right=at(Math.min(N-1,k+2))?.row;
 [left,b,right].forEach((row,i)=>{const list=offsets[i];list.fill(-1);for(let j=0;j<row.length;j+=7)list[row[j]]=j});
 points.clear();hit.length=0;
 for(let j=0;j<a.length;j+=7){
 let id=a[j],l=offsets[0][id],i=offsets[1][id],r=offsets[2][id],v=i<0?0:u;
 function coord(c){const start=a[j+c],end=i<0?start:b[i+c];return spline(l<0?start:left[l+c],start,end,r<0?end:right[r+c],v)/128}
 function angleAt(c){let start=a[j+c],delta=i<0?0:((b[i+c]-start+32768)&65535)-32768;return (start+delta*v)*Math.PI/32768}
 let hull=Math.PI+angleAt(3),path=at(k).path[j/7],step=i<0?0:at(Math.min(N-1,k+1)).path[i/7]-path;
 points.set(id,[coord(1),coord(2),j,hull,hull+angleAt(6),path+step*v,Math.min(1,step*16)])
 }
}
function trackCamera(k,u){
 if(mode==='follow')tz=focus[k]*(1-u)+focus[Math.min(N-1,k+1)]*u;
 if(mode!=='unit')return;
 let q=points.get(selected);
 if(!q){mode='free';selected=-1;return}
 let x=q[0]*3,z=q[1]*3,w=3;
 for(let d of [-2,-1,1,2]){
 let row=at(k+d)?.row;if(!row)continue;
 for(let j=0;j<row.length;j+=7)if(row[j]===selected){
 let weight=3-Math.abs(d),next=at(k+d+1)?.row,i=j;
 if(next&&next[i]!==selected){for(i=0;i<next.length&&next[i]!==selected;i+=7){}}
 let v=next&&next[i]===selected?u:0;
 x+=weight*(row[j+1]*(1-v)+(v?next[i+1]*v:0))/128;
 z+=weight*(row[j+2]*(1-v)+(v?next[i+2]*v:0))/128;w+=weight;break
 }}
 tx=x/w;tz=z/w
}

for(let pass=0;pass<3;pass++){
for(let i=1;i<N;i++)focus[i]=focus[i-1]+Math.max(-.32,Math.min(.32,(focus[i]-focus[i-1])*.08));
for(let i=N-2;i>=0;i--)focus[i]=focus[i+1]+Math.max(-.32,Math.min(.32,(focus[i]-focus[i+1])*.08))}
let hist=$('activity').getContext('2d'),mx=Math.max(1,...bins.flat());bins.forEach((v,i)=>{for(let p=0;p<2;p++){hist.fillStyle=colors[p];let h=2+43*v[p]/mx;hist.fillRect(i*6,48,4,p?h:-h)}});
const mm=$('map').getContext('2d'),ring=new T.Mesh(new T.RingGeometry(.72,.79,48),new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide}));ring.rotation.x=-Math.PI/2;scene.add(ring);
const points=new Map(),next=new Map(),hit=[],ray=new T.Raycaster();
const panel=$('mix'),soundPos=new T.Vector3(),buffers={},voices=new Set(),recent=new Map();
const root='/bot/v5/audio1/';
let bank,ctx,songGain,gunGain,engineGain,tread,enabled=false,track=0,lastFrame=-1,ready,active=false,music,seq=0;
const prefKey='wz2100.replay.audio.v1',volumes=['musicVol','engineVol','gunVol'];
function readPrefs(){
 try{
  const value=JSON.parse(localStorage.getItem(prefKey));
  if(value&&typeof value==='object'&&!Array.isArray(value))return value
 }catch{}
 return {}
}
function savePref(key,value){
 try{localStorage.setItem(prefKey,JSON.stringify({...readPrefs(),[key]:value}))}catch{}
}
function restoreMix(){
 const prefs=readPrefs();
 for(const key of volumes){
  const slider=$(key),v=prefs[key];
  if(Number.isInteger(v)&&v>=0&&v<=100)slider.value=String(v);
  slider.nextElementSibling.textContent=slider.value+'%';
  slider.oninput?.()
 }
 if(Number.isInteger(prefs.track)&&prefs.track>=0&&prefs.track<3&&prefs.track!==track){
  track=prefs.track;
  $('song').textContent='Original soundtrack · 0'+(track+1);
  if(tread)choose()
 }
}
restoreMix();
for(const key of volumes)$(key).addEventListener('input',()=>savePref(key,Number($(key).value)));
function audioLabel(){
 $('audioBtn').textContent=!enabled?'♫ Sound off':active&&ctx.state!=='running'?'♫ Tap for sound':'♫ Sound on'
}
function unlockAudio(){
 if(enabled&&active&&ctx.state!=='running')ctx.resume().catch(audioLabel)
}
for(const event of ['pointerdown','touchend','keydown','click'])document.addEventListener(event,unlockAudio,true);
window.addEventListener('storage',event=>{
 if(event.key!==prefKey)return;
 restoreMix();
 const wanted=readPrefs().enabled===true;
 if(enabled!==wanted&&!$('listen').disabled)toggleSound(true)
});

function note(s='Battle sounds reconstructed from replay events'){$('audioInfo').textContent=s}
async function choose(){
 const request=++seq;
 if(music){music.onended=null;music.stop();music.disconnect();music=null}
 $('song').textContent='Original soundtrack · 0'+(track+1);
 try{
  const res=await fetch(root+'track'+(track+1)+'.opus');
  if(!res.ok)throw Error('music');
  const buffer=await ctx.decodeAudioData(await res.arrayBuffer());
  if(request!==seq)return;
  music=ctx.createBufferSource();music.buffer=buffer;music.connect(songGain);
  music.onended=()=>{music=null;track=(track+1)%3;choose()};music.start();note()
 }catch{if(request===seq)note('Music unavailable. Try the next track.')}
}
$('skipSong').onclick=()=>{track=(track+1)%3;savePref('track',track);choose()};
function initAudio(){
 ctx=new AudioContext({sampleRate:32000});
 ctx.onstatechange=audioLabel;
 const main=ctx.createDynamicsCompressor();main.connect(ctx.destination);
 function channel(id,scale){
  const gain=ctx.createGain(),slider=$(id);
  slider.oninput=()=>{slider.nextElementSibling.textContent=slider.value+'%';gain.gain.setTargetAtTime(scale*slider.value/100,ctx.currentTime,.018)};
  slider.oninput();gain.connect(main);return gain
 }
 songGain=channel('musicVol',.75);gunGain=channel('gunVol',.45);engineGain=channel('engineVol',.38)
}
async function loadSounds(){
 const res=await fetch(root+'battle2.json');if(!res.ok)throw Error('bank');
 bank=await res.json();
 await Promise.all(Object.entries(bank.fx).map(async ([name,src])=>{
  buffers[name]=await ctx.decodeAudioData(Uint8Array.from(atob(src),c=>c.charCodeAt(0)).buffer)
 }));
 const loop=ctx.createBufferSource();loop.buffer=buffers['tread.ogg'];loop.loop=true;
 tread=ctx.createGain();tread.gain.value=0;loop.connect(tread).connect(engineGain);loop.start();
 choose()
}
function cut(){
 for(const src of voices)src.stop();voices.clear();recent.clear();lastFrame=-1;
 if(tread){tread.gain.cancelScheduledValues(ctx.currentTime);tread.gain.value=0}
}
function soundState(){
 const run=enabled&&playing&&!scrubbing&&!document.hidden&&loaded===terrainReady;
 if(active===run)return;
 active=run;
 if(run)ctx.resume().catch(audioLabel);else{cut();ctx.suspend()}
 audioLabel()
}
function mixer(open){
 if(open)showTech(false);
 panel.hidden=!open;$('audioBtn').setAttribute('aria-expanded',String(open))
}
$('mixClose').onclick=()=>mixer(false);
panel.onkeydown=e=>{if(e.key==='Escape')mixer(false);e.stopPropagation()};
async function toggleSound(restore=false){
 if($('listen').disabled)return;
 if(!enabled){
  $('listen').disabled=true;$('listen').textContent='Loading sounds…';
  try{
   if(!ctx)initAudio();
   ctx.resume().catch(audioLabel);ready??=loadSounds();await ready;
   enabled=true;if(!playing||document.hidden||scrubbing||loaded!==terrainReady)ctx.suspend()
  }catch(e){ready=null;ctx?.suspend();note('Audio unavailable. Please retry.');$('listen').textContent='Retry sound';return}
  finally{$('listen').disabled=false}
 }else enabled=false;
 $('listen').textContent=enabled?'Mute sound':'Enable sound';
 if(!restore)savePref('enabled',enabled);
 audioLabel();
 $('skipSong').disabled=!enabled;
 soundState()
}
$('listen').onclick=()=>toggleSound();
$('audioBtn').onclick=()=>{const open=panel.hidden;mixer(open);if(open&&!enabled)toggleSound()};
document.addEventListener('visibilitychange',soundState);

function effect(name,x,z,level){
 if(!buffers[name]||voices.size>=10||ctx.currentTime-(recent.get(name)??-1)<.115)return;
 recent.set(name,ctx.currentTime);
 const source=ctx.createBufferSource(),pan=ctx.createStereoPanner(),vol=ctx.createGain();
 source.buffer=buffers[name];pan.pan.value=Math.max(-.9,Math.min(.9,soundPos.set(x,.5,z).project(camera).x));
 vol.gain.value=level*Math.min(1,44/dist);
 source.connect(vol).connect(pan).connect(gunGain);
 voices.add(source);source.onended=()=>voices.delete(source);source.start();
}
function hear(k){
 if(!active||ctx.state!=='running'||k===lastFrame)return;
 if(k<lastFrame||k-lastFrame>20)cut();
 let moving=0;
 for(let f=Math.max(lastFrame<0?k:lastFrame+1,k-5);f<=k;f++){
  const row=at(f).row,old=at(f-1)?.row;
  const alive=new Set();
  for(let j=0;j<row.length;j+=7){
   const id=row[j],m=meta[id],x=row[j+1]/128,z=row[j+2]/128;
   alive.add(id);
   if(!onScreen(x,z,m[1]))continue;
   if(row[j+5])effect(bank.guns[m[2]],x,z,.85);
   if(f===k&&!m[1]&&/track|wheel/i.test(m[7])&&points.get(id)?.[6]>.02)moving++
  }
  if(old)for(let j=0;j<old.length;j+=7){
   let id=old[j],x=old[j+1]/128,z=old[j+2]/128;
   if(meta[id][1]&&!alive.has(id)&&onScreen(x,z,true))effect('bldfall.ogg',x,z,.62)
  }
 }
 tread.gain.setTargetAtTime(Math.min(1,Math.sqrt(moving)/4)*Math.min(1,45/dist),ctx.currentTime,.14);lastFrame=k
}

function draw(){
let k=Math.min(N-1,Math.floor(time*10)),a=at(k)?.row,b=at(Math.min(k+1,N-1))?.row,u=k===N-1?0:time*10-k;
positions(k,a,b,u);trackCamera(k,u);camera.position.set(tx+Math.sin(angle)*dist*Math.cos(pitch),dist*Math.sin(pitch),tz+Math.cos(angle)*dist*Math.cos(pitch));camera.lookAt(tx,0,tz);camera.updateMatrixWorld();clip.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));hear(k);
for(let m of pool)m.count=0;cubes.count=round.count=lights.count=0;let counts=[[0,0],[0,0]];mm.fillStyle='#182634';mm.fillRect(0,0,390,100);ring.visible=false;$('read').style.display='none';
for(let [id,[x,z,j,yaw,aim,path,gait]] of points){
const [p,s,n,initial,kind,unit,body,drive,changes]=meta[id],max=s?initial:(changes.filter(v=>v[0]<=k).at(-1)?.[1]||initial),c=colors[p],hp=a[j+4],t=points.get(a[j+5]-1),r=t?Math.atan2(t[0]-x,t[1]-z):Math.PI-a[j+3]*Math.PI/128;
counts[p][+s]++;mm.fillStyle=c;mm.fillRect(z*2.6,100-x*2.7,s?3:2,s?3:2);
if(!onScreen(x,z,s)&&!t)continue;
let height=.55;const dark=0x111b26,metal=0x506678;
if(s){

let facing=yaw;
height=/Wall|Gate|Extractor/.test(n)?.55:1;
tank(p,x,z,facing,aim,kits[n],true)
}else{
let hull=yaw;
let targetAngle=aim;
tank(p,x,z,hull,targetAngle,kits[body+drive+n],false,path,gait);
height=.32;
add(round,0x0a1219,x,.002,z,drive==='CyborgLegs'?.23:.65,.006,drive==='CyborgLegs'?.25:.87,hull);
if(hp<max*.72)add(lights,hp<max*.35?0xff4362:0xf5cb6c,x,.86,z,.79*hp/max,.04,.055)
}
if(t){let dx=t[0]-x,dz=t[1]-z,len=Math.hypot(dx,dz),f=.35+u*.53;add(lights,p?0xffb455:0xb7ffff,x+dx*f,.52,z+dz*f,.024,.024,Math.min(.47,len*.13),r);add(lights,0xffde88,x+dx*.88,.52,z+dz*.88,.13,.13,.13)}
let proj=new T.Vector3(x,height,z).project(camera);hit.push([proj.x,proj.y,id]);
if(id===selected){ring.visible=true;ring.position.set(x,.07,z);ring.scale.setScalar(s?Math.max(max,kind):1);
$('read').style.display='block';
let title=n==='none'?(kind===3?'Construction Truck':'Cyborg Engineer'):names[n]||n;
let detail=s?'Structure':drive==='CyborgLegs'?names[body]:names[body]+'  •  '+names[drive];
let ratio=Math.round(hp/max*100);
$('read').innerHTML='<em class="p'+p+'">'+(p?esc(rival)+'  /  SOUTH':'RBOT  /  NORTH')+'</em><strong>'+esc(title)+'</strong><small>'+esc(detail)+'</small>'+(s?'':'<progress class="p'+p+'" max="100" value="'+ratio+'"></progress>')+'<small>' + hp+(s?'':' / '+max)+' HP <span>'+(s?'':ratio+'%')+'</span></small><small>'+(s?"Structure":"Unit")+" #"+unit+'</small>'}
}
footprint();
for(let m of [cubes,round,lights,...pool]){
 m.visible=m.count>0;if(!m.visible)continue;
 for(let attr of [m.userData.stride,m.instanceMatrix,m.instanceColor])if(attr){if(attr.updateRange)attr.updateRange.count=m.count*attr.itemSize;attr.needsUpdate=true}
}
renderer.render(scene,camera);
counts.forEach(([a,b],i)=>label(i?'south':'north',a+' units · '+b+' structures'));
label('clock',String(Math.floor(time/60)).padStart(2,'0')+':'+String(Math.floor(time%60)).padStart(2,'0'));$('cursor').style.left=time*100/duration+'%';$('rail').setAttribute('aria-valuenow',Math.floor(time));$('outcome').textContent=time>=duration?outcome:'';
$('follow').classList.toggle('on',mode==='follow');$('wide').classList.toggle('on',mode==='wide');label('play',playing?'Ⅱ Pause':'▶ Play');scoreAt(k);updateResearch();dirty=false}
const clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
function seek(t){time=clamp(t,0,duration);if(time>=duration)playing=false;dirty=true}
function reset(){cancelMove();tx=14;angle=-Math.PI/2;pitch=.87;dist=Math.max(41,48/camera.aspect);mode='follow';dirty=true}
function resize(){camera.aspect=view.clientWidth/view.clientHeight;camera.updateProjectionMatrix();renderer.setSize(view.clientWidth,view.clientHeight);if(mode==='wide')$('wide').click();dirty=true}
$('wide').onclick=()=>{if(mode!=='wide'){lastDist=dist;lastPitch=pitch;lastAngle=angle}reset();tx=18.5;mode='wide';pitch=1.52;tz=75;dist=Math.max(63,205/camera.aspect)};
$('follow').onclick=$('reset').onclick=reset;
$('play').onclick=()=>{if(time>=duration)time=0;playing=!playing;dirty=true}
$('prev').onclick=()=>seek(time-10);$('next').onclick=()=>seek(time+10);
for(const [label,ratio] of [['Start',0],['25%',.25],['Halfway',.5],['75%',.75],['Peak fire',bins.findIndex(v=>v[0]+v[1]===Math.max(...bins.map(w=>w[0]+w[1])))/300],['Endgame',Math.max(.9,1-30/duration)]]){
let b=document.createElement('button');b.dataset.t=ratio*duration;b.textContent=fmt(+b.dataset.t)+' '+label;$('marks').append(b)}
document.querySelectorAll('[data-t]').forEach(e=>e.onclick=()=>{reset();seek(+e.dataset.t)});
const mini=$('map'),keys=new Set(),groundPlane=new T.Plane(new T.Vector3(0,1,0),0);
let moving=null,zoom=null,miniID=null,drag=null,canvas=$('world'),lastDist=23,lastPitch=.87,lastAngle=-Math.PI/2;
function cancelMove(){moving=zoom=null;keys.clear()}
function leaveWide(){
 if(mode==='wide'){dist=lastDist;angle=lastAngle;pitch=lastPitch}
 mode='free'
}
function goMap(e){
 const rect=mini.getBoundingClientRect();
 leaveWide();zoom=null;
 moving=[clamp(37*(1-(e.clientY-rect.top)/rect.height),0,37),clamp(150*(e.clientX-rect.left)/rect.width,0,150)];
 dirty=true
}
mini.onpointerdown=e=>{if(e.button!==0)return;miniID=e.pointerId;mini.setPointerCapture(miniID);goMap(e)};
mini.onpointermove=e=>{if(e.pointerId===miniID)goMap(e)};
mini.onpointerup=e=>{if(e.pointerId===miniID){goMap(e);miniID=null}};
mini.onlostpointercapture=()=>miniID=null;
function ground(x,y){
 ray.setFromCamera({x,y},camera);
 return ray.ray.intersectPlane(groundPlane,new T.Vector3())
}
function footprint(){
 mm.beginPath();
 for(const [x,y] of [[-1,1],[1,1],[1,-1],[-1,-1]]){
 let p=ground(x,y)||ray.ray.at(450,new T.Vector3());
 mm.lineTo(p.z*2.6,100-p.x*100/37)
 }
 mm.closePath();mm.fillStyle='#e1f5ff20';mm.fill();mm.lineWidth=1.7;mm.strokeStyle='#fff';mm.stroke();
 mm.fillStyle='white';mm.fillRect(tz*2.6-2,100-tx*100/37-2,4,4)
}
canvas.oncontextmenu=e=>e.preventDefault();
canvas.onpointerdown=e=>{
 cancelMove();canvas.setPointerCapture(e.pointerId);
 drag=[e.clientX,e.clientY,angle,pitch,tx,tz,e.button===0&&!e.shiftKey]
};
canvas.onpointermove=e=>{
 if(!drag)return;
 let [x,y,a,p,h,v,pan]=drag,dx=e.clientX-x,dy=e.clientY-y;
 if(Math.hypot(dx,dy)<3)return;
 mode='free';
 if(pan){
 let f=2*dist*Math.tan(camera.fov*Math.PI/360)/view.clientHeight;
 let across=dx*f,forward=dy*f/Math.max(.36,Math.sin(p));
 tx=clamp(h-across*Math.cos(a)-forward*Math.sin(a),0,37);
 tz=clamp(v+across*Math.sin(a)-forward*Math.cos(a),0,150)
 }else{angle=a-dx*.006;pitch=clamp(p+dy*.005,.24,1.56)}
 dirty=true
};
canvas.onlostpointercapture=()=>drag=null;
function roll(e){
 e.preventDefault();moving=null;if(mode==='wide')mode='free';
 zoom=clamp((zoom??dist)*Math.exp(clamp(e.deltaY*(e.deltaMode?16:1),-450,450)*.00135),3,Math.max(160,210/camera.aspect));dirty=true
}
canvas.onwheel=mini.onwheel=roll;
window.addEventListener('keydown',e=>{
 if(e.target.tagName==='SELECT'||e.altKey||e.metaKey||e.ctrlKey)return;
 if(['KeyW','KeyA','KeyS','KeyD'].includes(e.code)){leaveWide();moving=null;keys.add(e.code);e.preventDefault()}
});
window.onkeyup=e=>keys.delete(e.code);
window.onblur=()=>{keys.clear();drag=null};
function glide(dt){
 const ease=1-Math.exp(-dt*17);
 if(moving){
 tx+=(moving[0]-tx)*ease;tz+=(moving[1]-tz)*ease;
 if(Math.abs(tx-moving[0])+Math.abs(tz-moving[1])<.015){[tx,tz]=moving;moving=null}
 dirty=true
 }
 if(zoom!==null){dist+=(zoom-dist)*ease;if(Math.abs(dist-zoom)<.01){dist=zoom;zoom=null}dirty=true}
 if(keys.size){
 const dx=keys.has('KeyD')-keys.has('KeyA'),dy=keys.has('KeyS')-keys.has('KeyW'),f=dist*dt*.87/Math.max(1,Math.hypot(dx,dy));
 tx=clamp(tx+f*(dx*Math.cos(angle)+dy*Math.sin(angle)),0,37);
 tz=clamp(tz+f*(-dx*Math.sin(angle)+dy*Math.cos(angle)),0,150);dirty=true
 }
}
const clip=new T.Frustum(),vp=new T.Matrix4(),sphere=new T.Sphere();
function onScreen(x,z,s){
 sphere.center.set(x,.55,z);sphere.radius=s?2.6:1.45;return clip.intersectsSphere(sphere)
}
function label(id,value){let el=$(id);if(el.textContent!==value)el.textContent=value}
let scrubbing=false;function scrub(e){let b=$('rail').getBoundingClientRect();seek((e.clientX-b.left)/b.width*duration)}
$('rail').onpointerdown=e=>{e.currentTarget.setPointerCapture(e.pointerId);scrubbing=true;scrub(e)};$('rail').onpointermove=e=>{if(scrubbing)scrub(e)};$('rail').onlostpointercapture=()=>scrubbing=false;
canvas.onpointerup=e=>{if(drag&&drag[6]&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){let b=canvas.getBoundingClientRect(),best=26;selected=-1;for(let [x,y,id] of hit){let d=Math.hypot((x+1)*b.width/2-e.clientX+b.left,(1-y)*b.height/2-e.clientY+b.top);if(d<best){best=d;selected=id}}if(selected>=0)showTech(false);dirty=true}drag=null};
window.onkeydown=e=>{if(e.target===$('audioBtn'))return;if(e.target.tagName==='SELECT')return;if(e.code==='Space'){e.preventDefault();$('play').click()}if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();seek(time+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?10:.5))}if(e.key==='Escape'){selected=-1;dirty=true}};
let lastTick=performance.now();function tick(now){if(!warmed&&loaded===terrainReady)warm();glide(Math.min(.06,(now-lastTick)/1000));if(playing&&loaded===terrainReady)seek(time+Math.min(now-lastTick,120)/1000*parseFloat($('speed').value));lastTick=now;soundState();if(dirty)draw();requestAnimationFrame(tick)}
let shown=true,stamp=-1;
function showTech(on){shown=on;$('research').hidden=!on;$('techToggle').classList.toggle('on',on);if(on){selected=-1;dirty=true;stamp=-1}}
$('techToggle').onclick=()=>{mixer(false);showTech(!shown)};$('closeTech').onclick=()=>showTech(false);
$('table78').innerHTML=[0,1].map(p=>'<div class="logCol"><div class="logTitle"><b>'+esc(p?rival:'RBot')+'</b><span></span></div><div class="logRows"></div></div>').join('');
const cols=Array.from($('table78').children);
function updateHistory(){
 if(!shown)return;
 let reached=events78.filter(e=>e[0]<=time*1000+102.00001);
 if(stamp===reached.length)return;
 stamp=reached.length;
 cols.forEach((col,p)=>{
 let list=reached.filter(e=>e[1]===p).reverse(),box=col.lastElementChild,top=box.scrollTop,prior=box.scrollHeight;
 col.querySelector('span').textContent=list.length;
 box.innerHTML=list.map(([t,player,n])=>'<button data-jump="'+t+'"><time>'+fmt(t/1000)+'</time>'+(researchArt[n]?'<img class=art alt="" src="'+researchArt[n]+'">':'')+'<span>'+esc(techNames[n]||n)+'</span>'+gap(t,player,n)+'</button>').join('')||'<p>No research completed yet</p>';
 box.scrollTop=top>3?top+box.scrollHeight-prior:0;
 })
}
$('table78').onclick=e=>{const btn=e.target.closest('button');if(!btn)return;playing=false;seek((+btn.dataset.jump-102)/1000+.001);cols.forEach(c=>c.lastElementChild.scrollTop=0)};
const feeds=['north','south'].map(id=>{
 const el=document.createElement('div');el.className='feed';$(id).after(el);
 el.onclick=e=>{const b=e.target.closest('button');if(b){playing=false;seek((+b.dataset.jump-102)/1000+.001)}};
 return el
});
let tickStamp=-1;
function updateResearch(){
 let rows=events78.filter(e=>e[0]<=time*1000+102.00001);
 if(rows.length!==tickStamp){
 feeds.forEach((el,p)=>{
 const recent=rows.filter(e=>e[1]===p).reverse().slice(0,3);
 const key=JSON.stringify(recent.map(e=>[e,gap(...e)]));
 if(el.dataset.key===key)return;
 el.dataset.key=key;
 const cls=playing&&rows.length>tickStamp&&rows.slice(tickStamp).some(e=>e[1]===p)?'new':'';
 el.innerHTML=recent.map(([t,player,n])=>'<button class="'+cls+'" data-jump="'+t+'" title="'+esc(techNames[n]||n)+'"><time>'+fmt(t/1000)+'</time>'+(researchArt[n]?'<img class=art alt="" src="'+researchArt[n]+'">':'')+'<span>'+esc(techNames[n]||n)+'</span>'+gap(t,player,n)+'</button>').join('')
 });tickStamp=rows.length
 }
 updateHistory()
}
const scoreEls=feeds.map((feed,p)=>{
 const el=document.createElement('div');el.className='score';feed.before(el);
 el.innerHTML='<span title="Build power of surviving armed units, using body, propulsion and weapon costs">Army <b id="army'+p+'"></b> power</span><span>Kills <b id="kills'+p+'"></b> <small id="asof'+p+'"></small></span>';
 return el
});
let scoreTick=-1;
function scoreAt(k){
 if(k===scoreTick)return;
 scoreTick=k;
 const values=[0,0],frame=at(k)?.row,record=scores.slice().reverse().find(r=>r[0]<=k*100+102);
 for(let j=0;j<frame.length;j+=7){const ix=frame[j];values[meta[ix][0]]+=costs[ix]}
 values.forEach((v,p)=>{
 label('army'+p,Number.isFinite(v)?v.toLocaleString('en-GB'):'—');label('kills'+p,record?String(record[p+1]):'—');label('asof'+p,record?'at '+fmt(record[0]/1000):'')
 })
}
function gap(t,p,n){
 const other=events78.find(e=>e[2]===n&&e[1]!==p&&e[0]<=time*1000+102.00001);
 if(!other)return '';
 const d=other[0]-t,secs=Math.abs(d)/1000;
 return '<em class="gap '+(d>0?'early':'')+'">'+(d===0?'Tied':secs+'s '+(d>0?'earlier':'later'))+'</em>'
}

const cinemaBtn=$('cinema'),exitBtn=$('exitFilm');
let savedView=null,hideTimer;
function revealExit(){
 if(!savedView)return;
 exitBtn.hidden=false;clearTimeout(hideTimer);
 hideTimer=setTimeout(()=>exitBtn.hidden=true,2200)
}
function cinemaToggle(){
 cancelMove();drag=null;
 if(!savedView){
  savedView={mode,dist,angle,pitch,tx,tz,selected,shown,playing,lastPitch,lastAngle,lastDist};
  mixer(false);cinemaBtn.blur();showTech(false);selected=-1;mode='follow';
  document.body.classList.add('film');resize();reset();
  if(time>=duration)seek(0);
  playing=true;revealExit();
 }else{
  clearTimeout(hideTimer);exitBtn.hidden=true;
  document.body.classList.remove('film');resize();
  ({mode,dist,angle,pitch,tx,tz,selected,playing,lastPitch,lastAngle,lastDist}=savedView);
  showTech(savedView.shown);savedView=null;dirty=true;
  if(time>=duration)playing=false
 }
}
cinemaBtn.onclick=exitBtn.onclick=cinemaToggle;
window.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey||e.target.tagName==='SELECT')return;
 if(e.code==='KeyC'||(savedView&&e.key==='Escape')){
  e.stopImmediatePropagation();e.preventDefault();if(!e.repeat)cinemaToggle()
 }else if(savedView&&['KeyW','KeyA','KeyS','KeyD'].includes(e.code))e.stopImmediatePropagation()
},true);
view.addEventListener('pointermove',revealExit);
view.addEventListener('pointerdown',e=>{if(savedView&&e.target===canvas){e.stopImmediatePropagation();revealExit()}},true);
view.addEventListener('wheel',e=>{if(savedView){e.preventDefault();e.stopImmediatePropagation()}},{capture:true,passive:false});
let warmed=false;
function warm(){
 const state=[mode,tx,tz,angle,pitch,dist,time];
 mode='wide';tx=18.5;tz=75;pitch=1.52;angle=-Math.PI/2;dist=200;time=duration*.58;
 for(let m of pool){renderer.initTexture(m.material.map);m.visible=true}
 renderer.compile(scene,camera);
 draw();
 [mode,tx,tz,angle,pitch,dist,time]=state;
 warmed=true;dirty=true
}
window.onresize=resize;resize();showTech(false);reset();time=0;playing=true;draw();if(readPrefs().enabled===true)toggleSound(true);$('err').style.display='none';requestAnimationFrame(tick)

}
start().catch(e=>{console.error(e);$('err').style.display='block';$('err').innerHTML='Replay unavailable. <a href="/bot">Return to matches</a>'})
