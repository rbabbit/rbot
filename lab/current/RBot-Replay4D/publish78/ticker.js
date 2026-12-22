const feeds=['north','south'].map(id=>{
 const el=document.createElement('div');el.className='feed';$(id).after(el);
 el.onclick=e=>{const b=e.target.closest('button');if(b){playing=false;seek((+b.dataset.jump-102)/1000+.001)}};
 return el
});
let tickStamp=-1;
function updateResearch(){
 let rows=events78.filter(e=>e[0]<=time*1000+102.00001);
 if(rows.length!==tickStamp){
 feeds.forEach((el,p)=>{
 const recent=rows.filter(e=>e[1]===p).reverse().slice(0,3);
 const key=JSON.stringify(recent);
 if(el.dataset.key===key)return;
 el.dataset.key=key;
 const cls=playing&&rows.length>tickStamp?'new':'';
 el.innerHTML=recent.map(([t,player,n])=>'<button class="'+cls+'" data-jump="'+t+'" title="'+esc(techNames[n]||n)+'"><time>'+fmt(t/1000)+'</time><span>'+esc(techNames[n]||n)+'</span></button>').join('')
 });tickStamp=rows.length
 }
 updateHistory()
}
