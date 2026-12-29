function readReplay(buf){
 const dv=new DataView(buf),end=buf.byteLength-8
 if(end<4||dv.getUint32(end+4,true)!==0x364252)return {...decode(buf),extra:null}
 const size=dv.getUint32(end,true)
 if(size<8||size>=end)throw Error('V6 bounds')
 const base=decode(buf.slice(0,size))
 const payload=fflate.gunzipSync(new Uint8Array(buf,size,end-size))
 let extra
 if(payload[0]===123)extra=JSON.parse(new TextDecoder().decode(payload))
 else{
 const text=new TextDecoder().decode(payload)
 if(!text.startsWith('X6\n'))throw Error('V6 data')
 const ids=new Map(base.meta.map((m,i)=>[m[5],i])),s={},shots=[],live=new Map()
 for(let pos=3;pos<text.length;){
 const nl=text.indexOf('\n',pos);if(nl<0)throw Error('V6 truncated')
 const v=text.slice(pos,nl).split(' ');pos=nl+1
 const tag=v[0],t=+v[1]-102,key=+v[2]
 if(tag==='s'||tag==='d'){
 const j=ids.get(key);if(j!=null)(s[j]??=[]).push([t,...v.slice(3).map((x,i)=>tag==='d'&&i>=8&&(i-8)%3===0?x:+x)])
 }else if(tag==='L'){
 const sh={t,src:+v[3],target:+v[4],p:+v[6],w:v[7],slot:+v[14],dest:v.slice(11,14).map(Number),path:[[t,...v.slice(8,11).map(Number)]]}
 live.set(key,sh);shots.push(sh)
 }else{
 const sh=live.get(key);if(!sh)throw Error('V6 shot')
 if(t>=sh.path.at(-1)[0])sh.path.push([t,...v.slice(3,6).map(Number)])
 if(tag==='I'){sh.end=t;sh.hit=+v[6];live.delete(key)}
 }
 }
 shots.sort((a,b)=>a.t-b.t)
 extra={version:6,n:base.frames.length,s,shots}
 }
 return {...base,extra}
}

