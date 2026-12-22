const {chromium}=require('playwright'),assert=require('assert');
(async()=>{const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--mute-audio','--disable-background-networking']})
try{
const p=await b.newPage({viewport:{width:1050,height:600}})
p.on('console',m=>console.log(m.text().slice(0,140)));p.on('pageerror',e=>console.log(e.stack.slice(0,280)))
const old=!process.argv[2],prefix=old?'orig':'battle'
await p.route('**/replay6/watch2.js',async r=>{const response=await r.fetch(),body=(await response.text()).replace('window.onresize=resize;',`window.audit={meta,shots:shells,at,plan,seek(t){playing=false;time=t;draw();return [view.dataset.shot,view.dataset.pose,view.dataset.effects]},scan(){
let total=0,seen=0,active=0,busy=0,miss=[],peak=0,prev=null,types={}
for(let t=0;t<duration;t+=1){
time=t;direct6();let hit=0,n=0
let left=upper(shells,(t-1)*1000,'t')
for(let i=left;i<shells.length&&shells[i].t<(t+1)*1000;i++){
let q=shells[i].path.at(-1);n++;if(Math.abs(q[2]/128-tz)<dist*.56&&Math.abs(q[1]/128-tx)<dist*.4)hit++
}
let typ=view.dataset.shot;types[typ]=(types[typ]||0)+1
if(prev)peak=Math.max(peak,Math.hypot(tx-prev[0],tz-prev[1]));prev=[tx,tz]
if(n>=8){active++;if(hit>=4)busy++;if(hit===0)miss.push([t,n,Math.round(tz)])}
total+=n;seen+=hit}
return {total,seen,active,busy,peak,types,miss:miss.sort((a,b)=>b[1]-a[1]).slice(0,5)}
}};window.onresize=resize;`);await r.fulfill({response,body})})
await p.goto('http://127.0.0.1:'+(old?17919:17921)+'/bot/watch?game=91&cinema')
await p.waitForSelector('[data-ready="1"]',{timeout:5500}).catch(async()=>{console.log(await p.locator("#err").textContent())})
const a=await p.evaluate(()=>audit.scan());console.log(a)
console.log(await p.evaluate(()=>[audit.meta.find(m=>m[6]),audit.meta.find(m=>m[7]?.includes?.('V-Tol')),audit.shots.length,audit.shots[0].t]))
for(const t of (old?[a.miss[0]?.[0]||1044,90]:[...process.argv.slice(2).map(Number)])){
console.log(t,await p.evaluate(t=>audit.seek(t),t));await p.screenshot({path:prefix+t+'.png'})}
}finally{await b.close()}})()

