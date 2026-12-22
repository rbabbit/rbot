let routes=[],travel=new Float32Array(meta.length),prior=new Int32Array(meta.length).fill(-1);
for(let k=0;k<N;k++){
 const row=frames[k],path=new Float32Array(row.length/7),before=frames[k-1];
 for(let j=0;j<row.length;j+=7){
 const id=row[j],o=prior[id];
 if(o>=0&&before[o]===id&&!meta[id][1])travel[id]+=Math.hypot(row[j+1]-before[o+1],row[j+2]-before[o+2])/128;
 path[j/7]=travel[id];prior[id]=j
 }
 routes.push(path)
}
function spline(l,a,b,r,u){
 const d=b-a;if(!d)return a;
 const tangent=(x,y)=>x*y<=0?0:2*x*y/(x+y);
 return a+u*(u*(3-2*u)*d+(1-u)*((1-u)*tangent(a-l,d)-u*tangent(d,r-b)))
}
const offsets=Array.from({length:3},()=>new Int32Array(meta.length));
function positions(k,a,b,u){
 const left=frames[Math.max(0,k-1)],right=frames[Math.min(N-1,k+2)];
 [left,b,right].forEach((row,i)=>{const list=offsets[i];list.fill(-1);for(let j=0;j<row.length;j+=7)list[row[j]]=j});
 points.clear();hit.length=0;
 for(let j=0;j<a.length;j+=7){
 let id=a[j],l=offsets[0][id],i=offsets[1][id],r=offsets[2][id],v=i<0?0:u;
 function coord(c){const start=a[j+c],end=i<0?start:b[i+c];return spline(l<0?start:left[l+c],start,end,r<0?end:right[r+c],v)/128}
 function angleAt(c){let start=a[j+c],delta=i<0?0:((b[i+c]-start+32768)&65535)-32768;return -(start+delta*v)*Math.PI/32768}
 let hull=angleAt(3),path=routes[k][j/7],step=i<0?0:routes[Math.min(N-1,k+1)][i/7]-path;
 points.set(id,[coord(1),coord(2),j,hull,hull+angleAt(6),path+step*v,Math.min(1,step*16)])
 }
}
function trackCamera(k,u){
 if(mode==='follow')tz=focus[k]*(1-u)+focus[Math.min(N-1,k+1)]*u;
 if(mode!=='unit')return;
 let q=points.get(selected);
 if(!q){mode='free';selected=-1;return}
 let x=q[0]*3,z=q[1]*3,w=3;
 for(let d of [-2,-1,1,2]){
 let row=frames[k+d];if(!row)continue;
 for(let j=0;j<row.length;j+=7)if(row[j]===selected){
 let weight=3-Math.abs(d),next=frames[k+d+1],i=j;
 if(next&&next[i]!==selected){for(i=0;i<next.length&&next[i]!==selected;i+=7){}}
 let v=next&&next[i]===selected?u:0;
 x+=weight*(row[j+1]*(1-v)+(v?next[i+1]*v:0))/128;
 z+=weight*(row[j+2]*(1-v)+(v?next[i+2]*v:0))/128;w+=weight;break
 }}
 tx=x/w;tz=z/w
}