const $=id=>document.getElementById(id), id=new URLSearchParams(location.search).get('game');
const esc=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;");
function decode(raw){
 const data=fflate.gunzipSync(new Uint8Array(raw)),dv=new DataView(data.buffer,data.byteOffset,data.length);
 if(dv.getUint32(0,true)!==0x354252)throw Error('format');
 const end=data.length-4-dv.getUint32(data.length-4,true),meta=JSON.parse(fflate.strFromU8(data.subarray(end,-4)));
 const src=new Uint16Array(data.buffer,data.byteOffset,end/2),state=new Map(),travel=new Float32Array(meta.length);
 const roster=[],losses=[];const chunk=96, checkpoints=[], cache=new Map(), bins=Array.from({length:300},()=>[0,0]),focus=[],shots=new Set();
 let kScan=0,i=2,n=0,last=40;
 function apply(scan){
  const gone=src[i++],changed=src[i++];
  if(i+gone+changed*7>src.length)throw Error('frame bounds');
  for(let j=0;j<gone;j++){let id=src[i++];if(scan&&state.has(id)){const o=state.get(id);losses.push([kScan,id,src[o+1]/128,src[o+2]/128])}state.delete(id);if(scan)shots.delete(id)}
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
  kScan=k;apply(true);if(k%10===0){const group=[];for(const off of state.values()){const j=src[off];if(!meta[j][1])group.push(j,src[off+1],src[off+2])}roster.push(Uint16Array.from(group))}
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
 return {roster,losses,meta,frames:{length:n},at,bins,focus}
}
async function start(){
 if(!/^\d{1,12}$/.test(id))throw Error('game');
 const get=async url=>{let r=await fetch('/bot/'+url);if(!r.ok)throw Error(url);return r};
 const json=async url=>(await get(url)).json();
 const [index,results]=await Promise.all([json('archive/index.json'),json('results.json')]);
 const date=Object.keys(index).find(d=>String(index[d].id)===id);
 if(!date||!index[date].view)throw Error('match');
 for(const a of document.querySelectorAll('.getReplay')){
 a.href='/bot/archive/'+id+'.zip';a.download='RBot-'+id+'.zip';a.title='Original Warzone 2100 replay ZIP'
 a.hidden=!index[date].bytes
}
const game=results.find(g=>g.date==date),rival=game?.opponent||'Opponent';
 $('rival').textContent=rival;$('gameid').textContent='4D REPLAY  /  '+id;document.title='RBot vs '+rival+' · 4D';
 const [{roster,losses,meta,frames,at,bins,focus,extra},assets,stats,techNames,catalog,defs]=await Promise.all([
 get('archive/'+id+'.r4').then(r=>r.arrayBuffer()).then(readReplay),json('v5/replay6/models-33bc4e30e86127.json'),
 json('archive/'+id+'.json.gz').catch(()=>null),json('archive/tech.json').catch(()=>({})),json('v5/six/catalog.json'),json('v5/replay6/defs.json')]);
 
 const events78=stats?.events||[],scores=stats?.scores||[],researchArt=catalog.art;
 const [bodies,drives,weapons]=catalog.power;
 const costs=meta.map(([p,s,w,h,k,id,b,d])=>s||w==='none'?0:Math.floor(bodies[b]*(100+drives[d])/100)+weapons[w]);

 const [pies,pages,kits,tiles,groundImages,names,parts]=assets;
 const duration=Math.max(.1,frames.length/10),fmt=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
 $('duration').textContent='/ '+fmt(duration);$('rail').setAttribute('aria-valuemax',duration);
 const unknown=new Set(),used=new Set(),legacyGate='A0HardcreteMk1Gate'
function assemble(m){
 const [,structure,n,,kind,,body,drive]=m
 if(structure)return kits[n]
 const gun=n==='none'?'role'+kind:n
 const exact=kits[body+drive+gun]
 if(exact)return exact
 const chassis=parts.hulls[body],turret=parts.guns[gun]
 if(chassis&&turret)return [chassis[0],chassis[1][drive],...turret]
 if(kits[body+drive+n])return kits[body+drive+n]
 if(chassis){unknown.add(body+'/'+drive+'/'+gun);return [chassis[0],chassis[1][drive]]}
}
const modelsFor=meta.map((m,i)=>{
 let kit=assemble(m)
 if(!kit){unknown.add(m[2]);kit=m[1]?kits.WallTower02:kits.Body5RECHalfTrackCannon1Mk1}
 for(const name of [...kit,...(parts.variants[m[2]]||[]),...(parts.modules[m[2]]||[])])if(name)used.add(name)
 if(!m[1])for(const r of extra?.s?.[i]||[])for(let j=9;j<r.length;j+=3)
  for(const name of parts.guns[r[j]]||[])if(name)used.add(name)
 return kit
})
$('view').dataset.unresolved=unknown.size
if(unknown.size)console.warn('Approximate replay models',Array.from(unknown))
const textures=new Set(Array.from(used,n=>pies[n][2]))
const connectors=new Set(parts.links),grid=new Set(),traffic=new Map()
const tile=(p,x,z)=>p*65536+Math.floor(z)*256+Math.floor(x)
const shapes=[0,0,0,0,0,3,3,2,0,3,3,2,0,2,2,1]
const doors=meta.some((m,i)=>m[2]===legacyGate&&!(extra?.s?.[i]?.[0]?.length>=11))
function rebuildGrid(){
 grid.clear();traffic.clear()
 for(const [i,[x,z]] of points){
  const [p,s,n,,,,,drive]=meta[i],key=tile(p,x,z)
  if(s){if(connectors.has(n))grid.add(key);continue}
  if(!doors||drive==='V-Tol')continue
  // Legacy captures have no gate state. Estimate clearance from friendly ground traffic.
  for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){
   const dx=Math.floor(x)+a+.5-x,dz=Math.floor(z)+b+.5-z
   const clearance=Math.min(1,(1.45-Math.hypot(dx,dz))*2)
   const c=key+a+b*256
   if(clearance>0)traffic.set(c,Math.max(clearance,traffic.get(c)||0))
  }
 }
}
function wallShape(key){
 return shapes[+grid.has(key-1)+2*grid.has(key+1)+4*grid.has(key-256)+8*grid.has(key+256)]
}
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
 if(!textures.has(name))continue
 materials[name]=images.map(data=>{
 const map=new T.TextureLoader().load(data,()=>{loaded++;dirty=true},undefined,()=>{loaded++;dirty=true;console.warn('Texture unavailable')});
 map.flipY=false;map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
 return new T.MeshLambertMaterial({map,side:T.DoubleSide,alphaTest:.4})
 })
}
for(const [name,[v,uv,tex]] of Object.entries(pies)){
 if(!used.has(name))continue
 let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();
 // L junctions are asymmetric. Convert the PIE lateral axis for the viewer's yaw.
 if(Object.values(parts.variants).some(variants=>variants[3]===name))g.scale(-1,1,1)
 batches[name]=materials[tex].map(mat=>group(g,mat,640))
}
const args=new URLSearchParams(location.search)
const upper=(a,t,key)=>{let l=0,h=a.length;while(l<h){let m=(l+h)>>1;if(a[m][key]<=t)l=m+1;else h=m}return l}
const shells=extra?.shots||[],states=extra?.s||{},dismantled=new Set()
if(extra&&extra.n!==N)throw Error('Replay frame mismatch')
const role={1:'Sensor vehicle',3:'Construction truck',8:'Mobile repair vehicle',10:'Cyborg engineer',11:'Cyborg mechanic',13:'Super transport'}
const action={1:'Moving',2:'Building',4:'Dismantling',5:'Repairing',6:'Attacking',7:'Observing',8:'Fire support',14:'Repairing unit',17:'Firing on the move',18:'Moving to build',26:'Repair queue',27:'Returning for repairs',28:'At repair facility',32:'Returning to rearm',33:'Waiting for pad',34:'Approaching pad',35:'Rearming',36:'Attack run',37:'Leaving pad'}
for(const [j,a] of Object.entries(states))if(!meta[j][1]){
 if(meta[j][2]!=='none')costs[j]=a[0][6]
 for(const r of a)if(r[2]===4)dismantled.add(r[4])
}
function sample(j){
 const a=states[j];if(!a)return
 const ms=time*1000,i=upper(a,ms,0)-1,r=a[i];if(!r)return
 const next=a[i+1]
 if(!next||next[0]-ms>100)return r
 const v=r.slice(),f=1-(next[0]-ms)/100
 for(const k of meta[j][1]?[1,7]:[1,5,7,8,10,11,13,14]){
  if(k>=v.length||k>=next.length)continue
  v[k]+=(((next[k]-v[k]+32768)&65535)-32768)*f
 }
 if(meta[j][1]&&v.length>=11)v[8]+=(next[8]-v[8])*f
 return v
}
if(extra)bins.forEach(v=>v.fill(0))
let span=0
const moments={},centres=Array.from({length:Math.ceil(duration)+1},()=>[])
for(const sh of shells){
 const type=defs.guns[sh.w],q=sh.path
 sh.kind=type==='BOMB'?'bomb':/HOWITZERS|MORTARS/.test(type)?'arty':/ROCKET|MISSILE/.test(type)?'rocket':type==='FLAME'?'fire':/LAS_SAT|ENERGY|ELECTRONIC|EMP/.test(type)?'beam':type==='A-A GUN'?'aa':'gun'
 sh.last=q.at(-1)[0];span=Math.max(span,sh.last-sh.t)
 bins[Math.min(299,Math.max(0,Math.floor(sh.t*.3/duration)))][sh.p]++
 const c=centres[Math.max(0,Math.min(centres.length-1,Math.floor(sh.t/1000)))]
 c.push([(q[0][1]+q.at(-1)[1])/256,(q[0][2]+q.at(-1)[2])/256,Math.abs(q[0][2]-q.at(-1)[2])/128])
 if(['arty','bomb'].includes(sh.kind)) (moments[sh.kind]??=[]).push(sh)
}
const framing=centres.map((c,i)=>{
 const batch=centres.slice(Math.max(0,i-2),i+3).flat()
 if(!batch.length)return [18,focus[Math.min(N-1,i*10)],0]
 let peak=0,top=[]
 for(const zone of new Set(batch.map(v=>Math.floor(v[1]/12)))){
 let group=batch.filter(v=>Math.abs(v[1]-zone*12-6)<13)
 if(group.length>peak){peak=group.length;top=group}}
 return [0,1,2].map(j=>top.reduce((n,v)=>n+v[j],0)/peak)
})
function follow6(){
 let a=framing[Math.floor(time)],b=framing[Math.floor(time)+1]||a,f=time%1;f=f*f*(3-2*f)
 let v=a.map((x,j)=>x+(b[j]-x)*f)
 tx=v[0];tz=v[1];dist=Math.max(39,(v[2]+29)/camera.aspect/.72)
}
const balls=group(new T.SphereGeometry(1,8,6),flat,4800),rays=group(cyl,flat,16000),waves=group(new T.RingGeometry(.9,1,36).rotateX(-Math.PI/2),new T.MeshBasicMaterial({side:T.DoubleSide,transparent:true,opacity:.68,depthWrite:false}),1000)
const smoke=group(new T.SphereGeometry(1,7,5),new T.MeshBasicMaterial({transparent:true,opacity:.23,depthWrite:false}),2500)
const up=new T.Vector3(0,1,0),axis=new T.Vector3()
function beam6(a,b,w,c){
 axis.subVectors(b,a);let h=axis.length();if(h<.001||rays.count>=16000)return
 obj.position.lerpVectors(a,b,.5);obj.scale.set(w,h,w);obj.quaternion.setFromUnitVectors(up,axis.normalize());obj.updateMatrix()
 rays.setMatrixAt(rays.count,obj.matrix);rays.setColorAt(rays.count++,col.set(c))
}
function ball(v,r,c,m=balls){if(m.count<m.instanceMatrix.count)add(m,c,v.x,v.y,v.z,r,r,r)}
const world=v=>new T.Vector3(v[1]/128,(v[3]-256)/128+.035,v[2]/128)
function point(sh,t){
 let q=sh.path,i=upper(q,t,0)
 if(!i)return world(q[0]);if(i===q.length)return world(q.at(-1))
 let a=q[i-1],b=q[i];return world(a).lerp(world(b),(t-a[0])/(b[0]-a[0]))
}

