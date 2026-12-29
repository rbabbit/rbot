'use strict'
const get=id=>document.getElementById(id)
let games=[],files={},tech=null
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

 function appendBattles(feed, matches){
 let day=feed.querySelector('h3:last-of-type')?.textContent||''
 for(const g of matches){
 const d=new Date(g.date*1000),ds=d.toLocaleDateString('en-GB',{timeZone:'UTC',day:'numeric',month:'long',year:'numeric'})
 if(day!==ds+'   /   UTC'){day=ds+'   /   UTC';feed.append(el('h3',day))}
 const row=el('div','','row'),[a,b]=g.players||[]
 row.innerHTML=`<div class="stamp ${g.outcome}">RBOT ${g.outcome==='win'?'WIN':'LOSS'}</div><div class="copy"><div class="vs">RBot <i>vs</i> <span></span></div><div class="facts"><span>${d.toISOString().slice(11,16)}</span><span>Duration ${clock(g.duration)}</span><span>Kills <b>${a?.kills}</b> / <b>${b?.kills}</b></span></div></div>
 <div class="links"><button aria-expanded="false"><svg fill="none" stroke="currentColor" stroke-width="3" viewBox="0 0 20 20"><path d="M3 18V9m7 9V2m7 16V6"/></svg>Stats</button>${g.view?'<a class="watch" target="_blank" rel="noopener" href="/bot/watch?game='+g.id+'">▶ Watch 4D</a>':''}</div>`
 row.querySelector('.vs span').textContent=g.opponent
 if(!a)row.querySelectorAll('.facts span:not(:first-child)').forEach(e=>e.remove())
 
 const tag=a&&[g===long?'Longest battle · '+total(g)+' kills':'',g===busy?'Most kills':'',g===big?'Biggest kill lead':''].filter(Boolean)[0]||a&&(g.duration>=3600?'Marathon':g.duration<60?'Blink and you missed it':a?.kills===b?.kills?'Tied on kills':'')
 if(tag)row.querySelector('.vs').append(el('span',tag,'note'))
 const btn=row.querySelector('button')
 if(!g.stats)btn.remove()
 btn.onclick=()=>{
 const on=btn.getAttribute('aria-expanded')==='true'
 closeStats(document)
 if(on)return
 const box=el('div','','detail');row.after(box);btn.setAttribute('aria-expanded','true');show(box,g,g)
 }
 feed.append(row)
 }
 }
 // The recent filter selects the latest ten matching games. Archive records are all-time.
 const recent=games.filter(g=>!filter||g.outcome===filter).slice(0,10)
 const feed=get('feed')
 feed.replaceChildren()
 appendBattles(feed,recent)
 if(!recent.length)feed.append(el('p','No '+(filter?filter==='win'?'wins':'losses':'battles')+' yet.'))

 // Results arrive without a player ID. Group only equivalent display names.
 const groups=new Map()
 for(const g of games){
  const key=g.opponent.trim().normalize('NFC').toLowerCase()
  if(!groups.has(key))groups.set(key,[])
  groups.get(key).push(g)
 }
 const list=get('players')
 const expanded=new Map([...list.querySelectorAll('details.player[open]')].map(d=>[d.dataset.name,d.querySelectorAll('.row').length]))
 list.replaceChildren()
 for(const [key,history] of groups){
  const player=el('details','','player')
  player.dataset.name=key
  const summary=el('summary','','record')
  const name=history[0].opponent, n=history.length
  const wins=history.filter(g=>g.outcome==='win').length
  const rate=Math.round(100*wins/n)+'%'
  const label=el('bdi',name)
  const percent=el('span',rate,'percent')
  const bar=el('i')
  bar.style.setProperty('--rate',rate)
  percent.prepend(bar)
  summary.append(label,el('span',fmt(n)),el('span',fmt(wins),'won'),el('span',fmt(n-wins),'lost'),percent)
  summary.setAttribute('aria-label',name+', '+n+(n===1?' game':' games')+', RBot wins '+wins+', losses '+(n-wins)+', win rate '+rate)
  const box=el('div','','history')
  const rows=el('div')
  const more=el('button','','more')
  let shown=0
  function reveal(count){
   const end=Math.min(n,shown+count)
   const previous=rows.children.length
   appendBattles(rows,history.slice(shown,end))
   const first=rows.children[previous]?.matches('.row')?rows.children[previous]:rows.children[previous+1]
   shown=end
   more.hidden=shown===n
   more.textContent='Show '+Math.min(10,n-shown)+' older '+(n-shown===1?'battle':'battles')+' ↓'
   if(first&&previous){first.tabIndex=-1;first.focus({preventScroll:true})}
  }
  more.onclick=()=>reveal(10)
  box.append(rows,more)
  player.append(summary,box)
  player.ontoggle=()=>{
   if(player.open&&!shown)reveal(10)
   if(!player.open)closeStats(box)
  }
  list.append(player)
  if(expanded.has(key)){
   player.open=true
   reveal(Math.max(10,expanded.get(key)))
  }
 }
 searchPlayers()
}
function closeStats(root){
 root.querySelector('.detail')?.remove()
 root.querySelector('.links button[aria-expanded=true]')?.setAttribute('aria-expanded','false')
}
function searchPlayers(){
 const q=get('search').value.trim().normalize('NFC').toLowerCase()
 const players=get('players').children
 let matches=0
 for(const player of players){
  player.hidden=!player.dataset.name.includes(q)
  if(player.hidden)closeStats(player)
  else matches++
 }
 get('count').textContent=(q?matches+' of ':'')+players.length+(players.length===1?' player':' players')
 get('empty').hidden=matches>0||!q
 document.querySelector('.columns').hidden=!matches
}
get('search').oninput=searchPlayers
get('clear').onclick=()=>{get('search').value='';searchPlayers();get('search').focus()}
const filters=document.querySelectorAll('.filter button')
for(const b of filters)b.onclick=()=>{
 for(const choice of filters){
  choice.classList.toggle('active',choice===b)
  choice.setAttribute('aria-pressed',choice===b)
 }
 filter=b.value
 render()
}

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
  next.sort((a,b)=>b.date-a.date)
  get('status').textContent=index?'':'Archive temporarily unavailable'
  if(!get('feed').childElementCount||JSON.stringify(next)!==JSON.stringify(games)){const initial=!get('feed').childElementCount
   games=next;render()
   if(initial&&location.hash==='#archive')get('archive').scrollIntoView()
  }
 }catch{get('status').textContent='Results unavailable. Retrying…'}
}
update()
setInterval(()=>{if(!document.hidden&&!document.querySelector('.detail'))update()},60000)
