// t3-bot experimental controller, Warzone 4.7, 1v1 ground combat.
// Standalone episodic policy. Joint actions use correlated sampling, not independent PPO.
const A=T3.traits;
// Recurrent linear readout of army density, relative strength, contact and previous intent.
// Every coefficient is part of the trainable genome. No waypoint or trigger is mandatory.
let plan=0,actor,nearby,front=0;
function strategy(units,enemies){
    const cap=Math.max(1,getDroidLimit(me));
    const strength=units.length/cap;
    const features=[1,strength,enemies.length/cap,state[10],state[6],plan,state[0]];
    plan=Math.tanh(dot(A.plan,features)+A.offset+A.mass*strength+A.contact*enemies.length/cap+A.inertia*plan);
    front=home.y+(goal.y-home.y)*(A.rally+(1-A.rally)*(1+plan)/2);
    log("PLAN",[gameTime,plan,front]);
}
let epoch=-1, noises={}, lastTick=0;
function noise(h,i){
    if(!noises[h])noises[h]=[];
    if(noises[h][i]===undefined)noises[h][i]=-Math.log(-Math.log(Math.max(1e-12,Math.random())));
    return noises[h][i];
}
const home=startPositions[me], goal=startPositions[1-me], H=T3.heads, P=T3.params;
const avg=(a,f)=>a.length?a.reduce((s,v)=>s+f(v),0)/a.length:0;
const yes=x=>Number(!!x);
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const log=(tag,r)=>dump(tag+"@"+JSON.stringify(r));
function dot(w,x,b=0){
    for(let i=0;i<x.length;i++) b+=w[i]*x[i];
    return b;
}
let state, cache, trace, visible, money;
function start(d,targets){
    const local=d?[d.x/37,d.y/150,1-d.health/100,(d.range||0)/2048,yes(d.canHitGround)]:[0,0,0,0,0];
    const reach=(d&&d.range||0)/128;
    const nearest=targets&&targets.length?Math.min(...targets.map(o=>dist(d,o))):Infinity;
    local.push(yes(nearest<=reach),Math.min(2,nearest/Math.max(reach,1)));
    const x=state.concat(local);
    cache=P["encoder.weight"].map((w,i)=>Math.tanh(dot(w,x,P["encoder.bias"][i])));
    trace=[local,[]];
}
function finish(id,accepted,info){
    log("DO",[id,yes(accepted),info]);
}
function score(h,i){
    const raw=dot(P["heads."+h+".weight"][i],cache,P["heads."+h+".bias"][i]);
    const key=H[h][i],w=A.trust[h]||0;
    const learned=A.prior[h]?(A.prior[h][key]||0):0;
    let extra=A.bias[h]?(A.bias[h][key]||0):0;
    if(h==="y")extra-=A.focus*Math.abs(key-front)/15;
    if(h==="tank"||h==="borg"){
        const available=money/1000;
        if(key==="wait")extra+=A.reserve*(1-Math.min(available,1))+(h==="borg"?A.idleBorg:A.idleTank);
    }
    if(h==="x")extra-=A.center*Math.abs(key-(goal.x+home.x)/2)/7;
    if(h==="order"){
        const inFlight=actor.order===DORDER_ATTACK || actor.order===DORDER_SCOUT;
        if(key==="keep")extra+=A.settle*yes(inFlight)+A.wounded*yes(actor.order===DORDER_RTR)*(1-actor.health/100);
        if(key==="attack")extra+=A.distance*trace[0][6]+A.far*(actor.range||0)/2048;
        if(key==="attack")extra+=A.engage+A.reach*nearby;
        if(key==="keep")extra+=A.keep*yes(actor.order!==0);
        if(key==="rtr")extra+=A.repair;
        if(key==="scout")extra+=A.scout+A.advance*plan;
    }

    return raw*(1-w)+learned*w+extra+adjust(h,key);
}
function sample(h,ids,z,features){
    const common=h==="x"||h==="y"||h==="order";
    let best=-Infinity,pick=-1,base=-Infinity,alternative=-1;
    const keys=ids||z.map((_,i)=>i);
    const draws=z.map((v,k)=>v+(A.temp[h]||1)*(common?noise(h,keys[k]):-Math.log(-Math.log(Math.max(1e-12,Math.random())))));
    // Keep the original weapon-vs-utility draw, then rescore only the competing guns.
    // This makes the probability of a truck or idle choice invariant to combat XP.
    for(let k=0;k<z.length;k++){
        const i=keys[k];
        const counter=draws[k]-adjust(h,H[h][i]);
        if(counter>base){base=counter;alternative=i;}
    }
    const weapon=h==="tank"||h==="borg";
    if(weapon&&!B.family[H[h][alternative]])return alternative;
    for(let k=0;k<z.length;k++){
        const i=keys[k];
        if(weapon&&!B.family[H[h][i]])continue;
        if(draws[k]>best){best=draws[k];pick=i;}
    }
    if(pick!==alternative)log("SWITCH",[gameTime,h,H[h][alternative],H[h][pick],base,best,ctx]);
    trace[1].push([h,pick]);
    return pick;
}
function choose(h,legal){
    const ids=legal?legal.map(a=>H[h].indexOf(a)):null;
    if(ids&&ids.length===1)return H[h][ids[0]];
    const z=ids?ids.map(i=>score(h,i)):H[h].map((_,i)=>score(h,i));
    return H[h][sample(h,ids,z)];
}
function point(d,items){
    if(items.length===1)return items[0];
    const features=items.map(o=>[o.x/37,o.y/150,(o.health||0)/100,dist(d,o)/150,
        yes(o.type===STRUCTURE),yes(o.canHitGround),yes(o.droidType===DROID_CONSTRUCT),yes(o.stattype===FACTORY),
        yes(dist(d,o)<=(d.range||0)/128),Math.min(2,dist(d,o)/Math.max(1,(d.range||0)/128)),Math.min(2,dist(d,o)/10)]);
    const weights=H.target.map((_,i)=>score("target",i)+A.aim[i]);
    return items[sample("target",null,features.map(x=>dot(weights,x)),features)];
}
const active=new Map();
function command(d,repairs){
    const targets=visible.filter(e=>e.isVTOL?d.canHitAir:d.canHitGround);
    const actions=["keep","stop","move","scout"];
    if(targets.length)actions.push("attack");
    if(repairs&&d.health<100)actions.push("rtr");
    start(d,targets);
    actor=d;nearby=trace[0][5];
    const op=choose("order",actions);
    let x=d.x,y=d.y,ok=true,enemy=null;
    if(op==="attack"){
        const e=point(d,targets);
        x=e.x;y=e.y;enemy=e.id;
        if(d.order===DORDER_ATTACK && active.get(d.id)===e.id){
            finish(d.id,true,["keep",d.x,d.y,x,y,enemy,d.order,d.weapons[0].lastFired]);
            return;
        }
        ok=orderDroidObj(d,DORDER_ATTACK,e);
        if(ok)active.set(d.id,e.id);
    }else if(op==="move"||op==="scout"){
        x=choose("x");y=choose("y");
        ok=droidCanReach(d,x,y)&&orderDroidLoc(d,op==="move"?DORDER_MOVE:DORDER_SCOUT,x,y);
    }else if(op!=="keep"){
        ok=orderDroid(d,op==="stop"?DORDER_STOP:DORDER_RTR);
    }
    if(ok && op!=="attack" && op!=="keep")active.delete(d.id);
    finish(d.id,ok,[op,d.x,d.y,x,y,enemy,d.order,d.weapons[0].lastFired]);
}
function labs(free){
    const pool=new Map(enumResearch().map(r=>[r.id,r.power]));
    for(const lab of free){
        const ids=Array.from(pool.keys()).filter(k=>pool.get(k)<=money && H.lab.includes(k));
        if(!ids.length)break;
        start();
        const id=choose("lab",["wait",...ids]);
        const ok=id==="wait"||pursueResearch(lab,id);
        if(ok&&id!=="wait"){money-=pool.get(id);pool.delete(id);}
        finish(lab.id,ok,["lab",id]);
    }
}
const costs=new Map();
function cost(body,prop,part){
    const id=body+"/"+prop+"/"+part;
    if(!costs.has(id)){
        const t=makeTemplate(me,"t3",body,prop,"",part);
        if(t)costs.set(id,t.cost);
    }
    return costs.has(id)?costs.get(id):Infinity;
}
function plants(free,room,truckRoom){
    const bodies=H.body.filter(b=>componentAvailable(b));
    const drives=H.drive.filter(p=>componentAvailable(p));
    const parts=H.tank.slice(1).filter(k=>componentAvailable(k));
    const robots=H.borg.slice(1).filter(k=>componentAvailable(k)&&componentAvailable(T3.borgs[k])&&componentAvailable("CyborgLegs"));
    for(const f of free){
        if(room<=0)break;
        const borg=f.stattype===CYBORG_FACTORY;
        const pool=borg?robots:parts.filter(p=>p!=="Spade1Mk1"||truckRoom>0);
        const legalBodies=bodies.filter(b=>T3.sizes[b]<=f.modules);
        const affordable=(b,p)=>drives.some(prop=>cost(b,prop,p)<=money);
        const choices=pool.filter(p=>borg?cost(T3.borgs[p],"CyborgLegs",p)<=money:legalBodies.some(b=>affordable(b,p)));
        if(!choices.length||(!borg&&(!legalBodies.length||!drives.length)))continue;
        start();
        const h=borg?"borg":"tank",part=choose(h,["wait",...choices]);
        if(part==="wait"){finish(f.id,true,[h,part]);continue;}
        const body=borg?T3.borgs[part]:choose("body",legalBodies.filter(b=>affordable(b,part)));
        const prop=borg?"CyborgLegs":choose("drive",drives.filter(p=>cost(body,p,part)<=money));
        const t=makeTemplate(me,"t3",body,prop,"",part);
        const ok=t&&t.cost<=money&&buildDroid(f,"t3",body,prop,"","",part);
        if(ok){
            money-=t.cost;room--;
            if(part==="Spade1Mk1")truckRoom--;
        }
        finish(f.id,ok,[h,part,body,prop,t?t.cost:null]);
    }
}
function work(idle,all){
    const damaged=all.filter(s=>s.status===BUILT && s.health<100);
    const sites=all.filter(s=>s.status!==BUILT);
    const oil=enumFeature(me,"OilResource").filter(o=>!all.some(s=>dist(s,o)<=1));
    const kinds=Object.keys(T3.costs).filter(k=>isStructureAvailable(k,me));
    const taken=new Set();
    for(const d of idle){
        const legal=["wait"];
        if(damaged.length)legal.push("repair");
        if(sites.length)legal.push("assist");
        for(const k of kinds)if(T3.costs[k]<=money&&(k!=="A0ResourceExtractor"||oil.length))legal.push(k);
        if(legal.length===1)continue;
        start(d);
        const k=choose("build",legal);
        let ok=true,p=null;
        if(k==="repair"||k==="assist"){
            p=point(d,k==="repair"?damaged:sites);
            ok=orderDroidObj(d,k==="repair"?DORDER_REPAIR:DORDER_HELPBUILD,p);
        }else if(k!=="wait"){
            p=k==="A0ResourceExtractor"?point(d,oil):pickStructLocation(d,k,choose("bx"),choose("by"));
            ok=p&&!taken.has(p.x+","+p.y)&&droidCanReach(d,p.x,p.y)&&orderDroidBuild(d,DORDER_BUILD,k,p.x,p.y);
            if(ok){taken.add(p.x+","+p.y);money-=T3.costs[k];}
        }
        finish(d.id,ok,["build",k,p?p.x:null,p?p.y:null]);
    }
}
function t3Tick(){
    const now=Math.floor(gameTime/A.interval);
    const refresh=epoch!==now;
    if(refresh){epoch=now;noises={};}
    const army=enumDroid(me),all=enumStruct(me),built=all.filter(s=>s.status===BUILT);
    const units=army.filter(d=>d.weapons&&d.weapons.length), trucks=army.filter(d=>d.droidType===DROID_CONSTRUCT);
    visible=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
        .filter(o=>o.type===DROID||o.type===STRUCTURE);
    const e=visible.filter(o=>o.type===DROID);
    const labsBuilt=built.filter(s=>s.stattype===RESEARCH_LAB),freeLabs=labsBuilt.filter(structureIdle);
    const fac=built.filter(s=>s.stattype===FACTORY||s.stattype===CYBORG_FACTORY);
    const free=fac.filter(structureIdle);
    const busy=fac.filter(s=>!structureIdle(s)).map(s=>getDroidProduction(s)).filter(Boolean);
    const cx=avg(units,d=>d.x),cy=avg(units,d=>d.y);
    const isBorg=d=>Object.prototype.hasOwnProperty.call(T3.borgs,d.weapons[0].id);
    state=[gameTime/1800000,Math.min(3,playerPower(me)/3000),queuedPower(me)/3000,units.length/150,trucks.length/30,
        units.filter(isBorg).length/150,avg(units,d=>d.health)/100,cx/37,cy/150,
        avg(units,d=>yes(d.order===DORDER_MOVE||d.order===DORDER_SCOUT)),avg(units,d=>Math.hypot(d.x-cx,d.y-cy))/50,
        e.length/100,avg(e,d=>d.x)/37,avg(e,d=>d.y)/150,(visible.length-e.length)/60,all.length/120,
        labsBuilt.length/5,freeLabs.length/5,fac.filter(s=>s.stattype===FACTORY).length/5,fac.filter(s=>s.stattype===CYBORG_FACTORY).length/5,
        enumStruct(me,"A0ResourceExtractor").length/40,enumStruct(me,"A0PowerGenerator").length/10,home.x/37,home.y/150,goal.x/37,goal.y/150];
    log("FRAME",[gameTime,state,visible.map(e=>[e.id,e.x,e.y,e.type===DROID?((e.weapons&&e.weapons[0])?e.weapons[0].id:"truck"):"s",e.body,e.propulsion])]);
    context(units,e);
    if(refresh)strategy(units,e);
    money=playerPower(me)-queuedPower(me);
    const idle=trucks.filter(d=>![DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR,DORDER_DEMOLISH].includes(d.order));
    const repairs=enumStruct(me,"A0RepairCentre3").some(s=>s.status===BUILT);
    const jobs={};
    if(freeLabs.length)jobs.lab=()=>labs(freeLabs);
    if(idle.length)jobs.build=()=>work(idle,all);
    if(free.length)jobs.production=()=>plants(free,getDroidLimit(me)-army.length-busy.length,
        getDroidLimit(me,DROID_CONSTRUCT)-trucks.length-busy.filter(d=>d.droidType===DROID_CONSTRUCT).length);
    while(Object.keys(jobs).length){
        start();
        const key=choose("priority",Object.keys(jobs));
        finish(me,true,["priority",key]);
        jobs[key]();
        delete jobs[key];
    }
    for(const d of units){
        if(refresh||visible.length||d.order===0 /* native DORDER_NONE, orderdef.h */)command(d,repairs);
    }
}
function eventStartLevel(){
    if(mapWidth!==37||mapHeight!==150){debug("t3 training fixture requires 37x150");return;}
    setTimer("t3Tick",A.period);
    queue("t3Tick",200);
}
function eventDroidBuilt(d,f){if(d.player===me)log("UNIT",[gameTime,d.id,f?f.id:null,d.weapons.length?d.weapons[0].id:d.droidType]);}
function eventStructureBuilt(s,d){if(s.player===me)log("SITE",[gameTime,s.id,s.x,s.y]);}
function eventResearched(r,lab,player){if(player===me)log("TECH",[gameTime,r.id]);}

// Online contextual regression. No weapon names or scripted counters.
// Each observed weapon learns from experience and health deltas in this match.
const B=T3.traits.bandit, track=new Map(), memory=new Map();
let ctx=[],estimate={},production={},lastCombat=0;
function context(units,foes){
    const combat=foes.filter(d=>d.weapons&&d.weapons.length);
    const ratio=all=>avg(all,d=>yes(d.propulsion==="CyborgLegs"));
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
    // Compare gear to its available peers, including while scoring upgrades.
    const keys=Object.keys(estimate);
    const typical=avg(keys.filter(k=>memory.has(k)||B.model[k]),k=>production[k]);
    for(const key of keys)production[key]=Math.max(-6,Math.min(6,production[key]-typical));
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