const flashMap=new T.TextureLoader().load('/bot/v5/replay6/fx20.png',()=>dirty=true)
flashMap.colorSpace=T.SRGBColorSpace
const flashes=Array.from({length:16},(_,i)=>{
 let g=new T.PlaneGeometry(1,1),uv=g.attributes.uv
 for(let j=0;j<4;j++)uv.setXY(j,((i%4)*64+1+uv.getX(j)*62)/256,1-(Math.floor(i/4)*50+1+(1-uv.getY(j))*48)/256)
 return group(g,new T.MeshBasicMaterial({map:flashMap,blending:T.AdditiveBlending,transparent:true,depthWrite:false}),256)
})
function flash(v,f,r){
 const m=flashes[Math.min(15,Math.floor(f*16))]
 if(m.count>=256)return
 obj.position.copy(v);obj.position.y+=r*.29;obj.scale.set(r,r*.88,1);obj.quaternion.copy(camera.quaternion);obj.updateMatrix();m.setMatrixAt(m.count++,obj.matrix)
}
let lastFireTime=0
function renderFire(){
 for(const m of flashes)m.count=0
 const elapsed=time*1000-lastFireTime,windowMs=elapsed>0&&elapsed<1950&&playing?elapsed:0
 lastFireTime=time*1000
 const ms=time*1000;let arty=0,bombs=0,impacts=0
 for(let j=upper(shells,ms-span-1900,'t');j<shells.length&&shells[j].t<=ms;j++){
 const sh=shells[j],age=ms-sh.t,after=ms-sh.last,k=sh.kind,bomb=k==='bomb',art=k==='arty',big=bomb||art,hot=bomb||/Incendiary|Plasma|INC/.test(sh.w),life=hot?1750:art?920:k==='rocket'?590:240
 if(after>life&&age>windowMs)continue
 const start=world(sh.path[0]),end=world(sh.path.at(-1)),color=k==='beam'?(sh.p?0xff5573:0x64ffff):k==='aa'?0x78eaff:hot?0xff791d:0xffce54
 if(age<150&&!bomb)ball(start,(art?.4:.19)*(1-age/160),0xffeeae)
 if(after<0||age<110||age<windowMs){
 if(art)arty++;if(bomb)bombs++
 const atMs=Math.min(ms,sh.last);let tip=point(sh,atMs),tail=Math.max(sh.t,atMs-(art?1250:bomb?650:k==='rocket'?340:95))
 if(k==='beam'){beam6(start,tip,.11,color);beam6(start,tip,.045,0xffffff)}
 else{
 let prev=tip,steps=big?18:3
 for(let i=1;i<=steps;i++){
 let f=i/steps,v=point(sh,atMs+(tail-atMs)*f)
 beam6(prev,v,(big?.145:k==='fire'?.24:.077)*(1.05-f),i<4?0xfff5bc:color)
 if(k==='fire')ball(v,.15+f*.21,color,smoke)
 if((big||k==='rocket')&&i%3===0)ball(v,.07+.09*f,0xffdba9,smoke)
 prev=v
 }
 ball(tip,bomb?.15:art?.17:.078,bomb?0x392b24:0xffffc1)
 }
 }
 if(after>=0&&after<=life&&sh.end!=null){
 impacts++
 const f=after/life,r=(big?1.05:k==='rocket'?.6:.27)*(1-f)
 flash(end,f,big?1.85:k==='rocket'?1.38:k==='fire'?1:.62)
 if(big&&f<.38)ball(end,.16+f*2,0xffbe54,waves)
 }
 }
 view.dataset.effects=[arty,bombs,impacts].join(',')
}
function spotlight(key,preview=false){
 const list=moments[key];if(!list)return
 let peak=0,first=0
 for(let i=0,j=0;i<list.length;i++){while(list[i].t-list[j].t>230)j++;if(i-j+1>peak){peak=i-j+1;first=j}}
 const sh=list[first],bomb=key!=='arty',q=sh.path
 cancelMove();mode='free';showTech(false);selected=-1
 angle=-Math.PI/2;pitch=bomb?.55:.49
 tx=(q[0][1]+q.at(-1)[1])/256;tz=(q[0][2]+q.at(-1)[2])/256
 dist=bomb?16:Math.max(44,Math.abs(q[0][2]-q.at(-1)[2])/128*1.6/camera.aspect)
 if(id==='91'){if(bomb)angle=Math.PI/2;tx=bomb?13:25;tz=bomb?8.5:81;pitch=bomb?.63:.67;dist=bomb?Math.max(14,18/camera.aspect):Math.max(40,81/camera.aspect)}
 $('speed').selectedIndex=bomb?0:1
 seek(id==='91'?(bomb?(preview?2831.37:2829.98):(preview?1863.38:1860.5)):Math.max(0,sh.t/1000-.85))
 if(key==='plasma'){tx=13;tz=11;angle=-1.98;pitch=.48;dist=Math.max(13,18/camera.aspect);seek(preview?3062.6:3060.5)}
 highlight6(time+(bomb?1.6:2.2),bomb?'strike':'shell');playing=!preview
}
if(id==='91'&&moments.bomb)moments.plasma=moments.bomb.filter(v=>v.w.includes('Plasmite'))
for(const [key,name] of [['arty','Artillery'],['bomb','VTOL strike'],['plasma','Plasmite']])if(moments[key]){
 const b=document.createElement('button');b.id=key;b.textContent=name;b.onclick=()=>spotlight(key);$('cinema').before(b)
}
$('gameid').textContent=(extra?'4D  /  V7':'4D  /  LEGACY')+'  /  '+id
if(extra&&doors)$('hint').textContent='Earlier capture · Gate movement estimated from nearby units'
if(!extra)$('hint').textContent='Legacy replay - approximate shots and altitude'
if(!stats)$('hint').textContent='Match statistics unavailable'


