const http=require('http'),fs=require('fs'),path=require('path')
process.chdir(__dirname)
const idx=require('../audit/index.json'),ids=Object.values(idx).map(x=>x.id),icons=require('../../publish78/iconMap.json'),catalog=require('./catalog.json')
http.createServer((req,res)=>{
const url=new URL(req.url,'http://localhost'),u=url.pathname
res.setHeader('Cache-Control','no-store')
res.setHeader('Content-Security-Policy',"default-src 'self' data: blob:;style-src 'self' 'unsafe-inline';connect-src 'self'")
const send=(type,data)=>{res.setHeader('Content-Type',type);res.end(data)}
if(u==='/bot'||u==='/')return send('text/html; charset=utf-8','<body style="background:#101925;color:white;font:18px system-ui;padding:6vw"><h2>RBot / Local replay library</h2>'+ids.map(i=>'<p><a style="color:turquoise" href="/bot/watch?game='+i+'">Game '+i+'</a> &nbsp; '+(fs.existsSync('out/'+i+'.v6')?'V6':'Legacy')+'</p>').join(''))
if(u==='/bot/v5/six/catalog.json')return send('application/json',JSON.stringify(catalog))
let f=({'/bot/v5/audio1/battle2.json':'bank.json','/bot/watch':'cinema.html','/bot/three.min.js':'../../web4/site/three.min.js','/bot/fflate.js':'../../web4/site/fflate.js','/bot/results.json':'../audit/results.json','/bot/archive/index.json':'../audit/index.json','/bot/archive/tech.json':'../audit/tech.json','/bot/v5/long/models.json':'assets/models.json','/bot/v5/audio1/watch4.js':'watch.js','/bot/defs.json':'defs.json','/bot/style.css':'style.css'})[u],m
if(u.startsWith('/bot/v5/replay6/')&&/^[a-z0-9_.-]+$/i.test(path.basename(u)))f=path.basename(u)==='watch2.js'?'cinema.js':'prod/'+path.basename(u)
if(m=u.match(/^\/bot\/archive\/(\d+)\.(r4|json.gz|v6)$/)){
let i=m[1]
if(m[2]==='v6'&&!fs.existsSync('out/'+i+'.v6'))return send('application/json','null')
f=m[2]==='r4'?['../','../../publish78/','../audit/'].map(d=>d+i+'.r4').find(x=>fs.existsSync(x)):m[2]==='v6'?'out/'+i+'.v6':'../audit/'+i+'.json'
}else if(m=u.match(/^\/bot\/v5\/(texture\d+.webp|long\/new\d+-\d.webp|six\/[\w.-]+|audio1\/[\w.-]+)$/))f=f|| (m[1].startsWith('long/')?'assets/'+path.basename(u):m[1].startsWith('audio1/')?'../'+m[1]:'../../publish78/'+(m[1].startsWith('six/')?'':'v5/')+m[1])
if(f&&f.endsWith('.r4')&&fs.existsSync('out/'+m[1]+'.v6')){
 const base=fs.readFileSync(f),aux=fs.readFileSync('out/'+m[1]+'.v6'),footer=Buffer.alloc(8)
 footer.writeUInt32LE(base.length);footer.write('RB6',4)
 return send('application/octet-stream',Buffer.concat([base,aux,footer]))
}
if(/^\/bot\/archive\/\d+\.zip$/.test(u))f=['../','../../publish78/'].map(d=>d+path.basename(u)).find(k=>fs.existsSync(k))
if(!f||!fs.existsSync(f)||!fs.statSync(f).isFile()){res.writeHead(404);return res.end()}
res.setHeader('Content-Type',({'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.opus':'audio/ogg','.webp':'image/webp','.png':'image/png','.json':'application/json'})[path.extname(f)]||'application/octet-stream')
fs.createReadStream(f).pipe(res)
}).listen(17918,'127.0.0.1')


