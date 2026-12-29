import {renderCatalog} from './catalogs.js';

import {renderActivity} from './activity.js?v=reports-221';

import {createRouter,cleanHref} from './routing.js?v=web-221';



// Keep existing public source anchors and report links compatible.

if(location.pathname.replace(/\/+$/,'')==='/sources'&&/^#(?:media|map|mode)-/.test(location.hash))location.replace('/records/sources/'+location.hash);

document.querySelector('.skip')?.addEventListener('click',event=>{event.preventDefault();document.getElementById('main').focus({preventScroll:true});});

async function publicReport(params,signal){

  const id=params.get('id');if(!/^[a-f0-9]{32}$/.test(id||''))throw Error('This public report link is unavailable.');

  const response=await fetch('/players/battle.json?'+new URLSearchParams({id}),{signal,credentials:'omit',headers:{Accept:'application/json'}});

  if(!response.ok)throw Error('This public report is unavailable.');

  const report=(await response.json()).battle;

  if(report?.id!==id||!['campaign','quick-towers','ffa','towers','maze-escort','challenge','maps','survival','crystal-skirmish','duel','multiplayer'].includes(report.mode)

    ||typeof report.map!=='string'||!report.map.trim()||report.map.length>160||/[a-f0-9]{64}|[a-f0-9]{8}-[a-f0-9-]{27,}/i.test(report.map))throw Error('This public report cannot be resolved safely.');

  if(signal.aborted)return;

  router.navigate('#/activity/'+report.mode+'?'+new URLSearchParams({map:report.map,report:id}),{replace:true});

}



const host=document.getElementById('view'),title=document.getElementById('view-title'),back=document.getElementById('view-back');

const knownModes=new Set(['campaign','quick-towers','ffa','towers','maze-escort','challenge','maps','survival','crystal-skirmish','duel','multiplayer']);

const node=(tag,cls='',text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=String(text);return e;};

const PLAY_STORE_URL='https://play.google.com/store/apps/details?id=com.rbabbit.warzonetowers.lab';
function playBadge(){const a=node('a','play-store-link');a.href=PLAY_STORE_URL;a.setAttribute('aria-label','Get it on Google Play');const image=node('img');image.src='/assets/branding/play-20261207/google-play-badge.png';image.alt='Get it on Google Play';image.width=646;image.height=250;a.append(image);return a;}
const link=(text,href,cls='')=>{if(/download-button/.test(cls))return playBadge();const e=node('a',cls,text);e.href=cleanHref(href)||href;return e;};

const button=(text,action)=>{const e=node('button','',text);e.type='button';e.addEventListener('click',action);return e;};

const nf=new Intl.NumberFormat('en-GB');

let controller,serial=0,data,allMaps;

const hubData=fetch('/hub-data.json').then(r=>{if(!r.ok)throw Error('The game library could not load.');return r.json();});

const summaries={campaign:'Alpha, Beta and Gamma missions.',ffa:'Choose a map, bots and difficulty.','quick-towers':'Place defences before each wave.',towers:'Hold your command centre.','maze-escort':'Protect the convoy through the maze.',challenge:'Play a fixed starting scenario.',maps:'Choose from the map catalogue and play against bots.',survival:'Defend your base against waves.','crystal-skirmish':'Fight with an established base.',multiplayer:'Join multiplayer matches or spectate live games.'};

const router=createRouter(()=>render());

function navigate(href){return router.navigate(href);}

function setTitle(text,backHref){title.textContent=text;document.title=text+' · Warzone 2100 Android';back.hidden=!backHref;if(backHref)back.href=cleanHref(backHref)||backHref;}

const approvedMultiplayerImage='/assets/owner/owner-multiplayer-20261206-130459.webp';

function safeImage(path){return typeof path==='string'&&/^\/assets\/[a-zA-Z0-9/_-]+\.(webp|png|jpe?g)$/.test(path)&&(!path.toLowerCase().includes('multiplayer')||path===approvedMultiplayerImage||Object.values(homeArtImages).includes(path));}

function image(path,alt,cls=''){if(!safeImage(path))return null;const e=node('img',cls);e.src=path;e.alt=alt;e.decoding='async';return e;}

function route(){return router.route();}

function pageNumber(params){return Math.max(1,Math.min(10000,Number.parseInt(params.get('page'),10)||1));}

function pageHref(path,params,page,extra={}){const q=new URLSearchParams(params);q.set('page',String(page));for(const [k,v] of Object.entries(extra)){if(v===undefined||v===null||v==='')q.delete(k);else q.set(k,String(v));}return '#/'+path+(q.size?'?'+q:'');}

function pager(path,params,page,pages,total,label='records'){const row=node('div','compact-pager');row.append(node('span','muted',`${nf.format(total)} ${label} · Page ${page} of ${Math.max(1,pages)}`));const actions=node('div','pager-actions');const prev=button('Previous',()=>navigate(pageHref(path,params,page-1))),next=button('Next',()=>navigate(pageHref(path,params,page+1)));prev.disabled=page<=1;next.disabled=page>=pages;actions.append(prev,next);row.append(actions);return row;}

async function mapsData(){if(!allMaps)allMaps=fetch('/data/maps.json').then(r=>{if(!r.ok)throw Error('Map library unavailable');return r.json();}).then(d=>d.maps);return allMaps;}

const homeArtImages={"campaign":"/assets/branding/home-originals-20261206/campaign.png","quick-towers":"/assets/branding/home-originals-20261206/tower-rush.png","ffa":"/assets/branding/home-originals-20261206/single-player.png","towers":"/assets/branding/home-originals-20261206/tower-defence.png","maze-escort":"/assets/branding/home-originals-20261206/tower-run.png","multiplayer":"/assets/branding/home-originals-20261206/multiplayer.png","maps":"/assets/branding/home-originals-20261206/maps.png","survival":"/assets/branding/home-originals-20261206/survival.png","crystal-skirmish":"/assets/branding/home-originals-20261206/crystal-skirmish.png"};
const homeArtModes=Object.keys(homeArtImages);

function modeTile(m,useArtwork=false){

  const a=link('','#/modes/'+m.id,'mode-tile'),im=image(m.image,m.label+' Android gameplay');

  if(useArtwork&&homeArtModes.includes(m.id)){

    const frame=node('span','mode-artwork mode-blender'),art=image(homeArtImages[m.id],m.label+' Blender promotional illustration','home-blender-art');

    art.width=1000;art.height=800;

    frame.append(art);a.append(frame);

  }else if(im)a.append(im);else a.append(node('span','image-missing','Rules & maps'));

  const summary=m.id==='maps'&&Number.isInteger(m.catalogMapCount)?`Choose from ${nf.format(m.catalogMapCount)} maps. Play against bots.`:summaries[m.id]||m.summary,copy=node('div');copy.append(node('strong','',m.label),node('span','tile-summary',summary));a.append(copy);return a;

}



function blenderHomeNavigation(){
 const nav=node('nav','blender-icon-nav home-icon-nav');nav.setAttribute('aria-label','Main navigation');
 for(const [key,label,path,slug] of [['home','Home','/','home'],['modes','Modes','/modes/','modes'],['maps','Maps','/maps/','maps'],['equipment','Tech','/equipment/','tech']]){
  const a=link('',path,'icon-route');a.dataset.nav=key;a.setAttribute('aria-label',label);a.title=label;
  if(key==='home')a.setAttribute('aria-current','page');
  const art=node('img');art.src='/assets/branding/navigation-20261206/'+slug+'.png';art.alt='';art.width=512;art.height=512;art.decoding='async';a.append(art,node('span','icon-label',label));nav.append(a);
 }
 return nav;
}
function homeGalleryHeader(){
 const bar=node('div','home-gallery-header');
 const brand=document.querySelector('.blender-nav-header>.app-brand').cloneNode(true);
 brand.querySelector('span')?.remove();
 const actions=node('div','header-actions'),stats=link('Players','#/activity','header-stats');stats.dataset.nav='activity';
 actions.append(stats,link('Download option','#/download','download-button header-download'));
 bar.append(brand,title,actions);return bar;
}
function restoreHomeTitle(){
 const heading=document.querySelector('.view-heading');
 if(title.parentElement!==heading)heading.append(title);
}
function homeArtPager(params,page,pages,position){
     const nav=node('nav','home-art-pager is-'+position);nav.setAttribute('aria-label','Game artwork pages '+position);
     const move=target=>{navigate(pageHref('home',params,target));requestAnimationFrame(()=>document.querySelector('.home-content')?.scrollIntoView({block:'start'}));};
     const prev=button('',()=>move(page-1)),next=button('',()=>move(page+1));prev.disabled=page<=1;next.disabled=page>=pages;
     prev.setAttribute('aria-label','Previous 3 games');next.setAttribute('aria-label','Next 3 games');
     const icon=direction=>{const img=node('img');img.src='/assets/ui/home-pager/chevron-'+direction+'.svg';img.alt='';img.setAttribute('aria-hidden','true');return img;};
     prev.append(icon('left'),node('span','','Previous 3'));next.append(node('span','','Next 3'),icon('right'));
     nav.append(prev,node('span','home-art-page-count',`Page ${page} of ${pages}`),next);return nav;
    }
    function home(params=new URLSearchParams()){

  setTitle('Warzone 2100: Tank RTS');

  const wrap=node('div','home-layout home-showcase'),install=node('section','install-panel panel'),art=node('div','install-art');const hero=image('/assets/branding/home-originals-20261206/pumpkin-tank.png','Detailed Pumpkin-themed Blender tank artwork');hero.width=1600;hero.height=960;art.append(hero);install.append(art,blenderHomeNavigation(),link('Download option','#/download','download-button'));
  const studio=node('div','studio-credit'),studioLogo=node('img');studioLogo.src='/assets/branding/pumpkin-studios.png';studioLogo.alt='Pumpkin Studios';studioLogo.width=56;studioLogo.height=54;

  studio.append(studioLogo,node('span','studio-credit-copy','Strategy by Design'));install.append(studio);

  const content=node('section','home-content');content.append(homeGalleryHeader());

  const ids=data.homeModeIds||['campaign','quick-towers','ffa','towers','maze-escort','multiplayer','maps','survival','crystal-skirmish'];

  const per=3,pages=Math.max(1,Math.ceil(ids.length/per)),page=Math.min(pageNumber(params),pages),grid=node('div','home-mode-grid');

  grid.style.gridTemplateRows='auto';

  ids.slice((page-1)*per,page*per).forEach(id=>{const m=data.modes.find(m=>m.id===id);if(m)grid.append(modeTile(m,true));});content.append(grid);

  if(pages>1){content.classList.add('has-pages');content.insertBefore(homeArtPager(params,page,pages,'top'),grid);content.append(homeArtPager(params,page,pages,'bottom'));}

  const shortcuts=node('div','hub-shortcuts');shortcuts.append(link('Battlefield library','#/maps'),link('Weapons & research','#/equipment'),link('Reported play','#/activity'));content.append(shortcuts);wrap.append(install,content);host.append(wrap);

}

function modes(params){

  setTitle('Game modes','#/');

  const per=innerWidth<1000?6:9,pages=Math.ceil(data.modes.length/per),page=Math.min(pageNumber(params),pages),wrap=node('section','mode-directory'),line=node('div','section-line');line.append(node('span','muted','Campaign, skirmish and tower modes'),node('span','muted','Select a mode for its rules and maps'));const grid=node('div','mode-directory-grid');data.modes.slice((page-1)*per,page*per).forEach(m=>grid.append(modeTile(m)));wrap.append(line,grid,pager('modes',params,page,pages,data.modes.length,'modes'));host.append(wrap);

}

async function modeDetail(id,params,signal){

  const m=data.modes.find(m=>m.id===id);if(!m){missing();return;}

  setTitle(m.label,'#/modes');const wrap=node('section','mode-detail'),tabs=node('nav','tabs');tabs.setAttribute('aria-label',m.label+' information');const tab=['overview','maps','sources'].includes(params.get('tab'))?params.get('tab'):'overview';for(const [key,label]of [['overview','How to play'],['maps','Maps'],['sources','Sources']]){const a=link(label,pageHref('modes/'+id,params,1,{tab:key}));if(tab===key)a.setAttribute('aria-current','page');tabs.append(a);}wrap.append(tabs);const panel=node('div');wrap.append(panel);let bottom=node('div','section-line');bottom.append(link('Browse all battlefields','#/maps?mode='+id),link('Reported play for this mode','#/activity/'+id));wrap.append(bottom);host.append(wrap);

  if(tab==='maps'){

    const records=await mapsData();if(signal.aborted)return;

    const catalogue=m.catalogSource==='archive',ids=new Set(m.mapIds||[]),query=(params.get('q')||'').trim(),folded=query.toLocaleLowerCase('en-GB');

    const matches=records.filter(r=>(catalogue?r.source==='archive':ids.has(r.id))&&(!folded||[r.name,r.author,r.nativeId].filter(Boolean).join(' ').toLocaleLowerCase('en-GB').includes(folded)));

    const grid=node('div','mode-map-grid');panel.className=catalogue?'mode-map-browser':'mode-map-grid';

    if(catalogue){

      const form=node('form','mode-map-search'),input=node('input');input.type='search';input.name='q';input.value=query;input.placeholder='Find a map or author';input.setAttribute('aria-label','Search the Maps catalogue');const submit=node('button','','Search');submit.type='submit';form.append(input,submit);

      if(query)form.append(link('Clear',pageHref('modes/'+id,params,1,{tab:'maps',q:null})));

      form.addEventListener('submit',event=>{event.preventDefault();navigate(pageHref('modes/'+id,params,1,{tab:'maps',q:input.value.trim()}));});panel.append(form,grid);

    }

    const cards=catalogue?grid:panel,per=innerWidth<700?(innerHeight<650?2:4):6,pages=Math.max(1,Math.ceil(matches.length/per)),page=Math.min(pageNumber(params),pages),from=pageHref('modes/'+id,params,page,{tab:'maps'});

    for(const r of matches.slice((page-1)*per,page*per)){const a=link('','#/maps/'+r.id+'?from='+encodeURIComponent(from),'mini-map-card');const im=image(r.preview?.path,r.name+' map-selection preview');if(im)a.append(im);const c=node('div');c.append(node('strong','',r.name),node('span','muted',`${r.width} × ${r.height} · ${r.players?r.players+' slots':'Campaign terrain'}`));a.append(c);cards.append(a);}

    if(!matches.length)cards.append(node('p','empty',query?'No maps match this search.':'No map records are assigned to this mode.'));

    bottom.replaceChildren(pager('modes/'+id,params,page,pages,matches.length,'maps'));bottom.className='';

  }else if(tab==='sources'){

    panel.className='mode-source';panel.append(node('p','',m.caption||'Gameplay capture unavailable.'));const facts=node('dl');for(const [k,v]of [['Recorded version',m.version||'Not recorded'],['Image credit',m.credit||'See source record'],['Reuse terms',m.license||'See source record']])facts.append(node('dt','',k),node('dd','',v));panel.append(facts);const links=node('div','detail-actions');for(const [label,url]of [['Mode evidence',m.sourceUrl],['Image evidence',m.imageSourceUrl]])if(url){const a=link(label,sourceURL(url));a.target='_blank';a.rel='noopener';links.append(a);}panel.append(links);

  }else{

    panel.className='mode-overview';const figure=node('figure','mode-still'),im=image(m.image,m.caption||m.label+' gameplay');if(im)figure.append(im);else figure.append(node('p','empty','Gameplay capture unavailable. No substitute mode is shown.'));figure.append(node('figcaption','',m.caption||'No approved gameplay image.'));

    const facts=node('div','mode-facts');

    if(m.catalogSource==='archive'){

      const block=node('section','fact-block mode-catalogue-facts'),count=Number.isInteger(m.catalogMapCount)?nf.format(m.catalogMapCount):'Searchable';block.append(node('h2','',count+' maps in the catalogue'));

      const list=node('ul');[`${Number.isInteger(m.botCount)?m.botCount:12} bot choices · Easy, Medium or Hard.`, 'Play free-for-all or arrange teams.', 'Choose a map, then Download & Play in the Android app.'].forEach(text=>list.append(node('li','',text)));block.append(list,link('Browse the map catalogue',pageHref('modes/'+id,new URLSearchParams(),1,{tab:'maps'})));facts.append(block);

    }

    const groups=m.catalogSource==='archive'?[['Starting a game',m.start||[],'ol']]:[['Rules',m.rules||[],'ul'],['Starting a game',m.start||[],'ol']];

    for(const [heading,lines,tag]of groups){const block=node('section','fact-block');block.append(node('h2','',heading));const list=node(tag);lines.slice(0,3).forEach(t=>list.append(node('li','',t)));block.append(list);facts.append(block);}panel.append(figure,facts);

  }

}

function sourceURL(url){if(typeof url!=='string')return '#/sources';return url;}

function downloads(){
 setTitle('Get the game on Google Play','#/');
 const wrap=node('div','play-download-layout');
 const info=node('section','play-install');
 const icon=node('img','play-game-icon');icon.src='/assets/branding/play-20261207/orange-app-icon.png';icon.alt='Warzone 2100';
 info.append(icon,node('h2','','Warzone 2100: Tank RTS'),node('p','muted','Available on Google Play.'),playBadge());
 const help=node('section','play-install-help');help.append(node('h2','','Install on your Android device'),node('p','muted','Open Google Play, tap Install, and start playing.'));
 const art=node('img','play-download-tank');art.src='/assets/branding/home-originals-20261206/pumpkin-tank.png';art.alt='Warzone 2100 orange tank';
 help.append(art);wrap.append(info,help);host.append(wrap);
}

function legalChunks(lines,limit){const pieces=[];for(const line of lines){let part='';for(const word of line.split(/\s+/)){if(part&&part.length+word.length+1>limit){pieces.push(part);part='';}part+=(part?' ':'')+word;}if(part)pieces.push(part);}const pages=[];let page='';for(const part of pieces){if(page&&page.length+part.length+2>limit){pages.push(page);page='';}page+=(page?'\n\n':'')+part;}if(page)pages.push(page);return pages;}

async function legal(kind,params,signal){

  setTitle(kind==='privacy'?'Privacy':'Terms','#/');const response=await fetch('/records/'+kind+'/?v=d45f231957967faf',{signal});if(!response.ok)throw Error('The existing legal text could not load.');const doc=new DOMParser().parseFromString(await response.text(),'text/html');if(signal.aborted)return;const original=[...doc.querySelectorAll('main h2,main h3,main p,main li')].map(x=>x.textContent.trim()).filter(Boolean),parts=legalChunks(original,innerWidth<700?600:1000),per=1,pages=Math.max(1,Math.ceil(parts.length/per)),page=Math.min(pageNumber(params),pages),wrap=node('section','legal-view'),body=node('div','legal-copy');for(const text of parts.slice((page-1)*per,page*per))body.append(node('p','',text));wrap.append(body,pager(kind,params,page,pages,parts.length,'paragraphs'));host.append(wrap);

}

function sources(params){

  setTitle('Sources & credits','#/');const media=(data.media||[]).filter(m=>!String(m.path||m.image||'').includes('multiplayer')||(m.path||m.image)===approvedMultiplayerImage),per=innerWidth<700?1:2,pages=Math.max(1,Math.ceil(media.length/per)),page=Math.min(pageNumber(params),pages),wrap=node('section','legal-view'),list=node('div','source-list');if(!media.length)list.append(node('p','','Original game: Warzone2100 Project and contributors. Android edition: rbabbit.'));for(const m of media.slice((page-1)*per,page*per)){const row=node('article','source-row');row.append(node('h2','',m.title||m.caption||m.id));const copy=node('div');copy.append(node('p','',m.credit||'Warzone2100 Project and contributors'),node('p','muted',m.license||'See recorded source terms'));const href=m.sourceUrl||m.imageSourceUrl||('https://wz2100.uk/sources/#media-'+m.id);const a=link('Source record',sourceURL(href));a.target='_blank';a.rel='noopener';copy.append(a);row.append(copy);list.append(row);}wrap.append(list,pager('sources',params,page,pages,media.length,'media records'));host.append(wrap);

}

function missing(){setTitle('Page unavailable','#/');host.replaceChildren(node('p','empty','This record is not in the vetted game library.'),link('Return home','#/','button'));}

function pageSize(kind){const phone=innerWidth<700,short=innerHeight<650;if(kind==='maps')return phone?(short?2:4):6;if(kind==='equipment')return phone?(short?5:7):Math.max(5,Math.min(10,Math.floor((innerHeight-190)/36)));return phone?(short?2:3):(short?4:6);}

async function render(){restoreHomeTitle();

  controller?.abort();controller=new AbortController();const token=++serial,signal=controller.signal,{parts,params}=route();host.className='view';host.removeAttribute('style');host.replaceChildren(node('p','muted','Loading…'));setTitle('Warzone 2100: Tank RTS');document.querySelectorAll('[data-nav]').forEach(a=>{const active=a.dataset.nav===(parts[0]||'home');if(active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});try{data=await hubData;if(signal.aborted||token!==serial)return;host.replaceChildren();const kind=parts[0]||'home';host.dataset.kind=kind;if(kind==='home')home(params);else if(kind==='modes'&&!parts[1])modes(params);else if(kind==='modes'&&knownModes.has(parts[1]))await modeDetail(parts[1],params,signal);else if(kind==='maps'||kind==='equipment')await renderCatalog({kind,id:parts[1]||null,params,host,navigate,setTitle,signal,pageSize:pageSize(kind)});else if(kind==='activity'&&parts[1]==='report')await publicReport(params,signal);else if(kind==='activity')await renderActivity({mode:parts[1]||null,params,host,navigate,setTitle:(text,backHref)=>setTitle(text,backHref||(parts[1]?'#/activity':'#/')),signal,pageSize:pageSize('activity')});else if(kind==='download')downloads();else if(kind==='sources')sources(params);else if(kind==='privacy'||kind==='terms')await legal(kind,params,signal);else missing();if(signal.aborted||token!==serial)return;host.classList.add('view');document.getElementById('main').focus({preventScroll:true});router.decorate();router.syncMetadata();document.dispatchEvent(new CustomEvent('hub-view-ready'));}catch(error){if(signal.aborted||token!==serial)return;restoreHomeTitle();host.replaceChildren(node('p','error',error.message||'This view could not load.'),button('Retry',render));}}

router.start();let resizeTimer;window.addEventListener('resize',()=>{clearTimeout(resizeTimer);resizeTimer=setTimeout(render,180);});render();