const impacts=shells.filter(s=>s.end!=null&&(s.kind==='arty'||s.kind==='bomb')).sort((a,b)=>a.end-b.end)
let reel=args.has('demo')&&id==='91',segment=-1
function advanceDemo(){
 if(!reel)return
 if(segment<0||time>=[1865.9,2833.45,3064.3][segment]){
 segment=(segment+1)%3
 spotlight(['arty','bomb','plasma'][segment])
 $('speed').selectedIndex=0
 }
}
for(const ev of ['pointerdown','wheel','keydown'])window.addEventListener(ev,()=>{reel=false},{capture:true,passive:true})

const bound6=(v,l,h)=>Math.max(l,Math.min(h,v))
const plan=[], ticks=roster.length, events=Array.from({length:ticks},()=>[])
const limit6=(t)=>bound6(Math.round(t),0,ticks-1)
const mix6=(a,b,u)=>a+(b-a)*u
// Each observation pairs the firing position with its recorded end point.
for(const s of shells){
 const a=s.path[0],b=s.path.at(-1),t=s.t/1000,land=s.last/1000
 const x=b[1]/128,z=b[2]/128,sx=a[1]/128,sz=a[2]/128
 const type=s.kind==='bomb'?'strike':s.kind==='arty'?'shell':'ground'
 const building=meta[ids.get(s.target)]?.[1]
 const w=(building?2:1)*(type==='strike'?5:type==='shell'?1.6:1)
 for(let j=Math.max(0,Math.floor(t)-(type==="strike"?6:3));j<=Math.min(ticks-1,Math.ceil(land)+3);j++){
 const d=Math.max(0,t-j,j-land)
 events[j].push({x,z,sx,sz,w:w*Math.exp(-d*(type==="strike"&&j<t?.37:.8)),type,t,land,id:s.src,building})
 }
}
for(const [k,j,x,z] of losses){
 const m=meta[j];if(dismantled.has(m[5]))continue
 const t=k/10; if(!events[limit6(t)].some(e=>e.id!=null&&Math.abs(t-e.land)<2.8&&Math.hypot(e.x-x,e.z-z)<5))continue; const base=m[1],w=base?14:3
 for(let i=Math.max(0,Math.floor(t)-2);i<=Math.min(ticks-1,Math.ceil(t)+3);i++){
 events[i].push({x,z,sx:x,sz:z,w:w*Math.exp(-Math.abs(t-i)*.72),type:base?'breach':'loss',t,land:t,building:base})
 }
}
// During lulls follow actual moving groups. Give the leading ranks priority
// over replacements still leaving their factories.
const px=new Float32Array(meta.length),pz=px.slice(),seen6=new Int32Array(meta.length).fill(-1)
let front=null,lastFight=-100,lastChange=-100
for(let i=0;i<ticks;i++){
 const row=roster[i],groups=new Map(),air=new Map()
 for(let k=0;k<row.length;k+=3){
 const j=row[k],m=meta[j],p=m[0],x=row[k+1]/128,z=row[k+2]/128
 const forward=seen6[j]===i-1?(z-pz[j])*(p?-1:1):0
 const speed=seen6[j]===i-1?Math.hypot(z-pz[j],x-px[j]):0
 px[j]=x;pz[j]=z;seen6[j]=i
 if(m[7]==='V-Tol'){air.set(m[5],[x,z]);continue}
 const armed=m[2]&&m[2]!=='none'
 const score=armed?1+Math.min(3,speed)*.45+Math.max(0,Math.min(3,forward))*3:.1
 for(const shift of [0,6]){
 const key=p*100+shift*5+Math.floor((z+shift)/12)
 let g=groups.get(key)
 if(!g){g={x:0,z:0,w:0,n:0,move:0};groups.set(key,g)}
 g.x+=x*score;g.z+=z*score;g.w+=score;g.n++;g.move+=Math.max(0,forward)
 }
 }
 let best=-1,group
 for(const g of groups.values()){
 g.x/=g.w;g.z/=g.w
 const v=g.w*(front&&Math.abs(g.z-front.z)<14?1.6:1)
 if(v>best){group=g;best=v}
 }
 const list=events[i],scores=new Float32Array(32)
 for(const e of list){
 const b=Math.round(e.z/5)
 for(let k=Math.max(0,b-3);k<=Math.min(31,b+3);k++)scores[k]+=(e.type==="strike"&&air.has(e.id)&&e.t>i?4:1)*e.w*(1-Math.abs(k-b)*.24)
 }
 let win=0,anchor=0
 for(let k=0;k<scores.length;k++){
 const near=front&&Math.abs(k*5-front.z)<16
 const score=scores[k]*(near?(i-lastChange<8?3.8:1.8):1)
 if(score>win){win=score;anchor=k*5}
 }
 let shot
 if(win>=.55&&list.some(e=>Math.abs(e.z-anchor)<=18)){
 const zone=list.filter(e=>Math.abs(e.z-anchor)<=18)
 let x=0,z=0,w=0,extent=0,art=0,bomb=0,breach=0,flight=0,fx=0,fz=0
 for(const e of zone){
 const u=e.type==='shell'?bound6(.26+.55*(i-e.t)/Math.max(2,e.land-e.t),.26,.81):.55
 x+=e.w*mix6(e.sx,e.x,u);z+=e.w*mix6(e.sz,e.z,u);w+=e.w
 if(e.type==='shell')art+=e.w
 if(e.type==='strike'){
 bomb+=e.w
 const plane=air.get(e.id)
 if(plane&&i<=e.t){flight+=e.w;fx+=plane[0]*e.w;fz+=plane[1]*e.w}
 }
 if(e.building)breach+=e.w
 
 }
 x/=w;z/=w
 const type=bomb>w*.15?'strike':breach>w*.4?'breach':art>w*.36?'shell':'ground'
 if(type==='strike'&&flight){const lead=bound6((flight/(bomb||1))*.88,0,.88);x=mix6(x,fx/flight,lead);z=mix6(z,fz/flight,lead)}
 for(const e of zone){
 const reach=(a,b)=>Math.max(Math.abs(x-a)*2.6,Math.abs(z-b)*1.72)
 extent+=e.w*Math.max(reach(e.x,e.z),reach(e.sx,e.sz))
 }
 const r=bound6(13+extent/w, type==='strike'?26:22,53)
 shot={x,z,r,type,h:type==='strike'?2:type==='shell'?2.6:.6,weight:w}
 lastFight=i
 }else if(front&&i-lastFight<6)shot={...front}
 else if(group){
 const stay=front&&(i-lastChange<12||group.move<1)&&Math.abs(group.z-front.z)>23
 const local=stay&&[...groups.values()].filter(g=>Math.abs(g.z-front.z)<18&&g.w>best*.16).sort((a,b)=>b.w-a.w)[0]
 const g=local||group
 shot={x:g.x,z:g.z,r:g.n>35?34:27,h:.5,type:g.move>3?'advance':'formation'}
 }else shot=front||{x:18,z:14,r:32,h:.5,type:'base'}
 if(!front||Math.abs(shot.z-front.z)>19)lastChange=i
 front=shot;plan.push(shot)
}
// Ignore brief diversions if the same engagement resumes immediately.
for(let i=1;i<ticks-1;i++){
 const before=plan[i-1]
 if(Math.abs(plan[i].z-before.z)<28)continue
 for(let j=i+1;j<Math.min(i+7,ticks);j++){
 if(Math.abs(plan[j].z-before.z)>15)continue
 if(!plan.slice(i,j).some(s=>s.type==='strike'||s.weight>30)){
 for(let k=i;k<j;k++)plan[k]=before
 }
 break
 }
}
// Smooth nearby changes in both directions, cutting only between remote fronts.
const path6=plan.map((g,i)=>{
 let x=0,z=0,r=0,h=0,sum=0
 for(let j=Math.max(0,i-4);j<=Math.min(ticks-1,i+4);j++){
 const q=plan[j],d=Math.abs(q.z-g.z)
 if(d>33)continue
 const w=Math.exp(-.15*(i-j)**2)
 sum+=w;x+=q.x*w;z+=q.z*w;r+=q.r*w;h+=q.h*w
 }
 return [bound6(x/sum,6,30),h/sum,bound6(z/sum,6,144),r/sum]
})
// The preview skips quiet intervals only. Each scene runs the full replay director.
const chapters=id==='91'?[[1037,1059],[1855,1873],[2823,2844],[3054,3074],[378,400]]:[]
let height6=0,override6=null,tour=args.has('highlights')&&chapters.length>0,tourIndex=-1,clipBegin=0,clipEnd=0
function highlight6(){}
function playClip(){
 tourIndex=(tourIndex+1)%chapters.length
 ;[clipBegin,clipEnd]=chapters[tourIndex];time=clipBegin;lastFireTime=time*1000;dirty=true;if(active)cut()
}
function tourTick(){if(tour&&warmed&&savedView&&time>=clipEnd)playClip()}
function stopTour(){tour=false;canvas.style.opacity=''}
function direct6(){
 const i=limit6(Math.floor(time)),j=Math.min(i+1,ticks-1),a=path6[i],b=path6[j]
 let u=time-i,opacity=tour?bound6(Math.min(time-clipBegin,clipEnd-time)/.5,0,1):1
 if(Math.abs(a[2]-b[2])>28){opacity=Math.min(opacity,Math.abs(u-.5)*2);u=u<.5?0:1}
 const g=plan[u<.5?i:j]
 tx=mix6(a[0],b[0],u);tz=mix6(a[2],b[2],u);height6=mix6(a[1],b[1],u)
 dist=mix6(a[3],b[3],u)*Math.max(1,1.38/camera.aspect)
 pitch=.77+.075*(height6-.5);angle=-Math.PI/2
 canvas.style.opacity=!playing||opacity===1?'':String(opacity)
 view.dataset.shot=g.type
 view.dataset.pose=[tx,height6,tz,dist,pitch,angle].map(x=>x.toFixed(3)).join(',')
}




