const fs=require('fs');process.chdir(__dirname)
const read=f=>fs.readFileSync(f,'utf8')
let s=read('../audio1/watch4.js')
function sub(a,b){if(!s.includes(a))throw Error(a);s=s.replace(a,()=>b)}
sub('techNames,catalog]','techNames,catalog,extra,defs]')
sub("json('v5/six/catalog.json')","json('v5/six/catalog.json'),get('archive/'+id+'.v6').then(r=>r.arrayBuffer()).then(b=>b.byteLength===4?null:JSON.parse(new TextDecoder().decode(fflate.gunzipSync(new Uint8Array(b))))),json('defs.json')")
sub('const pool=',read('effects.js')+read('demo.js')+'\nconst pool=')
sub('path=0,gait=0)','path=0,gait=0,altitude,tilt=0,banking=0,progress=1)')
sub('obj.scale.setScalar(scale);obj.rotation.set(0,rot,0)','obj.scale.set(scale,scale*progress,scale);obj.rotation.set(tilt,rot,banking,"YXZ")')
sub("let alt=/vtl/i.test(drive||'')?1.55:.01","let alt=altitude??(/vtl/i.test(drive||'')?1.55:.01)")
sub("if(mode==='follow')tz=", "if(mode==='follow'&&extra)follow6();else if(mode==='follow')tz=")
sub('positions(k,a,b,u);','balls.count=rays.count=waves.count=smoke.count=0;positions(k,a,b,u);')
sub('max=s?initial:', 'state=sample(id),alt=state?Math.max(.01,((s?state[6]:state[1])-256)/128):undefined,progress=s&&state&&state[5]!==1?Math.max(.04,Math.min(1,state[2]/Math.max(1,state[3]))):1,max=s?(state?.[4]||initial):')
sub('if(!onScreen(x,z,s)&&!t)','if(!onScreen(x,z,s,alt)&&!t)')
sub('function onScreen(x,z,s){','function onScreen(x,z,s,alt=0){')
sub('sphere.center.set(x,.55,z)','sphere.center.set(x,alt+.55,z)')
sub('tank(p,x,z,facing,aim,kits[n],true)',`tank(p,x,z,facing,state?yaw+state[1]*Math.PI/32768:aim,kits[n],true,0,0,alt,0,0,progress)
if(state&&(progress<1||hp<max*.75))add(lights,progress<1?0x69dfff:0xf19355,x,height+.4,z,progress<1?progress:hp/max,.04,.075)`)
sub('kits[body+drive+n],false,path,gait);',`(n==='none'&&kits[body+drive+'role'+kind])||kits[body+drive+n],false,path,gait,alt,(state?.[5]||0)*Math.PI/32768,(state?.[7]||0)*Math.PI/32768);
if(state){
 const target=points.get(ids.get(state[4])),act=state[2]
 if(target&&[2,4,5,14].includes(act))beam6(new T.Vector3(x,.4,z),new T.Vector3(target[0],.51,target[1]),.064,act===2?0x77beff:act===4?0xff9049:0x45ff9a)
 if(act===28||act===35)ball(new T.Vector3(x,.07,z),.63,act===28?0x53ffba:0x48d3ff,waves)
}`)
sub('x,.86,z','x,(alt||0)+.86,z')
sub('if(t){let dx=', 'height+=alt||0;if(!extra&&t){let dx=')
sub('ring.position.set(x,.07,z);ring.scale.setScalar(s?Math.max(max,kind):1)','ring.position.set(x,(alt||0)+.07,z);ring.scale.setScalar(s?Math.max(initial,kind):1)')
sub("kind===3?'Construction Truck':'Cyborg Engineer'","role[kind]||'Support unit'")
sub("let ratio=Math.round(hp/max*100);",`if(state)detail+=' / '+(s?(progress<1?Math.floor(progress*100)+'% built':'Built'):(action[state[2]]||'Standing by'))
let ratio=Math.round(hp/max*100);`)
s=s.replaceAll("(s?'':","(s&&!state?'':")
sub('footprint();\nfor(let m of [cubes','renderFire();footprint();\nfor(let m of [...flashes,balls,rays,smoke,waves,cubes')
sub('if(attr.updateRange)attr.updateRange.count=m.count*attr.itemSize;', 'if(attr.clearUpdateRanges){attr.clearUpdateRanges();attr.addUpdateRange(0,m.count*attr.itemSize)}')
sub('if(row[j+5])effect','if(!extra&&row[j+5])effect')
sub('if(meta[id][1]&&!alive','if(meta[id][1]&&!dismantled.has(meta[id][5])&&!alive')
sub('const row=at(f).row,old=',`for(let i=upper(shells,(f-1)*100,'t');i<shells.length&&shells[i].t<=f*100;i++){
 const sh=shells[i],v=world(sh.path[0])
 if(onScreen(v.x,v.z,false,v.y)&&!sh.w.includes('Plasmite'))effect(bank.guns[sh.w],v.x,v.z,.85)
}
for(let i=upper(impacts,(f-1)*100,'end');i<impacts.length&&impacts[i].end<=f*100;i++){
 const sh=impacts[i],v=world(sh.path.at(-1))
 if(onScreen(v.x,v.z,false,v.y))effect(bank.impacts[sh.w],v.x,v.z,.42)
}
const row=at(f).row,old=`)
sub("using body, propulsion and weapon costs","engine build cost in V6, estimated in legacy")
sub("$('follow').onclick=$('reset').onclick=reset;",`$('follow').onclick=reset;$('reset').onclick=()=>{reset();mode='free';tx=18.5;tz=75;selected=-1};`)
sub('canvas.onpointermove=e=>{',`const touches=new Map()
let pinch
canvas.addEventListener('dblclick',()=>{if(selected>=0){mode='unit';dirty=true}})
canvas.addEventListener('pointerdown',e=>{if(e.pointerType==='touch'){touches.set(e.pointerId,[e.clientX,e.clientY]);if(touches.size===2){let [a,b]=touches.values();pinch=[Math.hypot(a[0]-b[0],a[1]-b[1]),dist];drag=null}}})
for(let ev of ['pointercancel','pointerup','lostpointercapture'])canvas.addEventListener(ev,e=>touches.delete(e.pointerId))
canvas.onpointermove=e=>{
 if(touches.has(e.pointerId)){touches.set(e.pointerId,[e.clientX,e.clientY]);if(touches.size===2){let [a,b]=touches.values();mode='free';dist=clamp(pinch[1]*pinch[0]/Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1])),6,200);dirty=true;return}}`)
sub("e.preventDefault();moving=null;if(mode==='wide')","e.preventDefault();moving=null;if(mode==='follow')mode='free';if(mode==='wide')")
sub('lastTick=now;soundState()', 'advanceDemo();lastTick=now;soundState()')
sub('time=0;playing=true;draw();',`time=0;playing=true;if(args.has('scene'))spotlight(args.get('scene'),args.has('still'));draw();`)
sub('warmed=true;dirty=true','warmed=true;dirty=true;view.dataset.ready="1"')
sub("playing=true;revealExit();","if(moments[args.get('scene')]&&savedView.mode==='free'){({mode,dist,angle,pitch,tx,tz}=savedView)}playing=true;revealExit();")
fs.writeFileSync('watch.js',s)
fs.writeFileSync('watch.html',read('../watch-sound.html').replace('/assets/favicon.png','data:,').replace('<header>','<link rel="stylesheet" href="/bot/style.css"><header>').replace('Click a unit to inspect','Click to inspect &middot; Double-click to follow'))


