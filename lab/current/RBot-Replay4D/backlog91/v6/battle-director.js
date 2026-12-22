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



