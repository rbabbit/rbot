/* Compact views keep their existing renderers; only document URLs and head metadata change. */
const SITE='https://wz2100.uk';
const MODES=new Set(['campaign','quick-towers','ffa','towers','maze-escort','challenge','maps','survival','crystal-skirmish','duel','multiplayer']);
const ID=/^[A-Za-z0-9_-]+$/;

export function resolveRoute(value,baseHref=globalThis.location?.href||SITE+'/'){
  if(typeof value!=='string'||!value||/[\u0000-\u001f]/.test(value))return null;
  let base,url;
  try{base=new URL(baseHref);url=new URL(value,base);}catch{return null;}
  if(!['http:','https:'].includes(url.protocol)||url.origin!==base.origin||url.username||url.password)return null;
  if(url.hash){
    if(!url.hash.startsWith('#/'))return null;
    // A relative #/ link supplies its own view state; do not inherit the current
    // clean page's filters. An absolute legacy bookmark can carry outer queries.
    const outer=new URLSearchParams(value.startsWith('#/')?'':url.search);
    try{url=new URL(url.hash.slice(1),base.origin);}catch{return null;}
    if(url.origin!==base.origin||url.hash)return null;
    const hashKeys=new Set(url.searchParams.keys());
    for(const [key,value] of outer)if(!hashKeys.has(key))url.searchParams.append(key,value);
  }
  if(!/^\/[A-Za-z0-9_/-]*$/.test(url.pathname))return null;
  const input=url.pathname.split('/').filter(Boolean);let parts,path;
  const [kind,id,mode]=input;
  if(!input.length||kind==='home'&&input.length===1){parts=[];path='/';}
  else if(kind==='modes'&&input.length<=2&&(!id||MODES.has(id))){parts=id?[kind,id]:[kind];path='/modes/'+(id?id+'/':'');}
  else if(['maps','equipment','tech'].includes(kind)&&input.length<=2&&(!id||ID.test(id))){const section=kind==='tech'?'equipment':kind;parts=id?[section,id]:[section];path='/'+section+'/'+(id?id+'/':'');}
  else if(['download','sources','privacy','terms'].includes(kind)&&input.length===1){parts=[kind];path='/'+kind+'/';}
  else if(kind==='guide'&&input.length===1){parts=['equipment'];path='/equipment/';}
  else if(MODES.has(kind)&&input.length===1){parts=['modes',kind];path='/modes/'+kind+'/';}
  else if(['players','activity','hub'].includes(kind)&&input.length===1){const selected=url.searchParams.get('mode');parts=MODES.has(selected)?['activity',selected]:['activity'];path=parts.length===2?'/players/modes/'+selected+'/':'/players/';}
  else if(kind==='players'&&id==='modes'&&input.length===3&&MODES.has(mode)){parts=['activity',mode];path='/players/modes/'+mode+'/';}
  else if(kind==='players'&&id==='battle'&&input.length===2||kind==='activity'&&id==='report'&&input.length===2){parts=['activity','report'];path='/players/battle/';}
  else if(['activity','players'].includes(kind)&&input.length===2&&MODES.has(id)){parts=['activity',id];path='/players/modes/'+id+'/';}
  else return null;
  return {parts,params:new URLSearchParams(url.search),path,href:path+url.search};
}

export function cleanHref(value,baseHref){return resolveRoute(value,baseHref)?.href||null;}

export function createRouter(onNavigate){
  const doc=window.document;let scheduled=false,metadataSerial=0,metadataPromise;
  function route(){
    const current=new URL(window.location.href);
    if(current.hash&&!current.hash.startsWith('#/'))current.hash='';
    return resolveRoute(current.href,window.location.href)||{parts:['missing'],params:new URLSearchParams(current.search),path:current.pathname,href:current.pathname+current.search};
  }
  function canonical(path){
    let element=doc.querySelector('link[rel="canonical"]');
    if(!element){element=doc.createElement('link');element.rel='canonical';doc.head.append(element);}
    element.href=SITE+path;
  }
  function metadata(){
    if(!metadataPromise)metadataPromise=fetch('/seo-data.json',{credentials:'omit',headers:{Accept:'application/json'}})
      .then(response=>response.ok?response.json():null).then(value=>value?.schemaVersion===1&&value.pages&&typeof value.pages==='object'?value:null).catch(()=>null);
    return metadataPromise;
  }
  function setMeta(key,value,property=false){
    if(typeof value!=='string'||!value)return;
    const attribute=property?'property':'name';let element=doc.querySelector('meta['+attribute+'="'+key+'"]');
    if(!element){element=doc.createElement('meta');element.setAttribute(attribute,key);doc.head.append(element);}
    element.content=value;
  }
  function syncMetadata(){
    const current=route(),token=++metadataSerial;canonical(current.path);
    // Metadata is optional and cached once. Neither navigation nor rendering awaits it.
    metadata().then(index=>{
      if(token!==metadataSerial||route().href!==current.href)return;
      const page=index?.pages?.[current.path];if(!page)return;
      if(typeof page.title==='string'&&page.title)doc.title=page.title;
      setMeta('description',page.description);setMeta('robots',page.robots||'index,follow');
      setMeta('og:title',page.title,true);setMeta('og:description',page.description,true);setMeta('og:url',SITE+current.path,true);
    }).catch(()=>{});
  }
  function decorate(root=doc){
    const anchors=[...(root.matches?.('a[href]')?[root]:[]),...root.querySelectorAll('a[href]')];
    for(const anchor of anchors){
      if(anchor.hasAttribute('download')||anchor.target&&anchor.target!=='_self')continue;
      const value=anchor.getAttribute('href');if(!value?.startsWith('#/'))continue;
      const clean=cleanHref(value,window.location.href);
      if(clean&&value!==clean)anchor.setAttribute('href',clean);
    }
  }
  function navigate(value,{replace=false}={}){
    const target=resolveRoute(value,window.location.href);if(!target)return false;
    const before=window.location.pathname+window.location.search+window.location.hash;
    if(before!==target.href)window.history[replace?'replaceState':'pushState'](null,'',target.href);
    canonical(target.path);++metadataSerial;onNavigate();return true;
  }
  function normalize(){
    const current=route();if(current.parts[0]==='missing')return;
    const hash=window.location.hash,preserve=hash&&!hash.startsWith('#/')?hash:'';
    if(window.location.pathname+window.location.search+hash!==current.href+preserve)window.history.replaceState(null,'',current.href+preserve);
    canonical(current.path);
  }
  function start(){
    normalize();decorate();metadata();
    doc.addEventListener('click',event=>{
      if(event.defaultPrevented||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
      const anchor=event.target.closest?.('a[href]');
      if(!anchor||anchor.hasAttribute('download')||anchor.target&&anchor.target!=='_self'||anchor.relList?.contains('external'))return;
      if(!resolveRoute(anchor.getAttribute('href'),window.location.href))return;
      event.preventDefault();event.stopPropagation();navigate(anchor.getAttribute('href'));
    },true);
    window.addEventListener('popstate',()=>{normalize();++metadataSerial;onNavigate();});
    window.addEventListener('hashchange',()=>{if(window.location.hash.startsWith('#/')){normalize();++metadataSerial;onNavigate();}});
    const view=doc.getElementById('view');
    if(view&&typeof MutationObserver==='function')new MutationObserver(()=>{
      if(scheduled)return;scheduled=true;queueMicrotask(()=>{scheduled=false;decorate(view);});
    }).observe(view,{childList:true,subtree:true,attributes:true,attributeFilter:['href']});
  }
  return {route,navigate,decorate,syncMetadata,start};
}
