(() => {
  'use strict';
  const modes = {campaign:'Campaign','quick-towers':'Tower Rush',ffa:'Single Player',towers:'Tower Defence','maze-escort':'Tower Run',challenge:'Challenge',maps:'Maps',survival:'Survival','crystal-skirmish':'Crystal Skirmish',duel:'1v1 Duel',multiplayer:'Multiplayer'};
  const outcomes = {win:'Victory',loss:'Defeat',draw:'Draw',finished:'Finished · outcome unavailable',left:'Left early'};
  const idPattern = /^[a-f0-9]{32}$/;
  const apiPrefix=document.body.dataset.playerApiPrefix==='/qa/fixtures'?'/qa/fixtures':'';
  const routePrefix=document.body.dataset.playerRoutePrefix==='/qa/fixtures'?'/qa/fixtures':'';
  const nf = new Intl.NumberFormat('en-GB');
  const number = v => typeof v === 'number' && Number.isFinite(v) && v >= 0;
  const value = v => number(v) ? nf.format(v) : 'Unavailable';
  const node = (tag, cls='', text) => {const n=document.createElement(tag);n.className=cls;if(text!==undefined)n.textContent=text;if(text==='Unavailable')n.classList.add('ph-unavailable-value');return n;};
  const link = (label,url,cls='') => {const a=node('a',cls,label);a.href=url;return a;};
  const modeLabel = key => modes[key] || 'Warzone 2100';
  const safeMap = v => typeof v === 'string' && v.length <= 160 && !/[a-f0-9]{64}|[a-f0-9]{8}-[a-f0-9-]{27,}/i.test(v) ? v : 'Unknown map';
  const duration = seconds => {if(!number(seconds))return 'Unavailable';const s=Math.floor(seconds),h=Math.floor(s/3600),m=Math.floor(s%3600/60);return h?`${h}h ${m}m ${s%60}s`:m?`${m}m ${s%60}s`:`${s}s`;};
  const aggregateDuration = (seconds,sessions) => number(sessions)&&sessions>0?duration(seconds):'Unavailable';
  function classifiedOutcomes(totals) {
    const keys=['wins','losses','draws'],recorded=keys.reduce((sum,key)=>sum+(number(totals[key])?totals[key]:0),0);
    return Object.fromEntries(keys.map(key=>[key,recorded>0&&number(totals[key])?totals[key]:null]));
  }
  const aggregateOutcomeValues = totals => ({...totals,...classifiedOutcomes(totals)});
  function releasedCoverage(mode,data) {
    const version=data?.version||data?.release?.version||data?.releaseVersion;
    const entries=data?.releasedClientCompatibility||data?.coverage||data?.modes||[];
    const rows=Array.isArray(entries)?entries:Object.values(entries);
    const row=rows.find(item=>item?.mode===mode);
    if(typeof version!=='string'||!/^\d+(?:\.\d+){2,3}$/.test(version)||!rows.some(item=>item&&modes[item.mode]))return {available:false,row:null,summary:'Released-client recording coverage is unavailable. Missing reports do not establish that no games were played.',feedNote:'Individual reports depend on the reporting client. Missing reports do not establish that no games were played.'};
    const released=`Released Android ${version}`;
    const legacyOnly=rows.every(item=>item?.detailedReports===false),unreported=rows.filter(item=>item?.startsReported===false).map(item=>modeLabel(item.mode));
    const attributed=rows.filter(item=>item?.reportedMode&&item.reportedMode!==item.mode).map(item=>`${modeLabel(item.mode)} activity is included under ${modeLabel(item.reportedMode)}.`);
    const summary=[legacyOnly?`${released} sends aggregate activity only. It does not supply individual battle reports, distinct outcomes, game clocks, combat or research.`:`${released} supports mode-specific detailed reporting. The fields supplied depend on the mode and observations available. Historical aggregate-only records remain separate.`,unreported.length?`${unreported.join(' and ')} are not recorded by that release.`:'',...attributed].filter(Boolean).join(' ');
    const detailedAvailable=row?row.detailedReports===true:rows.some(item=>item?.detailedReports===true);
    let feedNote=detailedAvailable?`Detailed reporting depends on supplied observations. Historical aggregate-only activity has no individual battle pages. Missing reports do not establish that no games were played.`:`${released} does not supply individual battle reports. Clients with detailed reporting have separate recording coverage.`;
    if(row?.startsReported===false)feedNote=`${released} does not report ${modeLabel(mode)} activity. Missing reports are a coverage gap, not evidence of no play. Other client versions have separate recording coverage.`;
    else if(row?.reportedMode&&row.reportedMode!==mode)feedNote=`${released} records ${modeLabel(mode)} activity under ${modeLabel(row.reportedMode)}, using a generic downloaded-map label. Those older aggregate rows cannot be reclassified as this mode.`;
    else if(mode==='ffa'&&rows.some(item=>item?.mode==='maps'&&item.reportedMode==='ffa'))feedNote=`${released} includes downloaded Maps games under Single Player. Its aggregate summaries do not identify a downloaded battlefield or provide individual reports.`;
    else if(row?.currentEntry==='retained-hidden-submode')feedNote=`Duel is a retained submode without a current Home shortcut. ${released} ${row.detailedReports===true?'can supply detailed reports through that retained path when reported.':'can send legacy summaries through that retained path, but supplies no individual battle reports.'}`;
    return {available:true,version,row,summary,feedNote};
  }
  function aggregateStarts(starts,mode,data) {
    const row=releasedCoverage(mode,data).row;
    if(starts===0&&(row?.startsReported===false||row?.reportedMode&&row.reportedMode!==mode))return 'Unavailable';
    return value(starts);
  }
  const utcDay = () => new Date().toISOString().slice(0,10);
  function timeStamp(iso) {const d=new Date(iso);return iso && !Number.isNaN(d.getTime())?new Intl.DateTimeFormat('en-GB',{dateStyle:'medium',timeStyle:'short',hourCycle:'h23',timeZone:'UTC'}).format(d)+' UTC':'Receipt time unavailable';}
  async function json(path, signal) {const endpoint=/^\/(?:api\/players|players\/(?:battles|battle)\.json)(?:\?|$)/.test(path)?apiPrefix+path:path;const res=await fetch(endpoint,{signal,headers:{Accept:'application/json'},credentials:'omit'});if(!res.ok){const e=new Error('Public data unavailable');e.status=res.status;throw e;}return res.json();}
  const mapLinks = json('/data/map-links.json').then(d=>Array.isArray(d)?d:d.records||d.maps||[]).catch(()=>[]);
  const researchLinks = json('/data/research-links.json').then(d=>d.byMode||{}).catch(()=>({}));
  const releasedClient = json('/data/released-client.json').catch(()=>null);
  function mapInfo(rows, mode, name) {
    if(!modes[mode] || ['maps','multiplayer'].includes(mode) || !name || /^(unknown|custom|downloaded|online) map$/i.test(name))return null;
    const found=rows.filter(r=>Array.isArray(r.telemetryAliases?.[mode]) && r.telemetryAliases[mode].includes(name));
    return found.length===1?found[0]:null;
  }
  function mapArt(info, name) {
    const fig=node('figure','ph-map-art');
    const missing=node('span','ph-preview-missing','Preview unavailable');fig.append(missing);
    const p=info?.preview?.path;
    if(typeof p==='string' && /^\/?(?:assets|library\/assets)\/[a-zA-Z0-9/_-]+\.(webp|png)$/.test(p)){
      const img=node('img');img.loading='lazy';img.decoding='async';img.alt=`Map-selection preview: ${safeMap(name)}`;img.src=p.startsWith('/')?p:'/library/'+p;
      img.addEventListener('error',()=>{img.remove();missing.hidden=false;},{once:true});missing.hidden=true;fig.append(img);
    }
    return fig;
  }
  function badge(result) {const b=node('span','ph-result',outcomes[result]||'Outcome unavailable');b.dataset.result=Object.hasOwn(outcomes,result)?result:'unknown';return b;}
  function validBattle(b) {return b && typeof b.id==='string' && idPattern.test(b.id) && Object.hasOwn(modes,b.mode) && Object.hasOwn(outcomes,b.result);}
  function status(container,title,description,retry) {
    container.hidden=false;container.replaceChildren(node('strong','',title));if(description)container.append(node('p','',description));
    if(retry){const button=node('button','ph-button','Try again');button.type='button';button.addEventListener('click',retry,{once:true});container.append(button);}
  }
  function table(columns,rows,caption) {
    const wrap=node('div','ph-table-wrap'),t=node('table');if(caption)t.append(node('caption','',caption));
    const head=t.createTHead().insertRow();for(const c of columns){const th=node('th','',c);th.scope='col';head.append(th);}
    const body=t.createTBody();for(const row of rows){const tr=body.insertRow();row.forEach((val,i)=>{const cell=node(i?'td':'th');if(!i)cell.scope='row';if(val instanceof Node)cell.append(val);else cell.textContent=val;tr.append(cell);});}wrap.append(t);return wrap;
  }
  function tiles(entries) {const dl=node('dl','ph-metrics');for(const [label,text] of entries){const group=node('div');group.append(node('dt','',label),node('dd','',text));dl.append(group);}return dl;}
  function timeline(days,mode,released) {
    const section=node('section','ph-chart'),head=node('div','ph-chart-head'),toggle=node('button','ph-chart-toggle','Show foreground time');toggle.type='button';toggle.setAttribute('aria-pressed','false');
    head.append(node('h3','','Daily activity'),toggle);const bars=node('div','ph-bars');bars.setAttribute('aria-hidden','true');
    const dates=node('div','ph-chart-dates');if(days.length)dates.append(node('span','',days[0].date),node('span','',days.at(-1).date));
    const details=node('details');details.append(node('summary','','View daily values'),table(['UTC receipt day','Client starts','End reports','Foreground duration'],days.map(d=>[d.date,aggregateStarts(d.starts,mode,released),value(d.sessions),aggregateDuration(d.seconds,d.sessions)])));
    function draw(isTime){const key=isTime?'seconds':'starts',max=Math.max(1,...days.map(d=>number(d[key])?d[key]:0));bars.replaceChildren(...days.map(d=>{const b=node('div','ph-bar');const starts=aggregateStarts(d.starts,mode,released),available=isTime?number(d.sessions)&&d.sessions>0:starts!=='Unavailable';const amount=available&&number(d[key])?d[key]:0;b.style.setProperty('--amount',`${amount*100/max}%`);b.title=`${d.date}: ${isTime?aggregateDuration(d[key],d.sessions):starts==='Unavailable'?'Client-start reporting unavailable':starts+' recorded client starts'}`;if(!available)b.style.visibility='hidden';return b;}));}
    toggle.addEventListener('click',()=>{const active=toggle.getAttribute('aria-pressed')!=='true';toggle.setAttribute('aria-pressed',String(active));toggle.textContent=active?'Show client starts':'Show foreground time';draw(active);});
    section.append(head,bars,dates,details);draw(false);return section;
  }
  function modeChart(rows,released) {
    const section=node('section','ph-chart');section.append(node('h3','','Activity by mode'));
    const list=node('ol','ph-mode-bars'),max=Math.max(1,...rows.map(r=>number(r.starts)?r.starts:0));
    for(const row of [...rows].sort((a,b)=>(b.starts||0)-(a.starts||0))){if(!modes[row.mode])continue;const li=node('li'),label=link(modeLabel(row.mode),`/modes/${row.mode}/`),bar=node('span','ph-mode-meter');bar.setAttribute('aria-hidden','true');bar.style.setProperty('--amount',`${(row.starts||0)*100/max}%`);const recorded=aggregateStarts(row.starts,row.mode,released);if(recorded==='Unavailable')bar.style.visibility='hidden';li.append(label,bar,node('strong','',recorded));list.append(li);}section.append(list,node('p','ph-note','Recorded client starts, including entries without a later end report. Unreported modes stay unavailable; missing reports do not establish no play.'));return section;
  }
  function outcomeChart(totals) {
    const section=node('section','ph-outcomes');section.append(node('h3','','Reported outcomes'));
    const items=[['wins','Victory','win'],['losses','Defeat','loss'],['draws','Draw','draw'],['finishedUnknown','Finished · outcome unavailable','finished'],['left','Left early','left']];
    const recorded=aggregateOutcomeValues(totals),list=node('dl');for(const [key,label,result]of items){const part=node('div');part.dataset.result=result;part.append(node('dt','',label),node('dd','',value(recorded[key])));list.append(part);}section.append(list);return section;
  }
  async function initHub(hub) {
    const get=key=>hub.querySelector(`[data-pa-${key}]`),periodButtons=[...hub.querySelectorAll('[data-pa-period]')];
    const artData=json('/data/activity-art.json').then(d=>d.byMode||d).catch(()=>({}));
    const fixedMode=Object.hasOwn(modes,hub.dataset.paMode)?hub.dataset.paMode:'';
    let period='today',selected='',data=null,dataPeriod='',catalogue=[],art={},released=null,controller,serial=0,shown=12;
    function readQuery(){const q=new URLSearchParams(location.search);period=['today','yesterday','week'].includes(q.get('period'))?q.get('period'):q.get('days')==='7'?'week':'today';selected=fixedMode||(Object.hasOwn(modes,q.get('mode'))?q.get('mode'):'');}
    function activityUrl(mode=''){const q=new URLSearchParams;if(period!=='today')q.set('period',period);return routePrefix+'/players/'+(mode?'modes/'+mode+'/':'')+(q.size?'?'+q:'');}
    function updateUrl(){history.pushState(null,'',activityUrl(selected));}
    function periodRange(){const end=new Date(utcDay()+'T00:00:00Z');if(period==='yesterday')end.setUTCDate(end.getUTCDate()-1);return {days:period==='week'?'7':'1',date:end.toISOString().slice(0,10)};}
    function controls(){periodButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.paPeriod===period)));get('title').textContent=(selected?modeLabel(selected)+' · ':'')+(period==='week'?'Play reported this week':period==='yesterday'?'Play reported yesterday':'Play reported today');get('maps-title').textContent=selected?`${modeLabel(selected)} battlefields reported`:period==='week'?'Battlefields reported this week':period==='yesterday'?'Battlefields reported yesterday':'Battlefields reported today';get('all').hidden=!selected;get('all').href=activityUrl();const modeSection=get('mode-section'),battlefields=get('battlefields');if(modeSection)modeSection.hidden=Boolean(selected);if(battlefields)battlefields.hidden=!selected;}
    function renderModes(){
      const mount=get('modes');mount.replaceChildren();
      const positive=(data.modes||[]).filter(r=>modes[r.mode]&&((number(r.starts)&&r.starts>0)||(number(r.sessions)&&r.sessions>0))).sort((a,b)=>(b.starts||0)-(a.starts||0)||(b.sessions||0)-(a.sessions||0));
      for(const row of positive){const card=node('article','pa-mode-card'),button=node('a','pa-mode-select'),media=node('span','pa-mode-image'),copy=node('span','pa-mode-copy'),image=art[row.mode];button.href=activityUrl(row.mode);button.setAttribute('aria-label',`Open ${modeLabel(row.mode)} reported activity`);
        if(image&&typeof image.image==='string'&&/^\/(?:assets|library\/assets)\/[a-zA-Z0-9/_-]+\.(webp|png|jpe?g)$/.test(image.image)){const img=node('img');img.src=image.image;img.alt=[modeLabel(row.mode),image.kind==='illustration'?'Promotional illustration':'Gameplay reference',image.caption,image.version?`Version ${image.version}`:''].filter(Boolean).join(' · ');img.title=img.alt;img.loading='lazy';img.decoding='async';media.append(img);}else media.append(node('span','pa-art-missing','Game image unavailable'));
        copy.append(node('strong','',modeLabel(row.mode)),node('span','pa-mode-counts',`${aggregateStarts(row.starts,row.mode,released)} ${row.starts===1?'start':'starts'} · ${value(row.sessions)} ${row.sessions===1?'session report':'session reports'}`));button.append(media,copy);card.append(button);
        const foot=node('div','pa-mode-foot');if(image){const caption=image.kind==='illustration'?'Promotional illustration':['Gameplay reference',image.version?`v${image.version}`:''].filter(Boolean).join(' · ');foot.append(node('p','pa-image-caption',caption));if(typeof image.sourceUrl==='string'&&/^(https:\/\/|\/sources\/#)/.test(image.sourceUrl))foot.append(link('Image source',image.sourceUrl,'pa-source'));}foot.append(link('About '+modeLabel(row.mode),`/modes/${row.mode}/`,'pa-about'));card.append(foot);mount.append(card);
      }
      if(!positive.length)mount.append(node('p','pa-empty','No mode activity was reported for this period.'));
    }
    function renderMaps(){
      const groups=new Map();for(const row of data.maps||[]){if(!modes[row.mode]||(selected&&row.mode!==selected))continue;const name=safeMap(row.map),key=row.mode+'\u0000'+name,g=groups.get(key)||{mode:row.mode,map:name,sessions:0,sessionsKnown:true,seconds:0,secondsKnown:true,difficulties:new Set()};if(number(row.sessions))g.sessions+=row.sessions;else g.sessionsKnown=false;if(number(row.seconds))g.seconds+=row.seconds;else g.secondsKnown=false;if(typeof row.difficulty==='string'&&['easy','medium','hard','insane','online'].includes(row.difficulty))g.difficulties.add(row.difficulty);groups.set(key,g);}
      const rows=[...groups.values()].map(row=>({...row,info:mapInfo(catalogue,row.mode,row.map)})).sort((a,b)=>Number(Boolean(b.info?.preview))-Number(Boolean(a.info?.preview))||a.map.localeCompare(b.map)||a.mode.localeCompare(b.mode));
      const mount=get('maps');mount.replaceChildren();for(const row of rows.slice(0,shown)){const card=node('article','pa-map-card'),copy=node('div','pa-map-copy');card.append(mapArt(row.info,row.map));copy.append(link(modeLabel(row.mode),`/modes/${row.mode}/`,'pa-map-mode'));copy.append(link(row.map,row.info?.url||`/modes/${row.mode}/`,'pa-map-name'));copy.append(node('p','pa-map-count',`${value(row.sessionsKnown?row.sessions:null)} ${row.sessionsKnown&&row.sessions===1?'session report':'session reports'} · ${row.secondsKnown&&row.sessionsKnown?aggregateDuration(row.seconds,row.sessions):'Unavailable'} foreground`));if(row.difficulties.size)copy.append(node('p','pa-map-difficulty',[...row.difficulties].map(v=>v[0].toUpperCase()+v.slice(1)).join(' · ')));card.append(copy);mount.append(card);}
      if(!rows.length)mount.append(node('p','pa-empty',selected?'No battlefield names were reported for this mode in this period.':'No battlefield activity was reported for this period.'));
      get('more').hidden=shown>=rows.length;get('map-note').textContent='Map images require an exact vetted identity. Previewed records appear first, then names alphabetically. These are grouped session reports, not individual games or people currently online.';
    }
    function render(){if(!data)return;controls();const t=data.totals||{},when=period==='today'?'today':period==='yesterday'?'yesterday':'over 7 days';get('pulse').textContent=`${aggregateStarts(t.starts,selected,released)} ${t.starts===1?'start':'starts'} reported ${when} · ${value(t.sessions)} ${t.sessions===1?'session report':'session reports'}`;get('range').textContent=`${data.from} – ${data.to} · UTC report days`;get('updated').textContent=data.generatedAt&&Number.isFinite(new Date(data.generatedAt).getTime())?`Data updated ${timeStamp(data.generatedAt)}`:'Data update time unavailable';if(selected){get('modes').replaceChildren();renderMaps();}else{renderModes();get('maps').replaceChildren();get('more').hidden=true;}const mount=hub.querySelector('[data-released-coverage]');if(mount){const coverage=releasedCoverage(selected,released);mount.replaceChildren(node('h3','','Released client coverage'),node('p','ph-note',coverage.summary),link('Recording sources','/sources/'));}}
    async function load(){controller?.abort();controller=new AbortController();const token=++serial,signal=controller.signal,range=periodRange(),message=get('status');controls();if(data&&dataPeriod!==period){data=null;get('modes').replaceChildren();get('maps').replaceChildren();get('pulse').textContent='';get('range').textContent='';get('updated').textContent='';}message.hidden=Boolean(data);if(!data)message.textContent='Loading reported activity…';get('refresh').disabled=true;hub.setAttribute('aria-busy','true');try{const q=new URLSearchParams(range);if(selected)q.set('mode',selected);const result=await Promise.all([json('/api/players?'+q,signal),mapLinks,artData,releasedClient]);if(signal.aborted||token!==serial)return;[data,catalogue,art,released]=result;dataPeriod=period;render();message.hidden=true;}catch(e){if(signal.aborted||token!==serial)return;message.hidden=false;message.textContent=data?'Activity could not be refreshed. The previous received data is still shown.':'Activity is unavailable. Try Refresh to request the public data again.';}finally{if(token===serial){get('refresh').disabled=false;hub.setAttribute('aria-busy','false');}}}
    for(const button of periodButtons)button.addEventListener('click',()=>{if(period===button.dataset.paPeriod)return;period=button.dataset.paPeriod;shown=12;updateUrl();load();});get('refresh').addEventListener('click',load);get('more').addEventListener('click',()=>{shown+=12;renderMaps();});window.addEventListener('popstate',()=>{readQuery();shown=12;load();});document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')load();});setInterval(()=>{if(document.visibilityState==='visible')load();},60000);readQuery();if(!fixedMode&&selected){location.replace(activityUrl(selected));return;}load();
  }
  async function initDetail(mount) {
    if(routePrefix){const back=mount.querySelector('.ph-back');if(back)back.href=routePrefix+'/players/';}
    const message=mount.querySelector('[data-detail-status]'),content=mount.querySelector('[data-detail-content]'),id=new URLSearchParams(location.search).get('id');
    const detailStatus=(title,description,retry)=>{status(message,title,description,retry);message.firstElementChild.replaceWith(node('h1','',title));};
    if(!idPattern.test(id||'')){detailStatus('Invalid public report link','A battle page requires a public report ID. Return to Player Stats for aggregate activity.');return;}
    try{const [data,catalogue,tech]=await Promise.all([json('/players/battle.json?id='+encodeURIComponent(id)),mapLinks,researchLinks]);const b=data.battle;if(!validBattle(b))throw new Error('Invalid public report');const info=mapInfo(catalogue,b.mode,b.map),hero=node('section','ph-battle-hero'),copy=node('div');
      copy.append(link(modeLabel(b.mode),`/modes/${b.mode}/`,'ph-kicker'),node('h1','',safeMap(b.map)),badge(b.result));
      if(info?.url)copy.append(link('Explore this battlefield',info.url,'ph-map-detail-link'));
      copy.append(node('p','ph-note',b.mode==='multiplayer'?'This anonymous record is one client’s perspective. Several client reports may describe the same online battle.':'An anonymous client report; outcome and counters are the reporting side’s observations.'));
      if(b.resumed)copy.append(node('p','ph-segment','Resumed session · this report may cover one segment of a longer battle.'));hero.append(mapArt(info,b.map),copy);
      content.append(hero,tiles([['Received · UTC',timeStamp(b.reportedAt)],['Recorded game clock',duration(b.engineSeconds)],[b.resumed?'Segment foreground duration':'Foreground duration',duration(b.seconds)],['Difficulty',({easy:'Easy',medium:'Medium',hard:'Hard',insane:'Insane',online:'Online'})[b.difficulty]||'Unavailable']]));
      content.append(node('p','ph-note','Receipt time is when the service received the report. Queued reports can arrive after the battle. Game-clock and foreground values measure different things and are displayed separately.'));
      const people=Array.isArray(b.participants)?b.participants.filter(p=>['local','bot','human'].includes(p.side)&&Number.isInteger(p.slot)):[];
      const side=p=>`${p.side==='local'?'Reporting side':p.side==='bot'?'AI side':'Other human side'} · slot ${p.slot+1}`;
      const combat=node('section','ph-detail-section');combat.append(node('h2','','Combat and production'));
      if(people.length)combat.append(table(['Side','Unit kills','Units lost','Buildings destroyed','Buildings lost','Units built','Buildings built'],people.map(p=>[side(p),...['unitKills','unitsLost','structuresDestroyed','structuresLost','unitsBuilt','structuresBuilt'].map(k=>value(p[k]))]),'Observed counters. Unavailable indicates the client supplied no value; 0 is an observed zero.'));else combat.append(node('p','ph-empty','No participant combat counters were supplied.'));content.append(combat);
      const research=node('section','ph-detail-section');research.append(node('h2','','Research records'));let groups=0;
      for(const p of people){const ids=Array.isArray(p.researchCompleted)?p.researchCompleted.filter(v=>/^R-[A-Za-z0-9_.-]{1,95}$/.test(v)):[];if(!number(p.researchCount)&&!ids.length)continue;groups++;const group=node('section','ph-research-group');group.append(node('h3','',side(p)));
        group.append(node('p','',number(p.researchCount)?`${value(p.researchCount)} completed topics reported`:`${value(ids.length)} labelled topics supplied`));if(number(p.researchTotal))group.append(node('p','ph-note',`Client-supplied research total: ${value(p.researchTotal)}. A comparable ruleset total has not been independently established here; no percentage is inferred.`));
        if(ids.length){const ul=node('ul','ph-tech-chips');for(const topic of ids){const label=data.researchLabels?.[topic]||topic,known=tech[b.mode]?.[topic],li=node('li');if(known&&typeof known.url==='string'&&/^\/(?:tech|equipment)\/[a-zA-Z0-9/_-]+\/$/.test(known.url))li.append(link(label,known.url));else li.textContent=label;ul.append(li);}group.append(ul);}else group.append(node('p','ph-note','Individual topic IDs were not included.'));research.append(group);}
      if(!groups)research.append(node('p','ph-empty','No completed research records were supplied.'));research.append(node('p','ph-note','Topic labels use the report’s campaign or skirmish guide. Unknown topic IDs are not replaced with similarly named technology.'));content.append(research);message.hidden=true;document.title=`${safeMap(b.map)} · Battle report · Warzone 2100 Android`;
    }catch(e){content.replaceChildren();detailStatus(e.status===404?'Public report not found':'Public report unavailable',e.status===404?'This ID has no available public record. Return to Player Stats for aggregate activity.':'The public service could not provide this record. Your link is retained.',e.status===404?undefined:()=>initDetail(mount));}
  }
  const hub=document.querySelector('[data-player-hub]');if(hub)initHub(hub);
  const detail=document.querySelector('[data-player-battle]');if(detail)initDetail(detail);
  // A narrow pure helper surface supports synthetic contract checks without
  // mixing fixtures into the real site or submitting anything to intake.
  window.WarzonePlayerContracts={duration,value,safeMap,mapInfo,validBattle,aggregateDuration,classifiedOutcomes,aggregateOutcomeValues,releasedCoverage,aggregateStarts};
})();
