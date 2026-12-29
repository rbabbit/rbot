// Online contextual regression. No weapon names or scripted counters.
// Each observed weapon learns from experience and health deltas in this match.
const B=T3.traits.bandit, track=new Map(), memory=new Map();
let ctx=[],estimate={},production={},lastCombat=0;
function context(units,foes){
    const combat=foes.filter(d=>d.weapons&&d.weapons.length);
    const ratio=(all,key)=>avg(all,d=>yes(d.propulsion==="CyborgLegs"));
    const range=a=>avg(a,d=>(d.range||0)/2048);
    const army=units.length/Math.max(1,getDroidLimit(me));
    const loss=1-avg(units,d=>d.health/100);
    const raw=[1,army,ratio(units),range(units),loss,combat.length/50,ratio(combat),range(combat),
        avg(combat,d=>d.health/100),avg(combat,d=>dist(home,d)/mapHeight),gameTime/1800000];
    const previous=ctx;
    ctx=raw.map((value,i)=>!previous.length||i<5||i===10?value:0.85*previous[i]+.15*value);
    if(combat.length)lastCombat=gameTime;
    const ids=new Set();
    const batch={};
    function credit(prev,xp,health){
        if(!prev||prev[0]===gameTime||(!lastCombat&&xp===prev[2]&&health===prev[3]))return;
        const [when,k,base,hp]=prev;
        const cur=batch[k]||(batch[k]=[0,0,0]);
        cur[0]+=1;cur[1]+=Math.max(0,xp-base);cur[2]+=Math.max(0,hp-health)/100;
    }
    for(const d of units){
        const gun=d.weapons[0].id;
        ids.add(d.id);
        credit(track.get(d.id),d.experience,d.health);
        track.set(d.id,[gameTime,gun,d.experience,d.health]);
    }
    for(const [id,prev] of track){
        if(!ids.has(id)){
            // A missing friendly combatant counts as loss of its remaining health.
            // Never treat an unseen opponent as a kill.
            credit(prev,prev[2],0);
            track.delete(id);
        }
    }
    if(previous.length&&Object.keys(batch).length)log("XP",[gameTime,previous,batch]);
    for(const k of Object.keys(batch)){
        const [n,gain,harm]=batch[k];
        const row=memory.get(k)||new Array(ctx.length).fill(0);
        const target=(gain-B.loss*harm)*1000/(n*A.period);
        const rate=1-Math.exp(-n*A.period/1000/B.scale);
        const error=target-dot(row,previous);
        for(let i=0;i<row.length;i++)row[i]+=rate*error*previous[i]/dot(previous,previous);
        memory.set(k,row);
    }
    estimate={}; production={};
    for(const k of Object.keys(B.family)){
        const offline=B.model[k]?dot(B.model[k],ctx):0;
        const live=memory.has(k)?dot(memory.get(k),ctx):0;
        estimate[k]=B.adapt*live+B.transfer*offline;
    }
    for(const k of Object.keys(estimate)){
        const list=B.members[B.family[k]];
        const known=list.filter(id=>memory.has(id)||B.model[id]);
        const familyGain=avg(known,id=>estimate[id]);
        production[k]=B.shared*familyGain+(1-B.shared)*estimate[k];
    }
    log("VALUE",[gameTime,ctx,production]);
}
function adjust(h,k){
    if(h==="tank"||h==="borg")return production[k]||0;
    if(h==="lab"){
        const options=B.related[k];
        if(!options||!options.length)return 0;
        return B.study*avg(options,id=>production[id]||0);
    }
    return 0;
}
