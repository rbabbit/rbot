const raw=require('zlib').gunzipSync(require('fs').readFileSync('motion.gz')),a=new Uint16Array(raw.buffer,raw.byteOffset,raw.length/2),meta=require('./motion.json');
let frames=[];for(let i=0;i<a.length;){let n=a[i++]*7;frames.push(a.subarray(i,i+n));i+=n}
for(let [lo,hi] of [[9880,9900],[0,10528]]){
let sums=[[0,0,0,0,0,0],[0,0,0,0,0,0]],idx=new Int32Array(meta.length);
for(let k=lo;k<hi;k++){
let row=frames[k],b=frames[k+1];idx.fill(-1);for(let i=0;i<b.length;i+=7)idx[b[i]]=i;
for(let j=0;j<row.length;j+=7){
let id=row[j],i=idx[id],m=meta[id];if(m[1]||i<0||!m[2].startsWith('Cannon'))continue;
let h=row[j+3]*Math.PI/32768,s=sums[m[0]];
function compare(dx,dz,r,k){let d=Math.hypot(dx,dz);if(d<9)return;s[k]++;s[k+1]+=((dx*Math.sin(r)-dz*Math.cos(r))/d>.85);s[k+2]+=((dx*Math.sin(r)+dz*Math.cos(r))/d>.85)}
compare(b[i+1]-row[j+1],b[i+2]-row[j+2],h,0)
let t=idx[row[j+5]-1];if(t>=0)compare(b[t+1]-row[j+1],b[t+2]-row[j+2],h+row[j+6]*Math.PI/32768,3)
}}
console.log(lo,sums)}
