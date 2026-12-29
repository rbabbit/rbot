// T3 ground tactics for the existing two-player, north/south training fixture.
const terrainCache=new Map(), ordersAt=new Map(), marching=new Map(), mending=new Set();
const doctrine=macro.plan.layout, inventory=macro.field;
const wallKey="A0HardcreteMk1Wall",gateKey="A0HardcreteMk1Gate",shopKey="A0RepairCentre3",oilKey="A0ResourceExtractor";
const signY=Math.sign(goal.y-home.y), depth=p=>(p.y-home.y)*signY;
const tile=(x,y)=>y*mapWidth+x, loc=(x,z)=>({x:Math.round(x),y:home.y+signY*Math.round(z)});
const clampTo=(n,a,b)=>Math.max(a,Math.min(n,b));
let lineOfDefence,field,frontLoss=0,previousForce=0;
function dry(x,y){
    if(x<1||y<1||x>=mapWidth-1||y>=mapHeight-1)return false;
    const i=tile(x,y);
    if(!terrainCache.has(i)){
        const t=terrainType(x,y);
        terrainCache.set(i,t!==TER_WATER&&t!==TER_CLIFFFACE);
    }
    return terrainCache.get(i);
}
function band(z,x){
    const y=loc(0,z).y;
    if(!dry(x,y))return null;
    let a=x,b=x;
    while(dry(a-1,y))a--;
    while(dry(b+1,y))b++;
    return {a,b,z};
}
function survey(fac){
    const out=Math.max(0,...fac.map(f=>depth(f)+(f.stattype===FACTORY?2:1)));
    const center=fac.length?avg(fac,f=>f.x):home.x;
    const span=depth(goal),wish=out+5+doctrine.standoff*span*.09;
    let best=null;
    for(let z=out+4;z<Math.min(span*.4,out+22);z++){
        const x=Math.round(center+(goal.x-center)*z/span),b=band(z,x);
        if(!b||b.b-b.a<6)continue;
        const score=(b.b-b.a)*.75+Math.abs(z-wish);
        if(!best||score<best.score)best={...b,x:clampTo(x,b.a+3,b.b-3),out,score};
    }
    if(!best)best={x:home.x,z:out+6,a:home.x,b:home.x,out};
    best.half=Math.min(Math.floor((best.b-best.a)/2),Math.round(3+(best.b-best.a)*.4*doctrine.cover));
    log("LINE",[gameTime,best]);
    return best;
}
// Test connectivity with every proposed obstruction already on the grid. Gates
// count as solid here, leaving a permanent bypass for friendly traffic.
function routeMap(all){
    const l=lineOfDefence,w=mapWidth,h=l.z+4,mask=new Uint8Array(w*h);
    for(let z=l.out;z<h;z++)for(let x=1;x<w-1;x++)if(dry(x,loc(x,z).y))mask[z*w+x]=1;
    function block(p){
        const z=depth(p);
        if(z>=l.out&&z<h)mask[z*w+p.x]=0;
    }
    all.forEach(block);
    for(const p of ordersAt.values())block(p);
    const entries=field.fac.map(f=>l.out*w+f.x).filter(i=>mask[i]);
    if(!entries.length)entries.push(l.out*w+l.x);
    return p=>{
        const z=depth(p);
        if(z<l.out||z>=h)return true;
        const i=z*w+p.x;
        if(!mask[i]||Math.abs(p.x-l.x)<=1||entries.includes(i))return false;
        const grid=mask.slice(),q=[(h-1)*w+l.x];
        grid[i]=0;
        if(!grid[q[0]])return false;
        grid[q[0]]=2;
        for(let n=0;n<q.length;n++){
            const v=q[n];
            for(const j of [v-1,v+1,v-w,v+w])if(grid[j]===1){grid[j]=2;q.push(j);}
            if(entries.every(k=>grid[k]===2))return true;
        }
        return false;
    };
}
function builtField(s){
    const i=tile(s.x,s.y),p=ordersAt.get(i);
    if(p&&s.player===me){
        log("FORT",[gameTime,s.id,s.x,s.y,p.key,p.role]);
        ordersAt.delete(i);
    }
}
function fieldUpdate(units,all,built,fac,refresh){
    if(!lineOfDefence)lineOfDefence=survey(fac);
    const l=lineOfDefence;
    for(const [key,p] of ordersAt){
        if(gameTime>p.until&&!all.some(a=>tile(a.x,a.y)===key&&a.status!==BUILT))ordersAt.delete(key);
    }
    const live=new Set(units.map(d=>d.id));
    for(const id of marching.keys())if(!live.has(id))marching.delete(id);
    for(const id of mending)if(!live.has(id))mending.delete(id);
    const hostile=visible.filter(o=>o.canHitGround&&!o.isVTOL);
    const close=hostile.filter(o=>depth(o)<l.z+14), breach=close.some(o=>depth(o)<=l.z+3);
    const force=units.reduce((n,u)=>n+u.health/100,0);
    frontLoss=.83*frontLoss+Math.max(0,previousForce-force);
    previousForce=force;
    const danger=hostile.reduce((n,d)=>n+(d.health||50)/100*(d.type===STRUCTURE?1.25:1),0);
    const prepared=Math.max(2,Math.sqrt(fac.length+1)*(1.8-.7*attackBias));
    const pressure=clampTo((close.length+frontLoss)/(force+3)+urgency,0,1);
    const margin=force/(1+danger+frontLoss);
    const fire=units.filter(d=>!d.hasIndirect&&d.health>=45);
    const depths=fire.map(depth).sort((a,b)=>a-b);
    // Keep the main body together without making a new unit at home recall the front.
    const center=depths.length?depths[Math.floor(.65*depths.length)]:avg(units,depth);
    const push=1.5-.8*doctrine.assault-.15*attackBias;
    const advancing=field&&field.stance==="advance";
    const stance=breach?"intercept":margin<push*.63&&hostile.length?"regroup":
        force>=prepared*(advancing?.7:1)&&margin>=push*(advancing?.8:1)?"advance":"screen";
    // Value exposed objectives by actual remaining health, distance and guards.
    const targets=visible.filter(e=>!e.isVTOL);
    const guard=new Map(),front=loc(l.x,center);
    let aim=null,best=-Infinity;
    for(const o of targets){
        const protection=hostile.reduce((v,g)=>v+yes(g.id!==o.id&&dist(g,o)<Math.max(5,(g.range||0)/128)),0);
        const asset=o.stattype===FACTORY||o.stattype===RESOURCE_EXTRACTOR||o.stattype===POWER_GEN;
        const value=2*yes(asset)+1.8*yes(o.canHitGround)+1.7*(1-o.health/100)-.25*protection;
        guard.set(o.id,value);
        const score=value-.15*dist(breach?loc(l.x,l.z):front,o);
        if(score>best){best=score;aim=o;}
    }
    const focus=aim||goal;
    const roads=band(clampTo(Math.round(center+6),l.z,depth(goal)),l.x)||l;
    const lanes=[-1,1].map(side=>{
        const x=clampTo(focus.x+side*Math.max(4,(roads.b-roads.a)*.28),roads.a+1,roads.b-1);
        const danger=hostile.reduce((s,e)=>s+Math.max(0,1-Math.abs(x-e.x)/Math.max(5,(e.range||0)/128)),0);
        return {x,cost:danger+Math.abs(x-l.x)*.06};
    });
    const cover=all.filter(s=>s.stattype===DEFENSE);
    const reserve=clampTo(.12+.31*doctrine.budget+.21*pressure-.08*spendBias,.09,.62);
    const baseCash=Math.max(0,money);
    const spend=Math.floor(baseCash*reserve);
    const needWall=!isStructureAvailable(wallKey,me),needGate=!isStructureAvailable(gateKey,me);
    const needBuilder=Math.sqrt(Math.max(1,fac.length))+pressure*3+yes(built.length<all.length);
    const holdback=(close.length||cover.length<2||!all.some(s=>s.stattype===REPAIR_FACILITY))
        ?Math.min(spend,Math.floor(baseCash*.2)):0;
    const ready=fire.length?avg(fire,d=>(d.range||0)/128):4;
    const rebuild=all.filter(s=>s.stattype===RESOURCE_EXTRACTOR);
    const oils=enumFeature(me,"OilResource").filter(o=>!all.some(s=>dist(o,s)<1)&&
        depth(o)<Math.max(l.z+4,center+2)&&!hostile.some(e=>dist(e,o)<8));
    const forwardOil=rebuild.filter(s=>depth(s)>l.z).sort((a,b)=>depth(b)-depth(a))[0];
    const hold=forwardOil?Math.max(l.z,depth(forwardOil)):l.z;
    const step=Math.max(ready,5)+doctrine.assault*6;
    const march=stance==="advance"?Math.min(depth(goal)+2,Math.max(hold+3,center+step)):
        stance==="intercept"?Math.min(l.z+1,depth(focus)):stance==="regroup"?l.z-3:hold+1;
    field={changed:!field||field.stance!==stance,stance,focus,guard,center,march,cover,fac,pressure,ready,spend,baseCash,oils,forwardOil,
           needWall,needGate,needBuilder,holdback,wing:lanes[0].cost<=lanes[1].cost?lanes[0].x:lanes[1].x,
           shop:all.some(s=>s.stattype===REPAIR_FACILITY),force,breach,
           ranks:new Map(units.map((d,i)=>[d.id,i]))};
    if(refresh)log("STANCE",[gameTime,stance,center,march,field.wing,aim?aim.id:null,force,danger,pressure,spend]);
}
function fieldScore(h,key){
    if(!field)return 0;
    if(h==="lab"&&inventory.tech[key]){
        const kind=inventory.tech[key];
        const needed=kind==="repair"?!field.shop:kind==="wall"?field.needWall:kind==="gate"?field.needGate:field.cover.length<2;
        return needed?3+3*doctrine.budget+field.pressure:0;
    }
    if(h==="priority"){
        if(key==="build")return field.oils.length||field.breach?2:doctrine.budget-.5;
        if(key==="production")return field.force<3||field.breach?1.8:0;
        if(key==="lab")return field.pressure<.2?.55:-.5;
    }
    if(h==="tank"&&key==="Spade1Mk1")return state[4]===0?9:clip(4*(field.needBuilder-state[4]*30),14);
    return 0;
}
