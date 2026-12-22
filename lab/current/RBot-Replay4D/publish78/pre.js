const $=id=>document.getElementById(id), id=new URLSearchParams(location.search).get('game');
const esc=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;");
function decode(raw){
 const data=fflate.gunzipSync(new Uint8Array(raw)),dv=new DataView(data.buffer,data.byteOffset,data.length);
 if(dv.getUint32(0,true)!==0x354252)throw Error('format');
 const end=data.length-4-dv.getUint32(data.length-4,true),meta=JSON.parse(fflate.strFromU8(data.subarray(end,-4)));
 const src=new Uint16Array(data.buffer,data.byteOffset,end/2),state=new Map(),frames=[];
 let total=0;
 for(let i=2;i<src.length;){
  const gone=src[i++],changed=src[i++];
  for(let j=0;j<gone;j++)state.delete(src[i++]);
  for(let j=0;j<changed;j++,i+=7)state.set(src[i],i);
  const row=new Uint16Array(state.size*7);let pos=0;
  for(const offset of state.values())for(let j=0;j<7;j++)row[pos++]=src[offset+j];
  frames.push(row);total+=row.length;
  if(i>src.length||total>125000000||frames.length>72001)throw Error('size')
 }
 if(!frames.length)throw Error('empty');
 return {meta,frames}
}
async function start(){
 if(!/^\d{1,12}$/.test(id))throw Error('game');
 const get=async url=>{let r=await fetch('/bot/'+url);if(!r.ok)throw Error(url);return r};
 const json=async url=>(await get(url)).json();
 const [index,results]=await Promise.all([json('archive/index.json'),json('results.json')]);
 const date=Object.keys(index).find(d=>String(index[d].id)===id);
 if(!date||!index[date].view)throw Error('match');
 const game=results.find(g=>g.date==date),rival=game?.opponent||'Opponent';
 $('rival').textContent=rival;$('gameid').textContent='4D REPLAY  /  '+id;document.title='RBot vs '+rival+' · 4D';
 const [{meta,frames},assets,stats,techNames]=await Promise.all([
 get('archive/'+id+'.r4').then(r=>r.arrayBuffer()).then(decode),json('v5/models.json'),
 json('archive/'+id+'.json.gz').catch(()=>null),json('archive/tech.json').catch(()=>({}))]);
 const events78=(stats?.tech||[]).map(([t,p,n])=>[t*1000+102,p,n]);
 const [pies,pages,kits,tiles,groundImages,names]=assets;
 const duration=Math.max(.1,(frames.length-1)/10),fmt=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
 $('duration').textContent='/ '+fmt(duration);$('rail').setAttribute('aria-valuemax',duration);
 const outcome=game?.outcome==='win'?'RBot wins':game?.outcome==='loss'?rival+' wins':'Replay ended';
 const T=THREE,view=$('view'),
