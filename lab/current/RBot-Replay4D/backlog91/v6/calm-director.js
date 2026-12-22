// The shot list is computed once from replay events. Poses are functions of
// replay time, so scrubbing and pausing don't introduce drift.
const ease6=x=>{x=Math.max(0,Math.min(1,x));return x*x*x*(10+x*(-15+6*x))}
const mix6=(a,b,u)=>a+(b-a)*u
const shotType=s=>s.kind==='bomb'?'strike':s.kind==='arty'&&s.last-s.t>700?'shell':/VTOL/.test(s.w)?'air':'ground'
const lanes=new Map()
for(const sh of shells){
 const type=shotType(sh),a=sh.path[0],b=sh.path.at(-1)
 const at=(sh.t+sh.last)/2000,x=(a[1]+b[1])/256,z=(a[2]+b[2])/256
 const key=[type,Math.round(at/1.6),Math.floor(z/13),Math.floor(x/15)].join('/')
 let lane=lanes.get(key)
 if(!lane){lane={type,at,x,z,items:[],weight:0};lanes.set(key,lane)}
 let n=lane.items.push(sh)
 lane.x+=(x-lane.x)/n;lane.z+=(z-lane.z)/n;lane.at+=(at-lane.at)/n
 lane.weight+=type==='ground'&&/^Cannon/.test(sh.w)&&!meta[ids.get(sh.src)]?.[1]?2:1
}
const shots6=[...lanes.values()].sort((a,b)=>a.at-b.at)
for(const g of shots6){
 let best=Infinity
 for(const s of g.items){
 const a=s.path[0],b=s.path.at(-1)
 const score=Math.hypot((a[1]+b[1])/256-g.x,(a[2]+b[2])/256-g.z)-Math.min(1,(s.last-s.t)/1300)
 if(score<best){best=score;g.sh=s}
 }
 g.idx=ids.get(g.sh.src)
 if(g.type==='shell'||g.type==='strike')g.at=(g.sh.t+g.sh.last)/2000
}
shots6.sort((a,b)=>a.at-b.at)
const plan=[]
for(let c=3;c<duration+5;c+=15){
 const prev=plan.at(-1),i=plan.length
 let best=-1,pick
 for(let j=upper(shots6,c-7,'at');j<shots6.length&&shots6[j].at<c+7;j++){
 const g=shots6[j]
 let score=Math.log2(1+g.weight)+({strike:7,shell:3,air:2,ground:0})[g.type]-.22*Math.abs(c-g.at)
 if(prev&&prev.type===g.type)score-=1.4
 if(prev&&Math.abs(prev.z-g.z)>21&&g.items.length>=4)score-=1.5
 if(score>best&&(!prev||g.at-prev.at>=11)){pick=g;best=score}
 }
 if(!pick){
 const recent=shots6[upper(shots6,c,'at')-1]
 const base=[14,20,37,53,73,92,114,132,135,119,100,82,65,48,31,18][i%16]
 pick={type:'survey',at:Math.max(c,(prev?.at??-10)+6.3),x:18,z:recent&&c-recent.at<24?recent.z:base}
 }
 const wide=pick.type==='survey'?pick.z>60&&pick.z<90:i%5===4&&pick.type!=='strike'
 plan.push({...pick,wide,i})
}
let height6=0,override6=null
const preview6=args.has('cinema')&&args.has('highlights')&&id==='91'
let tour=preview6,tourIndex=-1,clipBegin=0,clipEnd=0
function closest6(t,type){
 let choice,score=-Infinity
 for(const g of shots6){
 if(g.type!==type||Math.abs(g.at-t)>3.2)continue
 const rank=Math.log2(g.items.length+1)-Math.abs(g.at-t)*1.6
 if(rank>score){score=rank;choice=g}
 }
 return choice
}
const chapters=[[1863,'shell'],[2831.6,'strike'],[1044,'ground'],[1049,'ground',true],[3062.5,'strike']].map(([at,type,wide],i)=>{
 const g=closest6(at,type);return g?{...g,wide,i}:null
}).filter(Boolean)
function highlight6(t,type){
 const g=closest6(t,type)
 if(g)override6={...g,i:1}
}
function playClip(){
 tourIndex=(tourIndex+1)%chapters.length
 const g=chapters[tourIndex];override6=g
 clipBegin=g.at-(g.type==='shell'?4.4:4.2);clipEnd=g.at+(g.type==='shell'?4.4:4.2)
 time=clipBegin;lastFireTime=time*1000;dirty=true
 if(active)cut()
}
function tourTick(){
 if(!tour||!warmed||!savedView)return
 if(time>=clipEnd)playClip()
 canvas.style.opacity=String(ease6(Math.min(time-clipBegin,clipEnd-time)/.55))
}
function stopTour(){
 tour=false;canvas.style.opacity=''
}
function subjectPose(g){
 const drift=Math.tanh((time-g.at)/6), aspect=Math.max(1,1.36/camera.aspect)
 let x=g.x,z=g.z,h=.6,r=25,tilt=.73
 if(g.wide){
 x=18+(x-18)*.32;z=clamp(z,17,133);r=Math.max(49,65/camera.aspect);tilt=.99
 }else if(g.type==='shell'){
 const a=world(g.sh.path[0]),b=world(g.sh.path.at(-1))
 const w=.5+.065*drift
 x=mix6(a.x,b.x,w);z=mix6(a.z,b.z,w);h=2.7
 r=Math.max(34,1.75*Math.abs(a.z-b.z)/camera.aspect,1.36*Math.abs(a.x-b.x)+15);tilt=.85
 }else if(g.type==='strike'||g.type==='air'){
 const a=world(g.sh.path[0]),b=world(g.sh.path.at(-1))
 x=mix6(a.x,b.x,.62);z=clamp(mix6(a.z,b.z,.62),9,141);h=1.6;r=24;tilt=.76
 }else if(g.type==='ground'){
 r=22;tilt=.65
 }else{
 r=34;tilt=.84
 }
 if(!g.wide&&g.type!=='shell')r*=aspect
 if(g.type!=='shell')z+=1.9*drift
 return [x,h,z,r*(1-.038*drift),tilt,-Math.PI/2]
}
function direct6(){
 const n=upper(plan,time,'at'),a=plan[Math.max(0,n-1)],b=plan[Math.min(plan.length-1,n)]
 const mixPose=(l,r,u)=>l.map((x,i)=>mix6(x,r[i],u))
 const l=subjectPose(a),r=subjectPose(b),span=Math.max(.01,b.at-a.at)
 const u=ease6((time-a.at)/span)
 let pose=mixPose(l,r,u),label=u<.5?a:b
 if(override6){
 const w=tour?1:1-ease6((Math.abs(time-override6.at)-3.6)/8)
 if(w){pose=mixPose(pose,subjectPose(override6),w);if(w>.5)label=override6}
 }
 ;[tx,height6,tz,dist,pitch,angle]=pose
 view.dataset.shot=label.wide?'wide':label.type
 view.dataset.subject=String(label.sh?.src||0)
 view.dataset.pose=pose.map(x=>x.toFixed(3)).join(',')
}

