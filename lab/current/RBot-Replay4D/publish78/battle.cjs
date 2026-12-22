const src=require('fs').readFileSync('icons.cjs','utf8').split('eval(build)')[0]
eval(src+`
build=build.replace("'TickerIcons'","'BattleStats'")
.replace("read('art.css')","read('art.css')+read('score.css')")
.replace("html=html.replace", "js=js.replace('let tickStamp=', 'const costs='+JSON.stringify(require('./costs.json')[id])+',scores='+JSON.stringify(require('./scores.json')[id])+';'+read('score.js')+'\let tickStamp=').replace('updateResearch();dirty=false','scoreAt(k);updateResearch();dirty=false').replace('const key=JSON.stringify(recent)','const key=JSON.stringify(recent.map(e=>[e,gap(...e)]))').replace('playing&&rows.length>tickStamp','playing&&rows.length>tickStamp&&rows.slice(tickStamp).some(e=>e[1]===p)').replaceAll(\\"</span></button>'\\",\\"</span>'+gap(t,player,n)+'</button>'\\");html=html.replace")
eval(build)`)


