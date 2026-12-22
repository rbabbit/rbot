const fs=require('fs'),read=n=>fs.readFileSync(n,'utf8'),write=(n,s)=>fs.writeFileSync('v5/'+n,s);
fs.mkdirSync('v5',{recursive:true});
let assets=JSON.parse(read('models.json')),files=new Map();
function image(s){if(!files.has(s)){const n='texture'+files.size+'.webp';files.set(s,'/bot/v5/'+n);write(n,Buffer.from(s,'base64'))}return files.get(s)}
for(let k in assets[1])assets[1][k]=assets[1][k].map(image);
for(let k in assets[4])assets[4][k]=image(assets[4][k]);
write('models.json',JSON.stringify(assets))
let source=read('../Heading78.html'),html=source.slice(0,source.indexOf('<script>'));
write('watch.css',html.split('<style>')[1].split('</style>')[0]+'\nnav a{color:#adcadc;text-decoration:none;align-self:center;padding:6px}.tr b,.team{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:23vw;display:inline-block}#err a{color:#53f4dc}')
html=html.replace(/<style>[\s\S]*?<\/style>/,'<link rel="stylesheet" href="/bot/v5/watch.css">').replace(/<title>.*?<\/title>/,'<title>RBot · 4D Replay</title>').replace(/<b>RBOT VS BRANDOX3.*?<\/b>/,'<b id="gameid">4D REPLAY</b>').replace('class="team b">Brandox3','class="team b" id="rival">Opponent').replace('<nav>','<nav><a href="/bot">‹ Matches</a>').replace(/<div id="marks">.*?<\/div>/,'<div id="marks"></div>').replace('<small>/ 17:33','<small id="duration">').replace('1052.9','0').replace('Loading 3D replay…','Loading replay and models…')
write('index.html',html+'<script src="/bot/three.min.js"></script><script src="/bot/fflate.js"></script><script src="/bot/v5/watch.js"></script></html>'+source.slice(source.lastIndexOf('<!--The MIT License')))
let h=read('pre.js')+source.slice(source.lastIndexOf('N=frames.length'),source.lastIndexOf('</script>'))
function cut(a,b,v){let i=h.indexOf(a),j=h.indexOf(b,i);if(i<0||j<0)throw Error(a);h=h.slice(0,i)+v+h.slice(j)}
cut('const names=','const scene=','');cut('const [pies,pages,kits,tiles,groundImages]=','batches={}','const ');cut('const events78=[[','const milestones=','')
cut('window.onresize=resize;','draw();$(\'err\')',"window.onresize=resize;resize();showTech(false);reset();time=0;playing=false;")
h=h.replaceAll("'data:image/webp;base64,'+",'').replaceAll('()=>{loaded++;dirty=true}',"()=>{loaded++;dirty=true},undefined,()=>{loaded++;dirty=true;console.warn('Texture unavailable')}")
.replace('let time=1031','let time=0').replace('time=600','time=duration*.58').replaceAll('1052.9','duration').replace('time/10.529','time*100/duration').replace("'Brandox3 wins'",'outcome')
.replace("'BRANDOX3  /  SOUTH'","esc(rival)+'  /  SOUTH'").replace('>Brandox3</b>',">'+esc(rival)+'</b>").replace('const ratio=','const ratio=').replace("'+title+'","'+esc(title)+'").replace("'+detail+'","'+esc(detail)+'").replace("'+techNames[e[2]]+'","'+esc(techNames[e[2]]||e[2])+'")
.replace('let [shell,drive,tr,gun]=kit','if(!kit){add(cubes,colors[p],x,.29,z,.74,.56,.9,hull);return}let [shell,drive,tr,gun]=kit')
.replace('let anchor=place(shell,hull,x,.01,z);place(drive,hull,x,building?0:.01,z);',"let alt=/vtl/i.test(drive||'')?1.55:.01;let anchor=place(shell,hull,x,alt,z);place(drive,hull,x,building?0:alt,z);")
.replace("document.querySelectorAll('[data-t]')",`for(const [label,ratio] of [['Start',0],['25%',.25],['Halfway',.5],['75%',.75],['Peak fire',bins.findIndex(v=>v[0]+v[1]===Math.max(...bins.map(w=>w[0]+w[1])))/300],['Endgame',Math.max(.9,1-30/duration)]]){
let b=document.createElement('button');b.dataset.t=ratio*duration;b.textContent=fmt(+b.dataset.t)+' '+label;$('marks').append(b)}
document.querySelectorAll('[data-t]')`)
.replace('if(!shown)return;',"if(!shown)return;if(!stats){$('table78').textContent='Research unavailable for this match';return}")
h+="\n}\nstart().catch(e=>{console.error(e);$('err').style.display='block';$('err').innerHTML='Replay unavailable. <a href=\"/bot\">Return to matches</a>'})"
write('watch.js',h)
html=html.replace('style="text-align:right"','class="right"').replace('/bot/v5/watch.css','/bot/v5/watch.css?v=51').replace('<link rel="stylesheet"','<link rel="icon" href="/assets/favicon.png"><link rel="stylesheet"')
write('index.html',html+'<script src="/bot/three.min.js"></script><script src="/bot/fflate.js"></script><script src="/bot/v5/watch.js?v=51"></script></html>'+source.slice(source.lastIndexOf('<!--The MIT License')))
fs.appendFileSync('v5/watch.css','\n.right{text-align:right}#read progress{width:100%;height:8px;display:block;margin:12px 0}.p0{color:#35edda;accent-color:#35edda}.p1{color:#ff7944;accent-color:#ff7944}')
h=h.replace(`<em style="color:'+c+'">`,`<em class="p'+p+'">`).replace(`<section><div style="background:'+c+';width:'+ratio+'%"></div></section>`,`<progress class="p'+p+'" max="100" value="'+ratio+'"></progress>`).replace('const duration=Math.max(.1,(frames.length-1)/10)','const duration=Math.max(.1,frames.length/10)').replace('mx=Math.max(...bins.flat())','mx=Math.max(1,...bins.flat())')
.replace('const outcome=',`const byHull={},byGun={};
for(const m of meta){if(m[1])continue;const [, ,wp,,,,body,drive]=m,kit=kits[body+drive+wp];if(kit){byHull[body+drive]=kit;byGun[wp]=kit}}
for(const m of meta){if(m[1])continue;const [,,wp,,,,body,drive]=m,key=body+drive+wp;
if(!kits[key]&&byHull[body+drive]&&byGun[wp])kits[key]=byHull[body+drive].slice(0,2).concat(byGun[wp].slice(2))}
const outcome=`)
write('watch.js',h)
let decoder=h.slice(h.indexOf('function decode'),h.indexOf('async function start'))
const decodeGame=new Function('fflate','raw',decoder+';return decode(raw)')
for(const name of fs.readdirSync('.').filter(n=>n.endsWith('.r4'))){
 let {frames,meta}=decodeGame(require('fflate'),fs.readFileSync(name))
 if(!frames.length||meta.some(m=>!assets[2][m[1]?m[2]:m[6]+m[7]+m[2]]))throw Error(name)
 console.log(name,frames.length,meta.length)
}
