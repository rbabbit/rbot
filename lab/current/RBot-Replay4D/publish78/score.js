const scoreEls=feeds.map((feed,p)=>{
 const el=document.createElement('div');el.className='score';feed.before(el);
 el.innerHTML='<span title="Build power of surviving armed units, using body, propulsion and weapon costs">Army <b id="army'+p+'"></b> power</span><span>Kills <b id="kills'+p+'"></b> <small id="asof'+p+'"></small></span>';
 return el
});
let scoreTick=-1;
function scoreAt(k){
 if(k===scoreTick)return;
 scoreTick=k;
 const values=[0,0],frame=frames[k],record=scores.findLast(r=>r[0]<=k*100+102);
 for(let j=0;j<frame.length;j+=7){const ix=frame[j];values[meta[ix][0]]+=costs[ix]}
 values.forEach((v,p)=>{
 label('army'+p,v.toLocaleString('en-GB'));label('kills'+p,record?String(record[p+1]):'—');label('asof'+p,record?'at '+fmt(record[0]/1000):'')
 })
}
function gap(t,p,n){
 const other=events78.find(e=>e[2]===n&&e[1]!==p&&e[0]<=time*1000+102.00001);
 if(!other)return '';
 const d=other[0]-t,secs=Math.abs(d)/1000;
 return '<em class="gap '+(d>0?'early':'')+'">'+(d===0?'Tied':secs+'s '+(d>0?'earlier':'later'))+'</em>'
}

