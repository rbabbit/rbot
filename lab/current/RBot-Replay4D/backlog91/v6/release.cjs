const fs=require('fs');process.chdir(__dirname)
const read=f=>fs.readFileSync(f,'utf8'),dir='prod/',v='/bot/v5/replay6/'
fs.mkdirSync(dir,{recursive:true})
let js=read('reader.js')+'\n'+read('watch.js').replace('at,bins,focus},assets','at,bins,focus,extra},assets').replace('catalog,extra,defs','catalog,defs').replace('.then(decode)', '.then(readReplay)').replace(/,get\('archive\/'.*?\.v6'.*?json\('defs.json'\)/,",json('v5/replay6/defs.json')").replace('v5/long/models.json','v5/replay6/models.json').replace("root+'battle2.json'","'/bot/v5/replay6/bank.json'").replace("const game=results",`for(const a of document.querySelectorAll('.getReplay')){
 a.href='/bot/archive/'+id+'.zip';a.download='RBot-'+id+'.zip';a.title='Original Warzone 2100 replay ZIP'
 a.hidden=!index[date].bytes
}
const game=results`)
const link='<a class="getReplay" hidden><svg width="14" height="14" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2"><path d="M10 1v12M5 8l5 5 5-5M2 13v5h16v-5"/></svg> Download replay</a>'
let html=read('watch.html').replace('/bot/style.css',v+'style.css').replace('/bot/v5/audio1/watch4.js',v+'watch.js').replace('<b id="gameid">4D REPLAY</b>', '<div class="replayHeading"><b id="gameid">4D REPLAY</b>'+link+'</div>').replace('</nav>',link+'</nav>')
let css=read('style.css')+`
#plasma{color:#ffcb7d;background:#32291e;border-color:#675339}
header .replayHeading{display:flex;gap:12px;align-items:center;justify-content:center;white-space:nowrap}
.getReplay:not([hidden]){display:inline-flex;align-items:center;gap:6px;text-decoration:none;font:600 12px system-ui;letter-spacing:0;color:#62efdc;background:#10302e;padding:6px 9px;border-radius:6px;border:1px solid #286359}
.getReplay:hover{background:#1b4946;color:white}
.getReplay[hidden],nav .getReplay:not([hidden]){display:none}
@media(max-width:960px){nav .getReplay:not([hidden]){display:inline-flex;font-size:11px;padding:5px 7px}}
@media(max-width:420px){main nav>*{padding:5px 4px;font-size:10px}#read,#research{top:91px}}
`
let board=read('live/battle.js').replace(/<a class="dl".*?<\/a>/,'').replace("if(!g.bytes)row.querySelector('.dl').remove()","")
let index=read('live/index.html').replace('/bot/v5/battle1/board.js',v+'board.js').replace('Download opens the original Warzone 2100 replay ZIP.','Open Watch 4D to download the original replay.')
for(const [k,x] of Object.entries({'watch.js':js,'board.js':board,'style.css':css,'models.json':read('assets/models.json').replaceAll('/bot/v5/long/',v),'defs.json':read('defs.json'),'bank.json':read('bank.json')}))fs.writeFileSync(dir+k,x)
for(const k of fs.readdirSync('assets'))if(k.endsWith('.webp'))fs.copyFileSync('assets/'+k,dir+k)
fs.writeFileSync('index.prod',index);fs.writeFileSync('watch.prod',html)
