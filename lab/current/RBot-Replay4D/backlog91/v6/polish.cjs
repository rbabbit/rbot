const fs=require('fs');process.chdir(__dirname)
let f=fs.readFileSync('effects.js','utf8')
f=f.replace('function renderFire(){',`
const flashMap=new T.TextureLoader().load('data:image/png;base64,${fs.readFileSync('fx20.png').toString('base64')}',()=>dirty=true)
flashMap.colorSpace=T.SRGBColorSpace
const flashes=Array.from({length:16},(_,i)=>{
 let g=new T.PlaneGeometry(1,1),uv=g.attributes.uv
 for(let j=0;j<4;j++)uv.setXY(j,((i%4)*64+1+uv.getX(j)*62)/256,1-(Math.floor(i/4)*50+1+(1-uv.getY(j))*48)/256)
 return group(g,new T.MeshBasicMaterial({map:flashMap,transparent:true,depthWrite:false}),256)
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
 lastFireTime=time*1000`)
.replace('if(after>life)continue','if(after>life&&age>windowMs)continue')
.replace('if(after<0||age<110)','if(after<0||age<110||age<windowMs)')
.replace('let tip=point(sh,ms),tail=Math.max(sh.t,ms-', 'const atMs=Math.min(ms,sh.last);let tip=point(sh,atMs),tail=Math.max(sh.t,atMs-')
.replace('point(sh,ms+(tail-ms)*f)','point(sh,atMs+(tail-atMs)*f)')
.replace('if(after>=0&&sh.end!=null)','if(after>=0&&after<=life&&sh.end!=null)')
.replace(/if\(big\|\|hot\)ball\(end,[\s\S]*?\n }\n }\n }\n view.dataset/,`flash(end,f,big?2.45:k==='rocket'?1.38:k==='fire'?1:.62)
 if(big&&f<.38)ball(end,.16+f*2,0xffbe54,waves)
 }
 }
 view.dataset`)
.replace('tx=bomb?16:25','if(bomb)angle=Math.PI/2;tx=bomb?13:25')
.replace('bomb?7.3:81','bomb?8.5:81')
.replace('bomb?.54:.67','bomb?.63:.67')
.replace('2831.46','2831.37')
.replace("for(const [key,name]",`if(id==='91'&&moments.bomb)moments.plasma=moments.bomb.filter(v=>v.w.includes('Plasmite'))
for(const [key,name]`)
.replace("['bomb','VTOL strike']","['bomb','VTOL strike'],['plasma','Plasmite']")
.replace("bomb=key==='bomb'","bomb=key!=='arty'")
.replace("playing=!preview",`if(key==='plasma'){tx=13;tz=11;angle=-1.98;pitch=.48;dist=Math.max(13,18/camera.aspect);seek(preview?3062.6:3060.5)}
 playing=!preview`)
fs.writeFileSync('effects.js',f)
let b=fs.readFileSync('build.cjs','utf8').replace('[balls,rays,smoke,waves,cubes','[...flashes,balls,rays,smoke,waves,cubes')
.replace("sub('time=0;playing",`sub("e.preventDefault();moving=null;if(mode==='wide')","e.preventDefault();moving=null;if(mode==='follow')mode='free';if(mode==='wide')")
sub('time=0;playing`)
fs.writeFileSync('build.cjs',b)
