// The timing policy keeps its own random stream. These heads only choose
// among existing legal Warzone actions and never replace the safety checks.
const t5Plan = (() => {
 const state = Object.create(null);
 let seq=0, features=null;
 function sense(v) {
  const done=id=>+!!getResearch(id,me).done;
  features=v.concat([done("R-Wpn-Cannon4AMk1"),done("R-Wpn-Cannon6TwinAslt"),
    done("R-Wpn-RailGun01"),done("R-Wpn-PlasmaCannon"),
    done("R-Cyborg-Hvywpn-HPV"),done("R-Struc-Power-Upgrade01c"),
    +crew.released,Math.min(1,crew.jobs.size/15)])
    .map(x=>Number.isFinite(x)?Math.max(-2,Math.min(2,x)):0);
 }
 function pick(k) {
  if(!features||!crew.released)return 0;
  if(state[k]&&state[k].until>gameTime)return state[k].action;
  const h=t5Brain.w.map((r,i)=>Math.tanh(r.reduce((z,w,j)=>z+w*features[j],t5Brain.b[i])));
  const a=t5Brain.out[k].map((r,i)=>r.reduce((z,w,j)=>z+w*h[j],t5Brain.c[k][i]));
  const ex=a.map(z=>Math.exp(z-Math.max(...a))), sum=ex.reduce((v,w)=>v+w,0);
  const p=ex.map(v=>v/sum);
  t5Rand=t5Rand*16807%2147483647;
  const u=t5Rand/2147483647;
  const action=u<p[0]?0:u<p[0]+p[1]?1:2;
  state[k]={id:++seq,action,until:gameTime+t5Brain.period[k],used:false};
  g2emit("T5P",[gameTime,seq,k,action,features,p,u]);
  return action;
 }
 function used(k,detail) {
  const s=state[k];
  if(!s||s.used||s.until<=gameTime)return;
  s.used=true;g2emit("T5U",[gameTime,s.id,k,detail]);
 }
 function crewFor(can,p) {
  if(can.length<2||!crew.released)return min(can,distTo(p));
  const mode=pick("trucks"), dist=distTo(p);
  return min(can,d=>dist(d)+(mode===1?(100-d.health)*.16:mode===2?Math.abs(engDepth(d)-engDepth(p))*.7:0));
 }
 function target(candidates,d,range) {
  const mode=pick("target");
  let best=null,score=Infinity;
  for(const v of candidates){
   const gap=Math.hypot(v.x-d.x,v.y-d.y);
   const adjust=gap<=range?(mode===1?Math.min(4,(100-v.health)*.05):
    mode===2&&v.droidType===DROID_WEAPON?3:0):0;
   if(gap-adjust<score){score=gap-adjust;best=v;}
  }
  return best;
 }
 function siteOrder(list) {
  const side=pick("defence");
  if(!side)return list;
  return list.sort((a,b)=>side===1?Math.abs(a.x-18)-Math.abs(b.x-18):Math.abs(b.x-18)-Math.abs(a.x-18));
 }
 return {sense,pick,used,crewFor,target,siteOrder};
})();
