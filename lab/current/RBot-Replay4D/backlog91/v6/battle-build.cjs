const fs=require('fs');process.chdir(__dirname)
let s=fs.readFileSync('prod/watch2.js','utf8')
function sub(a,b){if(!s.includes(a))throw Error(a);s=s.replace(a,()=>b)}
sub('const chunk=96','const roster=[],losses=[];const chunk=96')
sub('let id=src[i++];state.delete(id);', 'let id=src[i++];if(scan&&state.has(id)){const o=state.get(id);losses.push([kScan,id,src[o+1]/128,src[o+2]/128])}state.delete(id);')
sub('let i=2,n=0','let kScan=0,i=2,n=0')
sub('apply(true);', "kScan=k;apply(true);if(k%10===0){const group=[];for(const off of state.values()){const j=src[off];if(!meta[j][1])group.push(j,src[off+1],src[off+2])}roster.push(Uint16Array.from(group))}")
sub('return {meta,frames:', 'return {roster,losses,meta,frames:')
sub('const [{meta,frames,','const [{roster,losses,meta,frames,')
sub('const pool=',fs.readFileSync('battle-director.js','utf8')+'\nconst pool=')
sub("function trackCamera(k,u){","function trackCamera(k,u){height6=0;if(mode==='cinema'){direct6();return}")
sub(',dist*Math.sin(pitch),tz+',',height6+dist*Math.sin(pitch),tz+')
sub('camera.lookAt(tx,0,tz)','camera.lookAt(tx,height6,tz)')
sub("if(moments[args.get('scene')]&&savedView.mode==='free'){({mode,dist,angle,pitch,tx,tz}=savedView)}playing=true;revealExit();",`reel=false;mode='cinema';playing=true
 if(tour&&chapters.length){playClip()}
 else{tour=false} revealExit()
 dirty=true;`)
sub('savedView={mode,','savedView={speed:$(\'speed\').selectedIndex,mode,')
sub('clearTimeout(hideTimer);exitBtn.hidden=true;', "stopTour();override6=null;$('speed').selectedIndex=savedView.speed;clearTimeout(hideTimer);exitBtn.hidden=true;")
sub('playing=!preview',"highlight6(time+(bomb?1.6:2.2),bomb?'strike':'shell');playing=!preview")
sub('advanceDemo();lastTick','advanceDemo();tourTick();lastTick')
sub("if(args.has('scene'))spotlight(args.get('scene'),args.has('still'));draw();","if(args.has('scene'))spotlight(args.get('scene'),args.has('still'));if(args.has('start'))seek(Number(args.get('start'))||0);if(args.has('cinema'))cinemaToggle();draw();")
sub("if(savedView&&e.target===canvas){e.stopImmediatePropagation();revealExit()}","if(savedView&&e.target===canvas){e.stopImmediatePropagation();revealExit()}")
sub("window.onkeydown=e=>{","window.onkeydown=e=>{if(savedView&&e.key.startsWith('Arrow'))stopTour();")
sub("function seek(t){","function seek(t){")
fs.writeFileSync('battle.js',s)
let server=fs.readFileSync('server.cjs','utf8').replace("'/bot/watch':'watch.html'","'/bot/watch':'battle.html'").replace("if(m=u.match",`if(u.startsWith('/bot/v5/replay6/')&&/^[a-z0-9_.-]+$/i.test(path.basename(u)))f=path.basename(u)==='watch2.js'?'battle.js':'prod/'+path.basename(u)
if(m=u.match`).replace("}else if(m=u.match", "}else if(m=u.match").replace('17917','17921')
server=server.replace("if(!f||",`if(f&&f.endsWith('.r4')&&fs.existsSync('out/'+m[1]+'.v6')){
 const base=fs.readFileSync(f),aux=fs.readFileSync('out/'+m[1]+'.v6'),footer=Buffer.alloc(8)
 footer.writeUInt32LE(base.length);footer.write('RB6',4)
 return send('application/octet-stream',Buffer.concat([base,aux,footer]))
}
if(/^\\/bot\\/archive\\/\\d+\\.zip$/.test(u))f=['../','../../publish78/'].map(d=>d+path.basename(u)).find(k=>fs.existsSync(k))
if(!f||`)
fs.writeFileSync('battle-server.cjs',server)
fs.writeFileSync('battle.html',fs.readFileSync('watch2.prod','utf8').replace('/assets/favicon.png','data:,').replace('Cinema mode (C)','Automatic battle camera (C)'))


