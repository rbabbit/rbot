'use strict'
const get=id=>document.getElementById(id)
let games=[],page=0,files={},opened=null,tech=null
const fmt=n=>Number.isFinite(n)?n.toLocaleString('en-GB'):'—'
const clock=t=>Math.floor(t/60)+':'+String(t%60).padStart(2,'0')
const el=(tag,txt='',cls='')=>{const e=document.createElement(tag);e.textContent=txt;e.className=cls;return e}
async function read(path){
 const r=await fetch('/bot/'+path,{cache:'no-store'})
 if(!r.ok)throw Error()
 return r.json()
}
async function show(box,g,f){
 box.textContent='Loading match stats…'
 try{
  const d=await read('archive/'+f.id+'.json.gz')
  box.replaceChildren()
  const title=el('div','','caption')
  title.append(el('strong','RO_1v1Full_FIX  ·  '+clock(d.duration)),el('small',d.source==='host'?'Host report':'Recovered from replay'))
  box.append(title)
  const table=el('table','','compare')
  const head=table.createTHead().insertRow()
  for(const v of ['Match stats','RBot',g.opponent])head.append(el('th',v))
  const body=table.createTBody()
  for(const [label,key] of Object.entries({'Unit kills':'kills','Units lost':'droidsLost','Units built':'droidsBuilt','Structures destroyed':'structureKills','Structures lost':'structuresLost','Structures built':'structuresBuilt','Power destroyed':'recentPowerWon','Power lost':'recentPowerLost','Lab use':'lab','Research total (incl. starting tech)':'researchComplete'})){
   const tr=body.insertRow();tr.append(el('th',label))
   for(const p of d.players)tr.insertCell().textContent=key==='lab'?(p.recentResearchPotential?(100*p.recentResearchPerformance/p.recentResearchPotential).toFixed(1)+'%':'—'):fmt(p[key])
  }
  box.append(table)
  if(!d.tech.length)return
  const details=el('details');details.append(el('summary','Research timeline · '+d.tech.length+' upgrades during play'))
  const list=el('div','','timeline')
  details.append(list);box.append(details)
  details.ontoggle=async()=>{
   if(!details.open||list.childElementCount)return
   tech=tech||await read('archive/tech.json').catch(()=>({}))
   const tabs=el('div','','tabs'),entries=el('div','','events')
   const select=k=>{
    for(const [i,b] of [...tabs.children].entries())b.setAttribute('aria-pressed',i===k)
    entries.replaceChildren(...d.tech.filter(r=>r[1]===k).map(([t,_,id])=>{
      const line=el('div');line.append(el('time',clock(t)),el('div',tech[id]||id));return line
    }))
    if(!entries.children.length)entries.textContent='No upgrades recorded.'
   }
   for(const [k,name] of ['RBot',g.opponent].entries()){
    const btn=el('button',name);btn.onclick=()=>select(k);tabs.append(btn)
   }
   list.replaceChildren(tabs,entries);select(0)
  }
 }catch{box.textContent='Could not load match stats. Close and reopen to retry.'}
}
function render(){
 const wins=games.filter(g=>g.outcome==='win').length, losses=games.filter(g=>g.outcome==='loss').length
 get('matches').textContent=games.length;get('wins').textContent=wins;get('losses').textContent=losses
 get('rate').textContent=wins+losses?(100*wins/(wins+losses)).toFixed(1)+'%':'—'
 const i=page*12,data=games.slice(i,i+12)
 const rows=get('rows');rows.replaceChildren()
 for(const g of data){
  const tr=rows.insertRow(),f=files[g.date],date=new Date(g.date*1000).toISOString()
  tr.className=g.outcome||'unknown'
  const when=tr.insertCell();when.append(el('div',date.slice(0,10)),el('time',date.slice(11,16)))
  const rival=tr.insertCell();rival.textContent=g.opponent;rival.dir='auto'
  const result=tr.insertCell();result.append(el('strong',g.outcome==='win'?'RBot':g.opponent))
  const tools=tr.insertCell();tools.className='tools'
  if(f?.stats){
   const btn=el('button','Stats');tools.append(btn);btn.setAttribute('aria-expanded','false')
   btn.onclick=()=>{
    if(opened){const prev=opened;opened=null;prev.row.remove();prev.btn.setAttribute('aria-expanded','false');prev.btn.textContent='Stats';if(prev.btn===btn)return}
    const row=document.createElement('tr');tr.after(row);const box=row.insertCell();box.colSpan=4;box.className='detail'
    opened={row,btn};btn.setAttribute('aria-expanded','true');btn.textContent='Close';show(box,g,f)
   }
  }
  if(f?.bytes){
   if(f.view){
    const watch=el('a','▶ Watch 4D','watch');watch.href='/bot/watch?game='+f.id
    watch.title='Watch RBot vs '+g.opponent+' in 3D · '+fmt(Math.ceil(f.view/1024))+' KB'
    tools.append(watch)
   }
   const link=el('a','↓ Replay','download');link.href='/bot/archive/'+f.id+'.zip'
   link.download='RBot-'+f.id+'.zip';link.title='ZIP · '+fmt(Math.ceil(f.bytes/1024))+' KB · Unzip to play in Warzone 2100'
   tools.append(link)
  }

 }
 get('status').textContent=games.length?(i+1)+'–'+(i+data.length)+' of '+games.length:'No matches yet'
 get('back').disabled=page===0;get('next').disabled=i+12>=games.length
}
async function update(){
 try{
  const [matches,index]=await Promise.all([read('results.json'),read('archive/index.json').catch(()=>null)])
  if(opened)return
  games=matches.filter(g=>g.outcome==='win'||g.outcome==='loss')
  if(index)files=index
  page=Math.min(page,Math.max(0,Math.ceil(games.length/12)-1))
  render()
  if(!index)get('status').textContent='Match archive temporarily unavailable'
 }catch{get('status').textContent='Results unavailable. Retrying…'}
}
get('back').onclick=()=>{opened=null;page--;render()}
get('next').onclick=()=>{opened=null;page++;render()}
update()
setInterval(()=>{if(!document.hidden&&!opened)update()},60000)
