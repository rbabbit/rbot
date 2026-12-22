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
 const j=ids.get(key);if(j!=null)(s[j]??=[]).push([t,...v.slice(3).map(Number)])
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
 for(const a of document.querySelectorAll('.getReplay')){
 a.href='/bot/archive/'+id+'.zip';a.download='RBot-'+id+'.zip';a.title='Original Warzone 2100 replay ZIP'
 a.hidden=!index[date].bytes
}
const game=results.find(g=>g.date==date),rival=game?.opponent||'Opponent';
 $('rival').textContent=rival;$('gameid').textContent='4D REPLAY  /  '+id;document.title='RBot vs '+rival+' · 4D';
 const [{meta,frames,at,bins,focus,extra},assets,stats,techNames,catalog,defs]=await Promise.all([
 get('archive/'+id+'.r4').then(r=>r.arrayBuffer()).then(readReplay),json('v5/replay6/models.json'),
 json('archive/'+id+'.json.gz').catch(()=>null),json('archive/tech.json').catch(()=>({})),json('v5/six/catalog.json'),json('v5/replay6/defs.json')]);
 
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
 for(const k of meta[j][1]?[1]:[1,5,7])v[k]+=(((next[k]-v[k]+32768)&65535)-32768)*f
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

const flashMap=new T.TextureLoader().load('data:image/png;base64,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',()=>dirty=true)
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
 playing=!preview
}
if(id==='91'&&moments.bomb)moments.plasma=moments.bomb.filter(v=>v.w.includes('Plasmite'))
for(const [key,name] of [['arty','Artillery'],['bomb','VTOL strike'],['plasma','Plasmite']])if(moments[key]){
 const b=document.createElement('button');b.id=key;b.textContent=name;b.onclick=()=>spotlight(key);$('cinema').before(b)
}
$('gameid').textContent=(extra?'4D  /  V6':'4D  /  LEGACY')+'  /  '+id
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

const pool=Object.values(batches).flat();
function tank(p,x,z,hull,aim,kit,building=false,path=0,gait=0,altitude,tilt=0,banking=0,progress=1){
 if(!kit){add(cubes,colors[p],x,.29,z,.74,.56,.9,hull);return}let [shell,drive,tr,gun]=kit,scale=building?1/128:1/118;
 function place(name,rot,x,y,z){
 if(!name)return [x,y,z];
 let m=batches[name][p];if(m.userData.stride)m.userData.stride.setXY(m.count,path,gait);
 obj.position.set(x,y,z);obj.scale.set(scale,scale*progress,scale);obj.rotation.set(tilt,rot,banking,"YXZ");obj.updateMatrix();m.setMatrixAt(m.count++,obj.matrix);
 let [dx,dz,dy]=pies[name][3][0]||[0,0,0];
 return [x+scale*(dx*Math.cos(rot)+dz*Math.sin(rot)),y+scale*dy,z+scale*(dz*Math.cos(rot)-dx*Math.sin(rot))]
 }
 let alt=altitude??(/vtl/i.test(drive||'')?1.55:.01);let anchor=place(shell,hull,x,alt,z);place(drive,hull,x,building?0:alt,z);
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
balls.count=rays.count=waves.count=smoke.count=0;positions(k,a,b,u);trackCamera(k,u);camera.position.set(tx+Math.sin(angle)*dist*Math.cos(pitch),dist*Math.sin(pitch),tz+Math.cos(angle)*dist*Math.cos(pitch));camera.lookAt(tx,0,tz);camera.updateMatrixWorld();clip.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));hear(k);
for(let m of pool)m.count=0;cubes.count=round.count=lights.count=0;let counts=[[0,0],[0,0]];mm.fillStyle='#182634';mm.fillRect(0,0,390,100);ring.visible=false;$('read').style.display='none';
for(let [id,[x,z,j,yaw,aim,path,gait]] of points){
const [p,s,n,initial,kind,unit,body,drive,changes]=meta[id],state=sample(id),alt=state?Math.max(.01,((s?state[6]:state[1])-256)/128):undefined,progress=s&&state&&state[5]!==1?Math.max(.04,Math.min(1,state[2]/Math.max(1,state[3]))):1,max=s?(state?.[4]||initial):(changes.filter(v=>v[0]<=k).at(-1)?.[1]||initial),c=colors[p],hp=a[j+4],t=points.get(a[j+5]-1),r=t?Math.atan2(t[0]-x,t[1]-z):Math.PI-a[j+3]*Math.PI/128;
counts[p][+s]++;mm.fillStyle=c;mm.fillRect(z*2.6,100-x*2.7,s?3:2,s?3:2);
if(!onScreen(x,z,s,alt)&&!t)continue;
let height=.55;const dark=0x111b26,metal=0x506678;
if(s){

let facing=yaw;
height=/Wall|Gate|Extractor/.test(n)?.55:1;
tank(p,x,z,facing,state?yaw+state[1]*Math.PI/32768:aim,kits[n],true,0,0,alt,0,0,progress)
if(state&&(progress<1||hp<max*.75))add(lights,progress<1?0x69dfff:0xf19355,x,height+.4,z,progress<1?progress:hp/max,.04,.075)
}else{
let hull=yaw;
let targetAngle=aim;
tank(p,x,z,hull,targetAngle,(n==='none'&&kits[body+drive+'role'+kind])||kits[body+drive+n],false,path,gait,alt,(state?.[5]||0)*Math.PI/32768,(state?.[7]||0)*Math.PI/32768);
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
window.onkeydown=e=>{if(e.target===$('audioBtn'))return;if(e.target.tagName==='SELECT')return;if(e.code==='Space'){e.preventDefault();$('play').click()}if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();seek(time+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?10:.5))}if(e.key==='Escape'){selected=-1;dirty=true}};
let lastTick=performance.now();function tick(now){if(!warmed&&loaded===terrainReady)warm();glide(Math.min(.06,(now-lastTick)/1000));if(playing&&loaded===terrainReady)seek(time+Math.min(now-lastTick,120)/1000*parseFloat($('speed').value));advanceDemo();lastTick=now;soundState();if(dirty)draw();requestAnimationFrame(tick)}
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
  savedView={mode,dist,angle,pitch,tx,tz,selected,shown,playing,lastPitch,lastAngle,lastDist};
  mixer(false);cinemaBtn.blur();showTech(false);selected=-1;mode='follow';
  document.body.classList.add('film');resize();reset();
  if(time>=duration)seek(0);
  if(moments[args.get('scene')]&&savedView.mode==='free'){({mode,dist,angle,pitch,tx,tz}=savedView)}playing=true;revealExit();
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
 warmed=true;dirty=true;view.dataset.ready="1"
}
window.onresize=resize;resize();showTech(false);reset();time=0;playing=true;if(args.has('scene'))spotlight(args.get('scene'),args.has('still'));draw();if(readPrefs().enabled===true)toggleSound(true);$('err').style.display='none';requestAnimationFrame(tick)

}
start().catch(e=>{console.error(e);$('err').style.display='block';$('err').innerHTML='Replay unavailable. <a href="/bot">Return to matches</a>'})
