// A compact, optional disclosure inside the original reported-activity view.
const valid = /^[a-f0-9]{32}$/;
const element=(tag,text,cls='')=>{
  const node=document.createElement(tag);
  if(text!=null)node.textContent=text;
  if(cls)node.className=cls;
  return node;
};
function button(label,action){
  const node=element('button',label,'ca-period');
  node.type='button';
  node.addEventListener('click',action);
  return node;
}
async function read(path,signal){
  const response=await fetch('/players/'+path,{signal,credentials:'omit',cache:'no-store'});
  if(!response.ok)throw Error('Report unavailable');
  return response.json();
}
function styles(){
  if(document.getElementById('report-style'))return;
  const link=document.createElement('link');
  link.id='report-style';
  link.rel='stylesheet';
  link.href='/player-history.css';
  document.head.append(link);
}
function details(panel,{battle,researchLabels}){
  const players=battle.participants||[];
  panel.replaceChildren();
  if(battle.missionsCompleted)panel.append(element('p',battle.missionsCompleted+' missions completed'));
  if(!players.length){panel.append(element('p','No individual player statistics were recorded for this session.'));return;}
  const table=element('table'),research=element('div',null,'history-tech');
  const heads=table.createTHead().insertRow();
  const gained=players.every(p=>p.researchDuringMatchCount!=null);
  for(const label of ['Player','Kills','Lost','Built',gained?'Tech gained':players.every(p=>p.researchDuringMatchCount==null)?'Known tech':'Tech']){
    const th=element('th',label);th.scope='col';heads.append(th);
  }
  const body=table.createTBody();
  let bot=0,human=1;
  const controls=[];
  function choose(p,label,index){
    controls.forEach((control,i)=>control.setAttribute('aria-pressed',String(i===index)));
    const topics=p.researchDuringMatch??p.researchCompleted;
    const facts=[['Structures built',p.structuresBuilt],['Destroyed',p.structuresDestroyed],['Lost',p.structuresLost]].filter(a=>a[1]!=null);
    research.replaceChildren();
    if(facts.length)research.append(element('p',facts.map(a=>a.join(' ')).join(' · ')));
    research.append(element('strong',label+(p.researchDuringMatch?' · Tech gained':' · Known tech')));
    if(!topics?.length){research.append(element('p',topics?'None recorded':'Research breakdown unavailable'));return;}
    const names=topics.map(id=>researchLabels?.[id]||id);
    const list=element('p',names.slice(0,4).join(' · '));research.append(list);
    if(names.length>4){
      let expanded=false;
      const more=button('Show '+names.length+' topics',()=>{
        expanded=!expanded;
        list.textContent=(expanded?names:names.slice(0,4)).join(' · ');
        more.textContent=expanded?'Show fewer':'Show '+names.length+' topics';
        more.setAttribute('aria-expanded',String(expanded));
      });
      research.append(more);
    }
    if(names.length<(p.researchDuringMatchCount??p.researchCount))research.append(element('p','Some topic names are unavailable.'));
  }
  players.forEach((p,i)=>{
    const label=p.side==='local'?'Player 1 · Human':p.side==='bot'?'Bot '+(++bot):'Player '+(++human);
    const row=body.insertRow();
    const control=button(label,()=>choose(p,label,i));
    controls.push(control);
    row.insertCell().append(control);
    for(const value of [p.unitKills,p.unitsLost,p.unitsBuilt,p.researchDuringMatchCount??p.researchCount])row.insertCell().textContent=value??'—';
  });
  const wrapper=element('div',null,'history-score');wrapper.append(table);
  panel.append(wrapper,research);
  controls[Math.max(0,players.findIndex(p=>p.side==='local'))].click();
}
export function historyList(panel,{mode,range,signal,labels,map,format,cursor}){
  styles();
  panel.classList.add('history-list');
  const query=new URLSearchParams({history:'1',limit:'12',from:range.from,to:range.to});
  if(mode)query.set('mode',mode);
  if(map)query.set('map',map);
  async function load(before){
    if(valid.test(before))query.set('before',before);else query.delete('before');
    panel.replaceChildren(element('p','Loading battle reports…'));
    try{
      const data=await read('battles.json?'+query,signal);
      if(signal.aborted)return;
      panel.replaceChildren();
      if(!data.battles.length)panel.append(element('p','No individual reports for this period. Older totals may include sessions without details.'));
      for(const r of data.battles){
        if(!valid.test(r.id)||!Object.hasOwn(labels,r.mode))continue;
        const item=element('details'),head=element('summary'),body=element('div',null,'history-detail');
        const status=r.interrupted?'Interrupted':({win:'Victory',loss:'Defeat',draw:'Draw',finished:'Finished',left:'Left early'})[r.result]||'Unknown';
        const meta=[r.day,!mode&&labels[r.mode],r.difficulty&&r.difficulty!=='unknown'&&r.difficulty,r.level&&'Level '+r.level,r.resumed&&'Resumed',r.partial&&'Partial'].filter(Boolean);
        const duration=r.engineSeconds!=null?format(r.engineSeconds,1):format(r.seconds,1)+' active';
        head.append(element('strong',r.map),element('span',meta.join(' · ')),element('span',duration),element('span',status));
        item.append(head,body);panel.append(item);
        const expand=async()=>{
          if(!item.open||body.childElementCount)return;
          body.replaceChildren(element('p','Loading player details…'));
          try{
            const payload=await read('battle.json?history=1&id='+r.id,signal);
            if(signal.aborted)return;
            if(payload.battle.id!==r.id||payload.battle.mode!==r.mode)throw Error('Wrong battle');
            details(body,payload);
          }catch(e){
            if(!signal.aborted)body.replaceChildren(button('Retry player details',()=>{body.replaceChildren();expand();}));
          }
        };
        item.addEventListener('toggle',expand);
      }
      if(before)panel.append(button('Latest reports',()=>load()));
      if(valid.test(data.nextCursor))panel.append(button('Older reports',()=>load(data.nextCursor)));
      panel.append(element('p','Results refer to the reporting player. A dash means no data was recorded. Tech gained may include grants.','ca-note'));
    }catch(e){
      if(!signal.aborted)panel.replaceChildren(button('Retry battle reports',()=>load(before)));
    }
  }
  return load(cursor);
}
