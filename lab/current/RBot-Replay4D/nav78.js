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