const pool=Object.values(batches).flat(),roof={}
for(const name of used){
 const vertices=pies[name][0]
 let max=0
 for(let i=1;i<vertices.length;i+=3)max=Math.max(max,vertices[i])
 roof[name]=max
}
function tank(p,x,z,hull,aim,kit,building=false,path=0,gait=0,altitude,tilt=0,banking=0,progress=1,elevation=0,state=null){
 const [shell,drive,tr,gun]=kit,scale=building?1/128:1/118
 function place(name,rot,x,y,z,index=0,lift=0){
  if(!name)return [x,y,z]
  const m=batches[name][p]
  if(m.userData.stride)m.userData.stride.setXY(m.count,path,gait)
  obj.position.set(x,y,z);obj.scale.setScalar(scale);
  obj.rotation.set(tilt+lift,rot,banking,'YXZ');obj.updateMatrix()
  m.setMatrixAt(m.count++,obj.matrix)
  return socket(name,index)
 }
 function socket(name,i){
  const [dx,dz,dy]=pies[name][3][i]||[0,0,0]
  return new T.Vector3(dx,dy,dz).applyMatrix4(obj.matrix).toArray()
 }
 const alt=altitude??(/vtl/i.test(drive||'')?1.55:.01)
 // Keep the original proportions as construction emerges from the ground.
 const floor=building&&progress<1?alt-(1-progress)*roof[shell]*scale:alt
 const anchor=place(shell,hull,x,floor,z)
 const secondary=[]
 if(!building&&state)for(let j=9;j<state.length;j+=3){
  const w=parts.guns[state[j]],idx=1+(j-9)/3
  if(w&&pies[shell][3][idx])secondary.push([socket(shell,idx),w,hull+state[j+1]*Math.PI/32768,state[j+2]*Math.PI/32768])
 }
 place(drive,hull,x,building?0:alt,z)
 place(gun,aim,...place(tr,aim,...anchor),0,elevation)
 for(const [pos,w,rot,pitch] of secondary)place(w[1],rot,...place(w[0],rot,...pos),0,pitch)
}
const terrainReady=Object.keys(groundImages).length+2*textures.size;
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
 const stride=new T.InstancedBufferAttribute(new Float32Array(1280),2);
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
function trackCamera(k,u){height6=0;if(mode==='cinema'){direct6();return}
 if(mode==='follow'&&extra)follow6();else if(mode==='follow')tz=focus[k]*(1-u)+focus[Math.min(N-1,k+1)]*u;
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
 const res=await fetch('/bot/v5/replay6/bank.json');if(!res.ok)throw Error('bank');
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
  for(let i=upper(shells,(f-1)*100,'t');i<shells.length&&shells[i].t<=f*100;i++){
 const sh=shells[i],v=world(sh.path[0])
 if(onScreen(v.x,v.z,false,v.y)&&!sh.w.includes('Plasmite'))effect(bank.guns[sh.w],v.x,v.z,.85)
}
for(let i=upper(impacts,(f-1)*100,'end');i<impacts.length&&impacts[i].end<=f*100;i++){
 const sh=impacts[i],v=world(sh.path.at(-1))
 if(onScreen(v.x,v.z,false,v.y))effect(bank.impacts[sh.w],v.x,v.z,.42)
}
const row=at(f).row,old=at(f-1)?.row;
  const alive=new Set();
  for(let j=0;j<row.length;j+=7){
   const id=row[j],m=meta[id],x=row[j+1]/128,z=row[j+2]/128;
   alive.add(id);
   if(!onScreen(x,z,m[1]))continue;
   if(!extra&&row[j+5])effect(bank.guns[m[2]],x,z,.85);
   if(f===k&&!m[1]&&/track|wheel/i.test(m[7])&&points.get(id)?.[6]>.02)moving++
  }
  if(old)for(let j=0;j<old.length;j+=7){
   let id=old[j],x=old[j+1]/128,z=old[j+2]/128;
   if(meta[id][1]&&!dismantled.has(meta[id][5])&&!alive.has(id)&&onScreen(x,z,true))effect('bldfall.ogg',x,z,.62)
  }
 }
 tread.gain.setTargetAtTime(Math.min(1,Math.sqrt(moving)/4)*Math.min(1,45/dist),ctx.currentTime,.14);lastFrame=k
}

