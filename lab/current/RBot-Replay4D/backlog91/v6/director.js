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
for(let c=3;c<duration+5;c+=9){
 const prev=plan.at(-1),i=plan.length
 let best=-1,pick
 for(let j=upper(shots6,c-4.5,'at');j<shots6.length&&shots6[j].at<c+4.5;j++){
 const g=shots6[j]
 let score=Math.log2(1+g.weight)+({strike:7,shell:3,air:2,ground:0})[g.type]-.22*Math.abs(c-g.at)
 if(prev&&prev.type===g.type)score-=1.4
 if(prev&&Math.abs(prev.z-g.z)>21&&g.items.length>=4)score+=1.2
 if(score>best&&(!prev||g.at-prev.at>=6.2)){pick=g;best=score}
 }
 if(!pick){
 const recent=shots6[upper(shots6,c,'at')-1]
 const base=[14,26,75,124,135,124,75,26][i%8]
 pick={type:'survey',at:Math.max(c,(prev?.at??-10)+6.3),x:18,z:recent&&c-recent.at<24?recent.z:base}
 }
 const wide=pick.type==='survey'?pick.z===75:i%4===3&&pick.type!=='strike'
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
 clipBegin=g.at-(g.type==='shell'?3.5:3.1);clipEnd=g.at+(g.type==='shell'?3.6:3.1)
 time=clipBegin;lastFireTime=time*1000;dirty=true
 if(active)cut()
}
function tourTick(){
 if(!tour||!warmed||!savedView)return
 if(time>=clipEnd)playClip()
 canvas.style.opacity=String(ease6(Math.min(time-clipBegin,clipEnd-time)/.34))
}
function stopTour(){
 tour=false;canvas.style.opacity=''
}
function subjectPose(g){
 const dt=time-g.at,u=Math.max(-1,Math.min(1,dt/6)),spin=Math.sin(dt*.22),sgn=g.i%2?1:-1
 let x=g.x,z=g.z,h=.4,r=21,tilt=.57,az=-Math.PI/2+sgn*.42
 const aspect=Math.max(1,1.4/camera.aspect)
 if(g.wide){
 x=18+(x-18)*.37;z=clamp(z,19,131);tilt=1.02+.14*spin;r=Math.max(54,81/camera.aspect)*(1-.12*spin)
 az=-Math.PI/2+sgn*.32*spin
 }else if(g.type==='shell'){
 const s=g.sh,t=time*1000
 const q=point(s,t),a=point(s,t-180),b=point(s,t+180)
 q.multiplyScalar(.65).addScaledVector(a,.175).addScaledVector(b,.175)
 const lift=Math.min(1,Math.max(0,q.y/8))
 x=q.x;z=q.z;h=Math.max(.42,q.y*.91);r=(16+lift*8+1.3*spin)*aspect
 tilt=.52+lift*.26+spin*.08;az=-Math.PI/2+.33*spin
 }else if(g.type==='strike'||g.type==='air'){
 const s=g.sh,d=world(s.path.at(-1)),a=world(s.path[0])
 const unit=points.get(g.idx),st=sample(g.idx)
 const ref=unit?new T.Vector3(unit[0],Math.max(.12,((st?.[1]??256)-256)/128),unit[1]):a.clone()
 const offset=ref.sub(a);if(offset.length()>15)offset.setLength(15)
 const w=.88*(1-ease6((time-s.t/1000+.82)/1.85))
 const q=a.clone().add(offset).lerp(d,1-w)
 x=q.x;z=q.z;h=Math.max(.5,q.y*.77)
 az=-Math.PI/2+sgn*.62*spin
 tilt=.51+.17*(1-w);r=(17+3*w+Math.abs(u)*2)*aspect
 }else if(g.type==='ground'){
 const src=points.get(g.idx)
 if(src){x+=clamp(src[0]-x,-6,6)*.32;z+=clamp(src[1]-z,-6,6)*.32}
 r=(14.8+4.5*u*u)*aspect;az+=sgn*.63*spin;tilt=.49+.11*spin
 }else{
 x+=sgn*5*spin;z+=3*sgn*spin;r=(30+4*spin)*aspect;tilt=.75+.14*spin;az+=sgn*.45*spin
 }
 return [x,h,z,r,tilt,az]
}
function direct6(){
 let n=upper(plan,time,'at'),a=plan[Math.max(0,n-1)],b=plan[Math.min(plan.length-1,n)]
 const hold=Math.abs(a.z-b.z)>25?.65:2.1; let u=ease6((time-a.at-hold)/Math.max(.01,b.at-a.at-2*hold))
 const blend=(l,r,u)=>{
 const p=l.map((x,i)=>mix6(x,r[i],u))
 const lift=Math.hypot(l[0]-r[0],l[2]-r[2])*4*u*(1-u)
 p[3]+=lift*.37;p[4]=Math.min(1.31,p[4]+lift*.004)
 return p
 }
 let pose=blend(subjectPose(a),subjectPose(b),u),label=u<.5?a:b
 if(override6){
 let w=tour?1:1-ease6((Math.abs(time-override6.at)-3.6)/3)
 if(w){pose=blend(pose,subjectPose(override6),w);if(w>.5)label=override6}
 }
 ;[tx,height6,tz,dist,pitch,angle]=pose
 view.dataset.shot=label.wide?'wide':label.type
 view.dataset.subject=String(label.sh?.src||0)
 view.dataset.pose=pose.map(x=>x.toFixed(3)).join(',')
}

