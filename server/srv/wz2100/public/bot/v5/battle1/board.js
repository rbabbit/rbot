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
let filter=''
function render(){
const w=games.filter(g=>g.outcome==='win').length
get('score').innerHTML=[games.length+' battles',w+' wins',(games.length-w)+' losses',Math.round(100*w/(games.length||1))+'% win rate'].map(s=>s.replace(/^[0-9%]+/,'<strong>$&</strong>')).join('<i>/</i>')
const total=g=>g.players[0].kills+g.players[1].kills
const most=f=>games.filter(g=>g.players).reduce((a,b)=>a&&f(a)>=f(b)?a:b,null)
const long=most(g=>g.duration),busy=most(total),big=most(g=>g.players[0].kills-g.players[1].kills)
 const all=games.filter(g=>!filter||g.outcome===filter);page=Math.min(page,Math.max(0,Math.ceil(all.length/8)-1));const start=page*8,feed=get('feed')
 feed.replaceChildren();let day=''
 for(const g of all.slice(start,start+8)){
 const d=new Date(g.date*1000),ds=d.toLocaleDateString('en-GB',{timeZone:'UTC',day:'numeric',month:'long',year:'numeric'})
 if(ds!==day){day=ds;feed.append(el('h3',day+'   /   UTC'))}
 const row=el('div','','row'),[a,b]=g.players||[]
 row.innerHTML=`<div class="stamp ${g.outcome}">RBOT ${g.outcome==='win'?'WIN':'LOSS'}</div><div class="copy"><div class="vs">RBot <i>vs</i> <span></span></div><div class="facts"><span>${d.toISOString().slice(11,16)}</span><span>Duration ${clock(g.duration)}</span><span>Kills <b>${a?.kills}</b> / <b>${b?.kills}</b></span></div></div>
 <div class="links"><button aria-expanded="false"><svg fill="none" stroke="currentColor" stroke-width="3" viewBox="0 0 20 20"><path d="M3 18V9m7 9V2m7 16V6"/></svg>Stats</button>${g.view?'<a class="watch" target="_blank" rel="noopener" href="/bot/watch?game='+g.id+'">▶ Watch 4D</a>':''}<a class="dl" href="/bot/archive/${g.id}.zip"><svg fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 20 20"><path d="M10 1v12M5 8l5 5 5-5M2 13v5h16v-5"/></svg>Download</a></div>`
 row.querySelector('.vs span').textContent=g.opponent
 if(!a)row.querySelectorAll('.facts span:not(:first-child)').forEach(e=>e.remove())
 if(!g.bytes)row.querySelector('.dl').remove()
 const tag=a&&[g===long?'Longest battle · '+total(g)+' kills':'',g===busy?'Most kills':'',g===big?'Biggest kill lead':''].filter(Boolean)[0]||a&&(g.duration>=3600?'Marathon':g.duration<60?'Blink and you missed it':a?.kills===b?.kills?'Tied on kills':'')
 if(tag)row.querySelector('.vs').append(el('span',tag,'note'))
 const btn=row.querySelector('button')
 if(!g.stats)btn.remove()
 btn.onclick=()=>{
 const on=btn.getAttribute('aria-expanded')==='true'
 feed.querySelector('.detail')?.remove();feed.querySelector('[aria-expanded=true]')?.setAttribute('aria-expanded','false')
 if(on)return
 const box=el('div','','detail');row.after(box);btn.setAttribute('aria-expanded','true');show(box,g,g)
 }
 feed.append(row)
 }
 get('prev').disabled=!page;get('next').disabled=start+8>=all.length
 get('count').textContent=(all.length?start+1:0)+'–'+Math.min(start+8,all.length)+' of '+all.length
}
document.querySelectorAll('.filter button').forEach(b=>b.onclick=()=>{document.querySelector('.active').classList.remove('active');b.classList.add('active');filter=b.value;page=0;render()})
get('prev').onclick=()=>{page--;render()};get('next').onclick=()=>{page++;render()}
async function update(){
 try{
  const [matches,index]=await Promise.all([read('results.json'),read('archive/index.json').catch(()=>null)])
  if(document.querySelector('.detail'))return
  if(index)files=index
  const next=matches.filter(g=>['win','loss'].includes(g.outcome)).map(({date,opponent,outcome})=>{
   const f=files[date],g={date,opponent,outcome}
   if(!Number.isSafeInteger(f?.id))return g
   Object.assign(g,{id:f.id,view:f.view,stats:f.stats,bytes:f.bytes})
   if(Number.isSafeInteger(f.duration)&&Array.isArray(f.kills)&&f.kills.length===2&&f.kills.every(Number.isSafeInteger)){
    g.duration=f.duration;g.players=f.kills.map(kills=>({kills}))
   }
   return g
  })
  get('status').textContent=index?'':'Archive temporarily unavailable'
  if(!get('feed').childElementCount||JSON.stringify(next)!==JSON.stringify(games)){games=next;render()}
 }catch{get('status').textContent='Results unavailable. Retrying…'}
}
update()
setInterval(()=>{if(!document.hidden&&!document.querySelector('.detail'))update()},60000)
