const events78=TECHDATA,techNames=TECHNAMES;
const milestones=[
['Cobra','R-Vehicle-Body05'],['Repair Facility','R-Struc-RepairFacility'],['Python','R-Vehicle-Body11'],['Hyper Velocity Cannon','R-Wpn-Cannon4AMk1'],['Assault Cannon','R-Wpn-Cannon5'],['Twin Assault Cannon','R-Wpn-Cannon6TwinAslt'],
['Vehicle armour','R-Vehicle-Metals'],['Cannon damage','R-Wpn-Cannon-Damage'],['Cannon reload','R-Wpn-Cannon-ROF'],['Research speed','R-Struc-Research-Upgrade']];
let shown=true,stamp=-1;
function showTech(on){shown=on;$('research').hidden=!on;$('techToggle').classList.toggle('on',on);if(on){selected=-1;dirty=true;stamp=-1}}
$('techToggle').onclick=()=>showTech(!shown);$('closeTech').onclick=()=>showTech(false);
function updateResearch(){
 if(!shown)return;
 let reached=events78.filter(e=>e[0]<=time*1000+102);
 if(stamp===reached.length)return;
 stamp=reached.length;
 let html='<div class="tr th"><span>UNLOCKED</span><b class="a">RBot</b><b class="b">Brandox3</b></div>';
 milestones.forEach(([label,prefix],i)=>{
 if(i===6)html+='<div class="break78">UPGRADE LEVEL</div>';
 let pair=[0,1].map(p=>reached.filter(e=>e[1]===p&&e[2].startsWith(prefix)).at(-1));
 html+='<div class="tr"><span>'+label+'</span>'+pair.map((e,p)=>{
 if(!e)return '<span class="empty">—</span>';
 let sec=Math.floor(e[0]/1000),clock=String(Math.floor(sec/60)).padStart(2,'0')+':'+String(sec%60).padStart(2,'0');
 let value=i<6?clock:'Lv '+Number(e[2].slice(-2));
 return '<button title="'+techNames[e[2]]+' · '+clock+'" class="'+(p?'b':'a')+'" data-jump="'+e[0]+'">'+value+'</button>'
 }).join('')+'</div>'
 });
 $('table78').innerHTML=html
}
$('table78').onclick=e=>{if(!e.target.dataset.jump)return;playing=false;reset();seek((+e.target.dataset.jump-102)/1000+.001)};
