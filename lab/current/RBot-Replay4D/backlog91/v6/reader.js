function readReplay(buf){
 const dv=new DataView(buf),end=buf.byteLength-8
 if(end<4||dv.getUint32(end+4,true)!==0x364252)return {...decode(buf),extra:null}
 const size=dv.getUint32(end,true)
 if(size<8||size>=end)throw Error('V6 bounds')
 const base=decode(buf.slice(0,size))
 const payload=fflate.gunzipSync(new Uint8Array(buf,size,end-size))
 let extra
 if(payload[0]===123)extra=JSON.parse(new TextDecoder().decode(payload))
 else{
 const text=new TextDecoder().decode(payload)
 if(!text.startsWith('X6\n'))throw Error('V6 data')
 const ids=new Map(base.meta.map((m,i)=>[m[5],i])),s={},shots=[],live=new Map()
 for(let pos=3;pos<text.length;){
 const nl=text.indexOf('\n',pos);if(nl<0)throw Error('V6 truncated')
 const v=text.slice(pos,nl).split(' ');pos=nl+1
 const tag=v[0],t=+v[1]-102,key=+v[2]
 if(tag==='s'||tag==='d'){
 const j=ids.get(key);if(j!=null)(s[j]??=[]).push([t,...v.slice(3).map(Number)])
 }else if(tag==='L'){
 const sh={t,src:+v[3],target:+v[4],p:+v[6],w:v[7],slot:+v[14],dest:v.slice(11,14).map(Number),path:[[t,...v.slice(8,11).map(Number)]]}
 live.set(key,sh);shots.push(sh)
 }else{
 const sh=live.get(key);if(!sh)throw Error('V6 shot')
 if(t>=sh.path.at(-1)[0])sh.path.push([t,...v.slice(3,6).map(Number)])
 if(tag==='I'){sh.end=t;sh.hit=+v[6];live.delete(key)}
 }
 }
 shots.sort((a,b)=>a.t-b.t)
 extra={version:6,n:base.frames.length,s,shots}
 }
 return {...base,extra}
}
