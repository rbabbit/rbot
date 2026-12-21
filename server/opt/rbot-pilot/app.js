'use strict'
const $ = id => document.getElementById(id)
const names = {opa:'Opa 3v3',rb:'RB Useful FFA',rbot:'RBot 1v1'}, seats = {opa:6,rb:4,rbot:1}
const modal=document.querySelector('dialog')
let maps, state, busy=false, online=false, page=0, pending
function preview(){
  const key=$('map').value
  $('detail').textContent=key==='rbot'?'Slot 1 · RBot   /   Slot 2 · Human   /   RO_1v1Full_FIX':key==='opa'?'6 players · Fixed teams · 3 vs 3':'4 players · Free for all · VTOLs on'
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
  $('host').disabled=lock||(state.enabled&&state.selected===$('map').value)
  $('stop').disabled=lock||!state.enabled
  $('kill').disabled=lock||!state.rooms.length
  $('prev').disabled=lock||!page
  $('next').disabled=lock||(page+1)*10>=state.hosted
}
function countdown(){
  if(!state||!online)return
  const left=Math.max(0,Math.ceil(state.retry-Date.now()/1000))
  const clock=Math.floor(left/60)+'m '+String(left%60).padStart(2,'0')+'s'
  $('notice').textContent=state.retry?
    (left?'Lobby cooldown · '+clock+' remaining. '+(state.enabled?'Automatic retry at ':'Hosting off. Available at ')+
      new Date(state.retry*1000).toLocaleTimeString('en-GB')+'.':state.enabled?'Checking lobby registration…':''):''
}
setInterval(countdown,1000)
function render(s){
  if(state?.selected!==s.selected){$('map').value=s.selected;preview()}
  state=s;online=true
  $('link').textContent='VPS connected';$('link').className='live'
  $('mode').textContent=s.enabled?'Auto-hosting · '+names[s.selected]:'Auto-hosting off'
  countdown()
  $('rooms').replaceChildren(...[2181,2182].map((port,i)=>{
    const r=s.rooms.find(x=>x.port===port),card=el('article','',r?'':'idle'),top=el('div','')
    const phase=r?.phase==='waiting'&&!r.registered?'opening':r?.phase
    top.append(el('span','Slot 0'+(i+1),'slot'),el('strong',({playing:'In game',waiting:'In lobby',opening:'Opening',loading:'Loading',closing:'Closing'})[phase]||'Idle',r?.registered?'live':''))
    card.append(top,el('h3',r?names[r.key]:'Available'),el('p',r?
      (r.players??'–')+' / '+seats[r.key]+(r.key==='rbot'?' human · RBot':' players')+(phase==='waiting'?' · '+r.ready+' ready':'')+' · '+r.spectators+' spectating':
      s.enabled?'Reserved for the next lobby.':'Hosting is off.'))
    return card
  }))
  for(const k of ['played','hosted'])$(k).textContent=s[k]
  $('record').textContent='RBot · '+s.rbot.wins+' wins · '+s.rbot.losses+' losses'
  $('games').replaceChildren(...s.history.map(g=>{
    let tr=el('tr','')
    tr.append(el('td',names[g.map]),el('td',stamp(g.hosted)),el('td',stamp(g.played)),el('td',g.result||(g.played?'In game':'In lobby'),g.closed?'':'live'))
    if(g.map==='rbot'){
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
    if(res.status===409){setTimeout(()=>refresh(),0);alert('The host state changed. Check the current slots and try again.');return}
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
  pending={action:a,key,version:state.version,confirm:a==='kill'}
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
new ResizeObserver(preview).observe($('terrain'))
fetch('/lobby/maps.json').then(r=>r.json()).then(m=>{maps=m;preview()})
refresh()
setInterval(()=>{if(!modal.open&&!document.hidden)refresh()},5000)
;(()=>{
 let version,rendered,choices=[],busyPC=false
 async function send(action,id){
  if(busyPC)return
  if(action==='join'&&!confirm('Join this multiplayer game as RBot? Only continue where the host allows bots. The PC will automatically ready up and play.'))return
  busyPC=true
  try{
   const r=await fetch('/lobby/pilot',{method:'POST',headers:{'Content-Type':'application/json','X-Lobby-Control':'1'},body:JSON.stringify({action,id,version})})
   if(!r.ok)throw Error()
   $('pilotNote').textContent='Request sent to PC…'
  }catch{$('pilotNote').textContent='The game list changed. Refresh and try again.'}
  finally{busyPC=false;poll()}
 }
 async function poll(){
  if(busyPC||document.hidden)return
  try{
   const res=await fetch('/lobby/pilot',{cache:'no-store'})
   if(!res.ok)throw Error()
   const d=await res.json()
   version=d.version
   const active=d.phase!=='offline', ready=d.phase==='idle'&&!d.pending
   $('pilotStatus').textContent=active?'PC · '+d.phase:'PC offline'
   $('pilotStatus').className=active?'live':''
   $('pilotNote').textContent=d.pending?'Sending to PC…':d.note
   $('scanPC').disabled=!(ready||d.phase==='paused')
   $('pausePC').disabled=!active||d.phase==='paused'
   choices=d.rows.filter(r=>!r.reason)
   $('anyPC').disabled=!ready||!choices.length
   if(rendered!==version+ready){
    rendered=version+ready
    $('pcRows').replaceChildren(...d.rows.map((r,i)=>{
     const div=document.createElement('div'),img=document.createElement('img'),btn=document.createElement('button')
     div.className='pcrow';img.src='data:image/png;base64,'+r.pic;img.alt='Warzone lobby listing '+(i+1)
     btn.textContent=r.reason||'Join & play';btn.disabled=!ready||!!r.reason
     btn.onclick=()=>send('join',r.id);div.append(img,btn);return div
    }))
   }
  }catch{
   $('pilotStatus').textContent='PC unavailable';$('pilotStatus').className=''
   $('pcRows').replaceChildren();rendered=null
   for(const k of ['scanPC','pausePC','anyPC'])$(k).disabled=true
  }
 }
 $('scanPC').onclick=()=>send('scan')
 $('pausePC').onclick=()=>send('pause')
 $('anyPC').onclick=()=>{if(choices.length&&confirm('Choose one game at random? Continue only if all eligible hosts allow bots.'))send('join',choices[Math.floor(Math.random()*choices.length)].id)}
 poll();setInterval(poll,4500)
})()