function draw(){
let k=Math.min(N-1,Math.floor(time*10)),a=at(k)?.row,b=at(Math.min(k+1,N-1))?.row,u=k===N-1?0:time*10-k;
balls.count=rays.count=waves.count=smoke.count=0;positions(k,a,b,u);rebuildGrid();trackCamera(k,u);camera.position.set(tx+Math.sin(angle)*dist*Math.cos(pitch),height6+dist*Math.sin(pitch),tz+Math.cos(angle)*dist*Math.cos(pitch));camera.lookAt(tx,height6,tz);camera.updateMatrixWorld();clip.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));hear(k);
for(let m of pool)m.count=0;cubes.count=round.count=lights.count=0;let counts=[[0,0],[0,0]];mm.fillStyle='#182634';mm.fillRect(0,0,390,100);ring.visible=false;$('read').style.display='none';
for(let [id,[x,z,j,yaw,aim,path,gait]] of points){
const [p,s,n,initial,kind,unit,body,drive,changes]=meta[id],state=sample(id),alt=state?Math.max(.01,((s?state[6]:state[1])-256)/128):undefined,progress=s&&state&&state[5]!==1?Math.max(.04,Math.min(1,state[2]/Math.max(1,state[3]))):1,max=s?(state?.[4]||initial):(changes.filter(v=>v[0]<=k).at(-1)?.[1]||initial),c=colors[p],hp=a[j+4],t=points.get(a[j+5]-1),r=t?Math.atan2(t[0]-x,t[1]-z):Math.PI-a[j+3]*Math.PI/128;
counts[p][+s]++;mm.fillStyle=c;mm.fillRect(z*2.6,100-x*2.7,s?3:2,s?3:2);
if(!onScreen(x,z,s,alt)&&!t)continue;
let height=.55;const dark=0x111b26,metal=0x506678;
if(s){

let facing=yaw;
height=/Wall|Gate|Extractor/.test(n)?.55:1;
const key=tile(p,x,z),variants=parts.variants[n],modules=parts.modules[n],recorded=state?.length>=11
const lift=n===legacyGate?(recorded?state[8]/128:(traffic.get(key)||0)*.47):0
let kit=modelsFor[id],bottom=(alt??.01)-lift
if(variants)kit=[variants[recorded?state[10]:wallShape(key)]||kit[0],...kit.slice(1)]
if(modules&&recorded){
 const ix=state[10]
 if(ix%2===1){
  tank(p,x,z,facing,aim,[modules[ix-1],kit[1]],true,0,0,alt)
  kit=[modules[ix],null,null,null]
 }else kit=[modules[ix]||kit[0],...kit.slice(1)]
}
tank(p,x,z,facing,state?yaw+state[1]*Math.PI/32768:aim,kit,true,0,0,bottom,0,0,progress,(state?.[7]||0)*Math.PI/32768)
if(state&&(progress<1||hp<max*.75))add(lights,progress<1?0x69dfff:0xf19355,x,height+.4,z,progress<1?progress:hp/max,.04,.075)
}else{
let hull=yaw;
let targetAngle=aim;
tank(p,x,z,hull,targetAngle,modelsFor[id],false,path,gait,alt,(state?.[5]||0)*Math.PI/32768,(state?.[7]||0)*Math.PI/32768,1,(state?.[8]||0)*Math.PI/32768,state);
if(state){
 const target=points.get(ids.get(state[4])),act=state[2]
 if(target&&[2,4,5,14].includes(act))beam6(new T.Vector3(x,.4,z),new T.Vector3(target[0],.51,target[1]),.064,act===2?0x77beff:act===4?0xff9049:0x45ff9a)
 if(act===28||act===35)ball(new T.Vector3(x,.07,z),.63,act===28?0x53ffba:0x48d3ff,waves)
}
height=.32;
add(round,0x0a1219,x,.002,z,drive==='CyborgLegs'?.23:.65,.006,drive==='CyborgLegs'?.25:.87,hull);
if(hp<max*.72)add(lights,hp<max*.35?0xff4362:0xf5cb6c,x,(alt||0)+.86,z,.79*hp/max,.04,.055)
}
height+=alt||0;if(!extra&&t){let dx=t[0]-x,dz=t[1]-z,len=Math.hypot(dx,dz),f=.35+u*.53;add(lights,p?0xffb455:0xb7ffff,x+dx*f,.52,z+dz*f,.024,.024,Math.min(.47,len*.13),r);add(lights,0xffde88,x+dx*.88,.52,z+dz*.88,.13,.13,.13)}
let proj=new T.Vector3(x,height,z).project(camera);hit.push([proj.x,proj.y,id]);
if(id===selected){ring.visible=true;ring.position.set(x,(alt||0)+.07,z);ring.scale.setScalar(s?Math.max(initial,kind):1);
$('read').style.display='block';
let title=n==='none'?(role[kind]||'Support unit'):names[n]||n;
let detail=s?'Structure':drive==='CyborgLegs'?names[body]:names[body]+'  •  '+names[drive];
if(state)detail+=' / '+(s?(progress<1?Math.floor(progress*100)+'% built':'Built'):(action[state[2]]||'Standing by'))
let ratio=Math.round(hp/max*100);
$('read').innerHTML='<em class="p'+p+'">'+(p?esc(rival)+'  /  SOUTH':'RBOT  /  NORTH')+'</em><strong>'+esc(title)+'</strong><small>'+esc(detail)+'</small>'+(s&&!state?'':'<progress class="p'+p+'" max="100" value="'+ratio+'"></progress>')+'<small>' + hp+(s&&!state?'':' / '+max)+' HP <span>'+(s&&!state?'':ratio+'%')+'</span></small><small>'+(s?"Structure":"Unit")+" #"+unit+'</small>'}
}
renderFire();footprint();
for(let m of [...flashes,balls,rays,smoke,waves,cubes,round,lights,...pool]){
 m.visible=m.count>0;if(!m.visible)continue;
 for(let attr of [m.userData.stride,m.instanceMatrix,m.instanceColor])if(attr){if(attr.clearUpdateRanges){attr.clearUpdateRanges();attr.addUpdateRange(0,m.count*attr.itemSize)}attr.needsUpdate=true}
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
$('follow').onclick=reset;$('reset').onclick=()=>{reset();mode='free';tx=18.5;tz=75;selected=-1};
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
const touches=new Map()
let pinch
canvas.addEventListener('dblclick',()=>{if(selected>=0){mode='unit';dirty=true}})
canvas.addEventListener('pointerdown',e=>{if(e.pointerType==='touch'){touches.set(e.pointerId,[e.clientX,e.clientY]);if(touches.size===2){let [a,b]=touches.values();pinch=[Math.hypot(a[0]-b[0],a[1]-b[1]),dist];drag=null}}})
for(let ev of ['pointercancel','pointerup','lostpointercapture'])canvas.addEventListener(ev,e=>touches.delete(e.pointerId))
canvas.onpointermove=e=>{
 if(touches.has(e.pointerId)){touches.set(e.pointerId,[e.clientX,e.clientY]);if(touches.size===2){let [a,b]=touches.values();mode='free';dist=clamp(pinch[1]*pinch[0]/Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1])),6,200);dirty=true;return}}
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
 e.preventDefault();moving=null;if(mode==='follow')mode='free';if(mode==='wide')mode='free';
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
function onScreen(x,z,s,alt=0){
 sphere.center.set(x,alt+.55,z);sphere.radius=s?2.6:1.45;return clip.intersectsSphere(sphere)
}
function label(id,value){let el=$(id);if(el.textContent!==value)el.textContent=value}
let scrubbing=false;function scrub(e){let b=$('rail').getBoundingClientRect();seek((e.clientX-b.left)/b.width*duration)}
$('rail').onpointerdown=e=>{e.currentTarget.setPointerCapture(e.pointerId);scrubbing=true;scrub(e)};$('rail').onpointermove=e=>{if(scrubbing)scrub(e)};$('rail').onlostpointercapture=()=>scrubbing=false;
canvas.onpointerup=e=>{if(drag&&drag[6]&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){let b=canvas.getBoundingClientRect(),best=26;selected=-1;for(let [x,y,id] of hit){let d=Math.hypot((x+1)*b.width/2-e.clientX+b.left,(1-y)*b.height/2-e.clientY+b.top);if(d<best){best=d;selected=id}}if(selected>=0)showTech(false);dirty=true}drag=null};
window.onkeydown=e=>{if(savedView&&e.key.startsWith('Arrow'))stopTour();if(e.target===$('audioBtn'))return;if(e.target.tagName==='SELECT')return;if(e.code==='Space'){e.preventDefault();$('play').click()}if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();seek(time+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?10:.5))}if(e.key==='Escape'){selected=-1;dirty=true}};
let lastTick=performance.now();function tick(now){if(!warmed&&loaded===terrainReady)warm();glide(Math.min(.06,(now-lastTick)/1000));if(playing&&loaded===terrainReady)seek(time+Math.min(now-lastTick,120)/1000*parseFloat($('speed').value));advanceDemo();tourTick();lastTick=now;soundState();if(dirty)draw();requestAnimationFrame(tick)}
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
 el.innerHTML='<span title="Build power of surviving armed units, engine build cost in V6, estimated in legacy">Army <b id="army'+p+'"></b> power</span><span>Kills <b id="kills'+p+'"></b> <small id="asof'+p+'"></small></span>';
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
  savedView={speed:$('speed').selectedIndex,mode,dist,angle,pitch,tx,tz,selected,shown,playing,lastPitch,lastAngle,lastDist};
  mixer(false);cinemaBtn.blur();showTech(false);selected=-1;mode='follow';
  document.body.classList.add('film');resize();reset();
  if(time>=duration)seek(0);
  reel=false;mode='cinema';playing=true
 if(tour&&chapters.length){playClip()}
 else{tour=false} revealExit()
 dirty=true;
 }else{
  stopTour();override6=null;$('speed').selectedIndex=savedView.speed;clearTimeout(hideTimer);exitBtn.hidden=true;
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
 warmed=true;dirty=true;view.dataset.ready="1"
}
window.onresize=resize;resize();showTech(false);reset();time=0;playing=true;if(args.has('scene'))spotlight(args.get('scene'),args.has('still'));if(args.has('start'))seek(Number(args.get('start'))||0);if(args.has('cinema'))cinemaToggle();draw();if(readPrefs().enabled===true)toggleSound(true);$('err').style.display='none';requestAnimationFrame(tick)

}
start().catch(e=>{console.error(e);$('err').style.display='block';$('err').innerHTML='Replay unavailable. <a href="/bot">Return to matches</a>'})
