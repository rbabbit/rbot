let shown=true,stamp=-1;
function showTech(on){shown=on;$('research').hidden=!on;$('techToggle').classList.toggle('on',on);if(on){selected=-1;dirty=true;stamp=-1}}
$('techToggle').onclick=()=>showTech(!shown);$('closeTech').onclick=()=>showTech(false);
$('table78').innerHTML=[0,1].map(p=>'<div class="logCol"><div class="logTitle"><b>'+esc(p?rival:'RBot')+'</b><span></span></div><div class="logRows"></div></div>').join('');
const cols=Array.from($('table78').children);
function updateResearch(){
 if(!shown)return;
 let reached=events78.filter(e=>e[0]<=time*1000+102.00001);
 if(stamp===reached.length)return;
 stamp=reached.length;
 cols.forEach((col,p)=>{
 let list=reached.filter(e=>e[1]===p).reverse(),box=col.lastElementChild,top=box.scrollTop,prior=box.scrollHeight;
 col.querySelector('span').textContent=list.length;
 box.innerHTML=list.map(([t,player,n])=>'<button data-jump="'+t+'"><time>'+fmt(t/1000)+'</time><span>'+esc(techNames[n]||n)+'</span></button>').join('')||'<p>No research completed yet</p>';
 box.scrollTop=top>3?top+box.scrollHeight-prior:0;
 })
}
$('table78').onclick=e=>{const btn=e.target.closest('button');if(!btn)return;playing=false;seek((+btn.dataset.jump-102)/1000+.001);cols.forEach(c=>c.lastElementChild.scrollTop=0)};
