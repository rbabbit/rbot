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
// Match dates are UTC start times. A null selection follows today across midnight.
const secondsPerDay=86400
const utcToday=()=>Math.floor(Date.now()/1000/secondsPerDay)
const matchDay=g=>Math.floor(g.date/secondsPerDay)
let today=null,selected=null,days=[]

function goDay(direction){
 const target=days[days.indexOf(selected??today)+direction]
 if(target===undefined)return
 selected=target===today?null:target
 render()
 get('day-title').focus({preventScroll:true})
 get('recent').scrollIntoView({block:'start'})
}
get('older').onclick=()=>goDay(1)
get('newer').onclick=()=>goDay(-1)

function render(){
 today=utcToday()
 // Today stays available when empty. Skip older dates that have no published games.
 days=[...new Set([today,...games.map(matchDay).filter(d=>d<=today)])].sort((a,b)=>b-a)
 if(selected!==null&&!days.includes(selected))selected=null
 const current=selected??today
 const daily=games.filter(g=>matchDay(g)===current)
 const position=days.indexOf(current)
 const date=new Date(current*secondsPerDay*1000)
 const label=dates.format(date)
 if(get('day').dateTime!==date.toISOString().slice(0,10)){
  get('feed').replaceChildren()
  get('day').dateTime=date.toISOString().slice(0,10)
  get('day').textContent=label
  get('day-title').textContent=label+'   /   UTC'
 }
 get('pager').hidden=false
 get('day-title').hidden=false
 get('newer').disabled=position===0
 get('older').disabled=position===days.length-1
 get('empty-text').textContent=daily.length?'No matching battles on this date.':'No battles today yet.'
 get('clear').hidden=!daily.length
 const w=daily.filter(g=>g.outcome==='win').length,losses=daily.length-w
 const rate=daily.length?Math.round(100*w/daily.length)+'%':'—'
 get('score').innerHTML=[daily.length+(daily.length===1?' battle':' battles'),w+(w===1?' win':' wins'),losses+(losses===1?' loss':' losses'),rate+' win rate'].map(s=>s.replace(/^[0-9%—]+/,'<strong>$&</strong>')).join('<i>/</i>')

const total=g=>g.players[0].kills+g.players[1].kills
const most=f=>games.filter(g=>g.players).reduce((a,b)=>a&&f(a)>=f(b)?a:b,null)
const long=most(g=>g.duration),busy=most(total),big=most(g=>g.players[0].kills-g.players[1].kills)


 function matchRow(g){
 const d=new Date(g.date*1000)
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
 return row
 }

 // The public feed has display names only. Its newest-first order also orders the groups.
 const groups=new Map()
 const query=normalise(get('search').value)
 for(const g of daily){
  const key=normalise(g.opponent)
  if((filter&&g.outcome!==filter)||!key.includes(query))continue
  if(!groups.has(key))groups.set(key,[])
  groups.get(key).push(g)
 }
 const feed=get('feed')
 const open=new Map([...feed.querySelectorAll('.history:not([hidden])')].map(box=>[box.dataset.key,box.querySelectorAll('.row').length]))
 feed.replaceChildren()
 get('empty').hidden=groups.size!==0
 let id=0
 for(const [key,matches] of groups){
  const latest=matches[0],n=matches.length
  const row=matchRow(latest)
  feed.append(row)
  if(n===1)continue

  const toggle=el('button','','toggle')
  const kind=filter==='win'?'wins':filter==='loss'?'losses':'battles'
  const count=fmt(n)+' '+kind
  const name=row.querySelector('.vs span')
  name.replaceWith(toggle)
  toggle.append(name,el('span',count,'count'))
  toggle.setAttribute('aria-label',latest.opponent+', '+count+', previous results')
  const box=el('div','','history')
  box.id='history-'+(++id)
  box.dataset.key=key
  toggle.setAttribute('aria-controls',box.id)
  feed.append(box)
  let shown=1
  const more=el('button','','more')
  const rows=el('div')
  const wins=matches.filter(g=>g.outcome==='win').length
  if(!filter){
   const record=el('div','','record')
   record.append(el('strong','RBot record'),el('span',wins+(wins===1?' win':' wins'),'won'),
    el('span',(n-wins)+(n-wins===1?' loss':' losses'),'lost'),el('span',Math.round(100*wins/n)+'% win rate'))
   box.append(record)
  }
  box.append(rows,more)
  function reveal(amount){
   const end=Math.min(n,shown+amount)
   let first
   for(;shown<end;shown++){
    const g=matches[shown],older=matchRow(g)
    rows.append(older)
    if(!first)first=older
   }
   more.hidden=shown>=n
   more.textContent='Show '+Math.min(n-shown,10)+' older '+(n-shown===1?'battle':'battles')+' ↓'
   return first
  }
  more.onclick=()=>{
   const first=reveal(10)
   if(first){first.tabIndex=-1;first.focus({preventScroll:true})}
  }
  function expand(on){
   toggle.setAttribute('aria-expanded',String(on))
   box.hidden=!on
   if(on&&shown===1)reveal(Math.max(10,open.get(key)||0))
   if(!on)closeStats(box)
  }
  toggle.onclick=()=>expand(box.hidden)
  expand(open.has(key))
 }
}
function normalise(s){return s.trim().normalize('NFC').toLowerCase()}
const dates=new Intl.DateTimeFormat('en-GB',{timeZone:'UTC',day:'numeric',month:'long',year:'numeric'})

function closeStats(root){
 root.querySelector('.detail')?.remove()
 root.querySelector('.links button[aria-expanded=true]')?.setAttribute('aria-expanded','false')
}
get('search').oninput=render
get('clear').onclick=()=>{
 get('search').value=''
 document.querySelector('.filter button[value=""]').click()
 get('search').focus()
}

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
  if(!today||today!==utcToday()||JSON.stringify(next)!==JSON.stringify(games)){
   const initial=!today
   games=next;render()
   if(initial&&location.hash==='#archive')get('recent').scrollIntoView()
  }
 }catch{get('status').textContent='Results unavailable. Retrying…'}
}
update()
setInterval(()=>{if(!document.hidden&&!document.querySelector('.detail'))update()},60000)
