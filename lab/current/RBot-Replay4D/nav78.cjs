const fs=require('fs'),read=n=>fs.readFileSync(n,'utf8');
let h=read('Research78.html')
function sub(a,b,v){let i=h.lastIndexOf(a),j=h.indexOf(b,i);if(i<0||j<0)throw Error(a);h=h.slice(0,i)+v+h.slice(j)}
sub("$('map').onclick","let scrubbing=",read('nav78.js'))
sub("let drag=null,canvas=$('world')","canvas.onpointerup=",'')
sub("canvas.onwheel=e=>","window.onkeydown=",'')
sub("mm.strokeStyle='white'","renderer.render(scene,camera)",`footprint();
for(let m of [cubes,round,lights,...pool]){
 m.visible=m.count>0;if(!m.visible)continue;
 for(let attr of [m.userData.stride,m.instanceMatrix,m.instanceColor])if(attr){if(attr.updateRange)attr.updateRange.count=m.count*attr.itemSize;attr.needsUpdate=true}
}
`)
h=h.replace('#view:has(#research:not([hidden])) #mapWrap{display:none}',read('nav78.css'))
.replace('<canvas id="map"', '<div><b class="a">NORTH</b><span>Drag to move</span><b class="b">SOUTH</b></div><canvas aria-label="Battle map" id="map"')
.replace('Drag to orbit &nbsp; · &nbsp; Right-drag to pan','Drag or WASD to move &nbsp; · &nbsp; Right-drag to orbit')
.replace('function reset(){','function reset(){cancelMove();')
.replace("$('wide').onclick=()=>{reset();","$('wide').onclick=()=>{if(mode!=='wide'){lastDist=dist;lastPitch=pitch;lastAngle=angle}reset();")
.replace("if(drag&&Math.hypot","if(drag&&drag[6]&&Math.hypot")
.replace('function tick(now){','function tick(now){glide(Math.min(.06,(now-lastTick)/1000));')
.replace('camera.updateMatrixWorld();','camera.updateMatrixWorld();clip.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));')
.replace('if(Math.hypot(x-tx,z-tz)>dist*1.65)continue;','if(!onScreen(x,z,s)&&!t)continue;')
.replace("$(i?'south':'north').textContent=a+' units · '+b+' structures'","label(i?'south':'north',a+' units · '+b+' structures')")
.replace("$('clock').textContent=String","label('clock',String").replace("padStart(2,'0');$('cursor')","padStart(2,'0'));$('cursor')")
.replace("$('play').textContent=playing?'Ⅱ Pause':'▶ Play'","label('play',playing?'Ⅱ Pause':'▶ Play')")
.replace('renderer.setPixelRatio(Math.min(devicePixelRatio,1.6))','renderer.setPixelRatio(Math.min(devicePixelRatio,1.25))')
.replace('map.anisotropy=8','map.anisotropy=4')
.replace('RBot vs Brandox3 | Research','RBot vs Brandox3 | Map navigation')
fs.writeFileSync('Nav78.html',h)
h=h.replace("window.onresize=resize;resize();mode='free';",`let warmed=false;
function warm(){
 const state=[mode,tx,tz,angle,pitch,dist,time];
 mode='wide';tx=18.5;tz=75;pitch=1.52;angle=-Math.PI/2;dist=200;time=600;
 for(let m of pool){renderer.initTexture(m.material.map);m.visible=true}
 renderer.compile(scene,camera);
 draw();
 [mode,tx,tz,angle,pitch,dist,time]=state;
 warmed=true;dirty=true
}
window.onresize=resize;resize();mode='free';`).replace('function tick(now){glide','function tick(now){if(!warmed&&loaded===terrainReady)warm();glide')
fs.writeFileSync('Nav78.html',h)
