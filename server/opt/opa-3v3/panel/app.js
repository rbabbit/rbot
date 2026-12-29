'use strict'
const $ = id => document.getElementById(id)
const names = {opa:'Opa 3v3',rb:'RB Useful FFA',rbot:'RBot 1v1'}, seats = {opa:6,rb:4,rbot:1}
const modal=document.querySelector('dialog')
let maps, state, busy=false, online=false, page=0, pending
const labelFor = style => style==='vtol'?'vtol':style==='gatehold'?'flamer+cannon winning bot':style==='original'?'Original':'RBot Learning'
function styleLabel(){return labelFor($('style').value)}
function versionName(id,s=state){return s?.versions?.find(v=>v.id===id)?.name||'Original RBot'}
function versionOptions(s){
 const select=$('botVersion'), previous=select.value
 const signature=JSON.stringify((s.versions||[]).map(v=>[v.id,v.name]))
 if(select.dataset.signature!==signature){
  select.replaceChildren(new Option('Original RBot',''),...(s.versions||[]).map(v=>new Option(v.name,v.id)))
  select.dataset.signature=signature
  select.value=[...select.options].some(o=>o.value===previous)?previous:(s.botVersion||'')
 }
 if(!state||state.botVersion!==s.botVersion||(!state.enabled&&s.enabled))select.value=s.botVersion||''
}
function displayStatus(text){return text||''}
function showStyle(){
 $('styleName').textContent=styleLabel()
 showLearning(state)
 $('styleHelp').textContent=$('style').value==='vtol'?'Holds the line with cannons and mortars. Cobra VTOLs target the enemy base and trucks before patrol.':$('style').value==='gatehold'?'Opens with flamers and cannons. Switches plans against the same player after a loss or four straight wins.':$('style').value==='original-repair'?'Learns attack timing, force allocation, retreat, flanking and base defence.':'Original with separate movement learning. The original files stay protected.'
 preview()
}
$('style').onchange=showStyle
function preview(){
  const key=$('map').value
  $('versionField').hidden=key!=='rbot'
   $('detail').textContent=key==='rbot'?'Slot 1 · '+($('botVersion').value?versionName($('botVersion').value):styleLabel())+'   /   Slot 2 · Human   /   RO_1v1Full_FIX':key==='opa'?'6 players · Fixed teams · 3 vs 3':'4 players · Free for all · VTOLs off'
  if(!maps)return
  const {w,h,bases,terrain:t}=maps[key], canvas=$('terrain'), c=canvas.getContext('2d')
  const ratio=canvas.clientWidth/canvas.clientHeight
  canvas.width=Math.round(400*ratio);canvas.height=400
  const W=canvas.width, H=canvas.height, unit=Math.min((W-48)/w,(H-36)/h)
  c.translate((W-w*unit)/2,(H-h*unit)/2)
  let low=Math.min(...t),span=Math.max(...t)-low
  t.forEach((v,i)=>{
    const z=(v-low)/span, edge=Math.sign(v-(t[i-w]??v))+Math.sign(v-(t[i-1]??v))
    const shade=Math.floor(24+z*62+edge*16+Math.sin(i*187)*4)
    c.fillStyle='rgb('+shade+','+(shade+12)+','+(shade+15)+')'
    c.fillRect(i%w*unit,Math.floor(i/w)*unit,unit+0.6,unit+0.6)
  })
  c.fillStyle='#ffffff20'
  for(let i=0;i<w;i+=12)c.fillRect(i*unit,0,1,h*unit)
  for(let i=0;i<h;i+=12)c.fillRect(0,i*unit,w*unit,1)
  for(const [x,y,num] of bases){
    c.beginPath();c.arc(x*unit,y*unit,17,0,Math.PI*2)
    c.fillStyle=key==='opa'?(num<3?'#73dfff':'#ffb443'):['#ffb443','#73dfff','#76e1b1','#ff8795'][num]
    c.strokeStyle='#080a0f';c.lineWidth=5;c.stroke();c.fill()
    c.textAlign='center';c.font='bold 23px monospace';c.fillStyle='#111';c.fillText(key==='rbot'?num+1:num,x*unit,y*unit+8)
  }
}
const stamp=t=>t?new Date(t*1000).toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}):'—'
function el(tag,s,css=''){const node=document.createElement(tag);node.textContent=s;node.className=css;return node}
function buttons(){
  const lock=busy||!online||!state||state.rooms.some(r=>r.phase==='closing')
  $('style').disabled=!online||!state||state.player.active||state.rooms.length>0||state.enabled||($('map').value==='rbot'&&!!$('botVersion').value)
  $('botVersion').disabled=!online||!state||state.player.active||state.rooms.length>0||state.enabled
  $('host').disabled=lock||state.player.active||(state.enabled&&state.selected===$('map').value&&($('map').value!=='rbot'||(state.botVersion||'')===$('botVersion').value))
  $('scan').disabled=lock||state.player.scanning||state.player.active
  $('leave').disabled=busy||!online||!state?.player.active||state.player.phase==='Stopping'
  for(const b of document.querySelectorAll('#pcRows button'))b.disabled=lock||!!b.dataset.blocked
  $('stop').disabled=lock||!state.enabled
  $('kill').disabled=lock||!state.rooms.length
  $('prev').disabled=lock||!page
  $('next').disabled=lock||(page+1)*10>=state.hosted
}
function countdown(){
  if(!state||!online)return
  const left=Math.max(0,Math.ceil(state.retry-Date.now()/1000))
  const clock=Math.floor(left/60)+'m '+String(left%60).padStart(2,'0')+'s'
  $('notice').textContent=state.evaluation?'Empty lobby paused for one private test.':state.retry?
    (left?'Lobby cooldown · '+clock+' remaining. '+(state.enabled?'Automatic retry at ':'Hosting off. Available at ')+
      new Date(state.retry*1000).toLocaleTimeString('en-GB')+'.':state.enabled?'Checking lobby registration…':''):''
}
setInterval(countdown,1000)
function showLearning(s){
 const m=s?.movement?.[$('style').value]
 $('learning').textContent=m?.games===undefined?'':('Movement · '+m.learned+' of '+m.games+' games with training data · '+(m.testing?'Private test '+m.played+'/8':m.last)+(m.queued?' · '+m.queued+' queued':'')+(m.sample?' · Last '+m.sample.mode+' game · '+m.sample.windows+' observations · '+m.sample.areas.join(', '):''))
}
function render(s){
  versionOptions(s)
  if(state?.selected!==s.selected){$('map').value=s.selected;preview()}
  const occupied=s.enabled||s.rooms.length||s.player.active
  const reset=!occupied&&(!state||state.enabled||state.rooms.length||state.player.active)
  if(reset)$('style').value=s.style==='vtol'?'vtol':'original-repair'
  if((s.enabled&&s.selected==='rbot')||s.rooms.some(r=>r.key==='rbot'))$('style').value=s.style
  if(s.player.active&&s.player.target)$('style').value=s.player.target.startsWith('vtol · ')?'vtol':s.player.target.startsWith(labelFor('gatehold'))?'gatehold':s.player.target.startsWith('Original')?'original':'original-repair'
  if(!state||occupied||reset)showStyle()
  state=s;online=true;showLearning(s)
  $('link').textContent='VPS connected';$('link').className='live'
  $('mode').textContent=s.evaluation?'RBot · Private evaluation':s.enabled?'Auto-hosting · '+names[s.selected]:'Auto-hosting off'
  countdown()
  playerView(s)
  $('rooms').replaceChildren(...[2181,2182].map((port,i)=>{
    const r=s.rooms.find(x=>x.port===port),card=el('article','',r?'':'idle'),top=el('div','')
    const phase=r?.phase==='waiting'&&!r.registered?'opening':r?.phase
    top.append(el('span','Slot 0'+(i+1),'slot'),el('strong',({playing:'In game',waiting:'In lobby',opening:'Opening',loading:'Loading',closing:'Closing'})[phase]||'Idle',r?.registered?'live':''))
    card.append(top,el('h3',r?names[r.key]+(r.key==='rbot'?' · '+(r.botVersion?versionName(r.botVersion,s):labelFor(s.style)):''):'Available'),el('p',r?
      (r.players??'–')+' / '+seats[r.key]+(r.key==='rbot'?' human · RBot':' players')+(phase==='waiting'?' · '+r.ready+' ready':'')+' · '+r.spectators+' spectating':
      s.evaluation?'RBot will rehost automatically. Stop hosting to cancel.':s.enabled?'Reserved for the next lobby.':'Hosting is off.'))
    return card
  }))
  for(const k of ['played','hosted'])$(k).textContent=s[k]
  $('record').textContent='RBot · '+s.rbot.wins+' wins · '+s.rbot.losses+' losses'
  $('games').replaceChildren(...s.history.map(g=>{
    let tr=el('tr','')
    tr.append(el('td',names[g.map]),el('td',stamp(g.hosted)),el('td',stamp(g.played)),el('td',g.result||(g.played?'In game':'In lobby'),g.closed?'':'live'))
    if(g.map==='rbot'){
      if(g.botVersion)tr.cells[0].append(el('div',versionName(g.botVersion,s),'names'))
      if(g.names?.[1])tr.cells[0].append(el('div','vs '+g.names[1],'names'))
      if(g.winners===1||g.winners===2){
        tr.cells[3].textContent=g.winners===1?'RBot won':'RBot lost'
        tr.cells[3].className=g.winners===1?'live':'loss'
      }else if(g.played&&g.result==='Finished')tr.cells[3].textContent='No decision'
    }else if(g.names?.length){
      const names=el('div','','names')
      const won=g.names.filter((_,i)=>g.winners & (1<<i))
      const rest=g.names.filter((_,i)=>!(g.winners & (1<<i)))
      if(won.length)names.append(el('div',(won.length===1?'Winner · ':'Winners · ')+won.join(' · '),'live'))
      names.append(el('div',rest.join(' · ')))
      names.setAttribute('aria-label','Players')
      tr.cells[0].append(names)
    }
    return tr
  }))
  $('range').textContent=s.hosted?(1+10*page)+'–'+(10*page+s.history.length)+' of '+s.hosted:'No public games yet'
}
async function refresh(data,target=page){
  if(busy)return
  busy=true;buttons()
  try{
    const res=await fetch(data?'/lobby/control':'/lobby/status?page='+target,data?{
      method:'POST',headers:{'Content-Type':'application/json','X-Lobby-Control':'1'},body:JSON.stringify(data)}:{})
    if(res.status===409){setTimeout(()=>refresh(),0);alert('Game availability changed. Refresh the games and check both modes.');return}
    if(!res.ok)throw Error()
    const result=await res.json()
    page=target;render(result)
    if(result.rooms.some(r=>r.phase==='closing'))setTimeout(()=>refresh(),650)
  }catch{
    online=false;$('link').textContent='Disconnected';$('link').className=''
    $('notice').textContent='Cannot verify the current state. Retrying…'
  }finally{busy=false;buttons()}
}
function action(a){
  const key=$('map').value
  pending={action:a,key,style:$('style').value,botVersion:key==='rbot'?$('botVersion').value:undefined,version:state.version,confirm:a==='kill'}
  if(a==='host'&&!state.enabled)return refresh(pending,0)
  $('question').textContent=a==='kill'?'Kill all hosts?':a==='stop'?'Stop hosting?':'Switch to '+names[key]+'?'
  $('warning').textContent=a==='kill'?'Both slots will shut down immediately, including full lobbies and live matches. Hosting will stay off.':
    'Any waiting lobby will close and its players will disconnect. Matches underway will continue. '+(a==='stop'?'No new lobbies will open.':'The selected map will open as soon as a slot is available.')
  $('confirm').textContent=a==='kill'?'Kill all hosts':a==='stop'?'Stop hosting':'Switch map'
  modal.showModal()
}
for(const a of ['host','stop','kill'])$(a).onclick=()=>action(a)
$('cancel').onclick=()=>modal.close()
$('confirm').onclick=()=>{modal.close();refresh(pending,0)}
$('prev').onclick=()=>refresh(null,page-1)
$('next').onclick=()=>refresh(null,page+1)
$('map').onchange=()=>{preview();buttons()}
$('botVersion').onchange=()=>{preview();buttons()}
new ResizeObserver(preview).observe($('terrain'))
fetch('/lobby/maps.json').then(r=>r.json()).then(m=>{maps=m;preview()})


