const impacts=shells.filter(s=>s.end!=null&&(s.kind==='arty'||s.kind==='bomb')).sort((a,b)=>a.end-b.end)
let reel=args.has('demo')&&id==='91',segment=-1
function advanceDemo(){
 if(!reel)return
 if(segment<0||time>=[1865.9,2833.45,3064.3][segment]){
 segment=(segment+1)%3
 spotlight(['arty','bomb','plasma'][segment])
 $('speed').selectedIndex=0
 }
}
for(const ev of ['pointerdown','wheel','keydown'])window.addEventListener(ev,()=>{reel=false},{capture:true,passive:true})
