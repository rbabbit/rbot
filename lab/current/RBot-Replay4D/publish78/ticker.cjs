const fs=require('fs'),read=n=>fs.readFileSync(n,'utf8'),logs=require('./researchLogs.json'),names=require('./actualNames.json')
for(const [id,rival,outcome,sec] of [[54,'Zepherian','win',651],[78,'Brandox3','loss',834]]){
let html=read('v5/index.html'),js=read('v5/watch.js')
const data=require('./v5/models.json')
function img(s){return 'data:image/webp;base64,'+fs.readFileSync(s.slice(5)).toString('base64')}
if(id===54){for(let k in data[1])data[1][k]=data[1][k].map(img);for(let k in data[4])data[4][k]=img(data[4][k])}
js=js.replace('new URLSearchParams(location.search).get(\'game\')',String(id))
js=js.slice(0,js.indexOf(' const get=async'))+`
 const rival='${rival}',game={outcome:'${outcome}'};
 $('rival').textContent=rival;$('gameid').textContent='4D REPLAY  /  '+id;document.title='RBot vs '+rival+' · Research log';
 const {meta,frames}=decode(Uint8Array.from(atob('${fs.readFileSync(id+'.r4').toString('base64')}'),c=>c.charCodeAt(0)));
 const assets=${JSON.stringify(data)},events78=${JSON.stringify(logs[id])},techNames=${JSON.stringify(names)};
`+js.slice(js.indexOf(' const [pies,pages'))
js=js.slice(0,js.indexOf('const milestones='))+read('logpanel.js').replace('function updateResearch','function updateHistory')+read('ticker.js')+js.slice(js.indexOf('let warmed=false;'))
js=js.replace('showTech(false);reset();time=0','showTech(false);reset();time='+sec)
html=html.replace(/<link rel="icon".*?\n/,()=>'<style>'+read('v5/watch.css')+read('logpanel.css')+read('ticker.css')+'</style>').replace('/bot">‹ Matches','https://wz2100.uk/bot">‹ Matches').replace('Select a time to jump to an upgrade','Newest first · Select an upgrade to jump to its completion')
html=html.slice(0,html.indexOf('<script src='))+['three.min.js','fflate.js'].map(n=>'<script>'+read('../web4/site/'+n)+'</script>').join('')+'<script>'+js+'</script></html>'+html.slice(html.indexOf('<!--The MIT'))
fs.writeFileSync('Ticker'+id+'.html',html)
}