let lastScan=0, drawn=''
function requestPlayer(action,key='rbot'){
 if(busy||!online||!state)return
 if(action==='join'&&(!confirm('Join as RBot using '+styleLabel()+'? Confirm the host allows bots. RBot will ready up and play automatically.')))return
 if(action==='leave'&&!confirm('Disconnect RBot from this game?'))return
 refresh({action,key,style:$('style').value,version:state.version})
}
function playerView(s){
 const p=s.player, blocked=s.enabled||s.rooms.length>0
 $('pilotStatus').textContent='VPS · '+(blocked?'Hosting':p.phase)
 $('pilotStatus').className=p.active?'live':''
 $('target').textContent=displayStatus(p.target)||'Join as RBot'
 $('pilotNote').textContent=blocked?'Stop hosting and wait for all matches to finish before joining.':displayStatus(p.note)
 if(p.active)$('mode').textContent='Hosting locked while RBot is active'
 $('listTime').textContent=p.checked?'Updated '+new Date(p.checked*1000).toLocaleTimeString():''
 const stale=!p.checked
 const token=JSON.stringify([p.checked,p.scanning,p.error,p.active,blocked,stale,p.note])
 if(token===drawn)return
 drawn=token
 const rows=$('pcRows')
 rows.replaceChildren()
 if(p.active)return
 if(p.error||!p.rows.length){
  rows.append(el('div',p.error||(p.scanning||!p.checked?'Looking for games…':'No public games listed.'),'pcrow'))
  return
 }
 for(const r of p.rows){
  const d=el('div','','pcrow'), label=el('div',''),b=el('button',r.reason||'Join & play')
  label.append(el('b',r.name),el('p',r.map+' · '+r.players+' · '+r.host))
  b.dataset.blocked=r.reason||((blocked||p.scanning||stale)?'yes':'')
  b.disabled=true
  b.onclick=()=>requestPlayer('join',r.id)
  d.append(label,b);rows.append(d)
 }
}
$('leave').onclick=()=>requestPlayer('leave')
$('scan').onclick=()=>requestPlayer('scan')
async function pollPanel(){
 if(modal.open||document.hidden||busy)return
 await refresh()
 if(!online||state.player.active||state.player.scanning)return
 if(Date.now()-lastScan>25000){
  lastScan=Date.now();requestPlayer('scan')
 }
}
pollPanel()
setInterval(pollPanel,3000)
