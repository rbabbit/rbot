const fs=require('fs');let d=fs.readFileSync('battle-director.js','utf8')
d=d.replace("const t=k/10,base=m[1]", "const t=k/10; if(!events[limit6(t)].some(e=>e.id!=null&&Math.abs(t-e.land)<2.8&&Math.hypot(e.x-x,e.z-z)<5))continue; const base=m[1]")
.replace('Math.floor(t)-3','Math.floor(t)-(type==="strike"?6:3)').replace('Math.exp(-d*.8)','Math.exp(-d*(type==="strike"&&j<t?.37:.8))')
.replace('const score=scores[k]', 'const score=scores[k]').replace('const b=Math.round(e.z/5)','const b=Math.round(e.z/5)').replace('scores[k]+=e.w*','scores[k]+=(e.type==="strike"&&air.has(e.id)&&e.t>i?4:1)*e.w*')
.replace('if(type===\'strike\'&&flight){x=mix6(x,fx/flight,.55);z=mix6(z,fz/flight,.55)}',"if(type==='strike'&&flight){const lead=bound6((flight/(bomb||1))*.88,0,.88);x=mix6(x,fx/flight,lead);z=mix6(z,fz/flight,lead)}")
.replace('const r=bound6(13+extent/w','const r=bound6(13+extent/w')
.replace('first','first')
.replace('// Smooth nearby',`// Ignore brief diversions if the same engagement resumes immediately.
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
// Smooth nearby`)
.replace('[[374,396]','[[1037,1059]').replace('],[1037,1059],[1855','],[1855').replace('[3054,3074]','[3054,3074],[378,400]')
fs.writeFileSync('battle-director.js',d)
let s=fs.readFileSync('battle-audit.cjs','utf8')
s=s.replace('time=t;direct6();',`time=t;direct6();camera.position.set(tx+Math.sin(angle)*dist*Math.cos(pitch),height6+dist*Math.sin(pitch),tz+Math.cos(angle)*dist*Math.cos(pitch));camera.lookAt(tx,height6,tz);camera.updateMatrixWorld();`)
.replace('if(Math.abs(q[2]/128-tz)<dist*.56&&Math.abs(q[1]/128-tx)<dist*.4)','const v=world(q).project(camera);if(Math.abs(v.x)<1&&Math.abs(v.y)<1&&v.z<1)')
.replace("if(prev&&Math.abs(tz-prev[1])>28)","if(prev&&Math.abs(tz-prev[1])>28)")
.replace(/console.log\(await p.evaluate\(\(\)=>audit.shots[^\n]+/,'')
s=s.replace('old?[a.miss[0]?.[0]||1044,90]','old?[]')
fs.writeFileSync('battle-project.cjs',s)
