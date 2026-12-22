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
