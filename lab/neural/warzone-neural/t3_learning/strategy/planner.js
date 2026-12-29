// Long-horizon preferences enter after the existing tactical network and outcome forecasts.
// None can bypass the engine's availability, cost, factory or visible-target masks.
const macro=T3.strategy;
const [vehicleBias,armourBias,attackBias,studyBias,spendBias]=macro.plan.style;
const families=Object.keys(macro.plan.mix);
const familyOf=k=>brain.catalog.families[brain.catalog.family[k]];
let desired=Object.assign({},macro.plan.mix);
const credit={},issued={},watch=new Map();
let lastReview=-30000,threat=0,enemyReach=0,urgency=0;
for(const k of families){credit[k]={xp:0,harm:0,range:0,n:0};issued[k]=0;}
function scanBattle(units,enemies){
    const live=new Set();
    for(const d of units){
        const k=familyOf(d.weapons[0].id);
        if(!credit[k])continue;
        const c=credit[k], prev=watch.get(d.id),xp=d.experience||0;
        if(prev){
            c.xp+=Math.max(0,xp-prev.xp);
            c.harm+=Math.max(0,prev.hp-d.health)/100;
        }
        watch.set(d.id,{k,xp,hp:d.health});
        live.add(d.id);
        c.range+=(d.range||0)/128;c.n++;
    }
    for(const [id,prev] of watch)if(!live.has(id)){
        credit[prev.k].harm+=prev.hp/100;
        watch.delete(id);
    }
    // Retain a decaying estimate of visible opposition between sightings.
    const armed=enemies.filter(e=>e.weapons&&e.weapons.length);
    const pressure=armed.length/Math.max(1,units.length);
    threat=.9*threat+.1*Math.min(2,pressure);
    if(armed.length)enemyReach=.88*enemyReach+.12*avg(armed,d=>(d.range||0)/128);
    urgency=.9*urgency+.1*avg(armed,d=>1-Math.min(1,dist(home,d)/mapHeight));
    if(gameTime-lastReview<30000)return;
    lastReview=gameTime;
    const signal={};
    let total=0;
    for(const k of families){
        const c=credit[k];
        const reach=c.n?c.range/c.n:0;
        const exchanges=(c.xp-c.harm)/(3+c.xp+c.harm);
        const gap=reach&&enemyReach?clip((reach-enemyReach)/(reach+enemyReach),1):0;
        const score=exchanges+.55*threat*gap;
        desired[k]=macro.plan.mix[k]*Math.exp(1.4*score);
        total+=desired[k];
        signal[k]=[c.xp,c.harm,reach,exchanges];
        c.xp*=.68;c.harm*=.68;c.range=0;c.n=0;
    }
    for(const k of families)desired[k]/=total;
    log("REVIEW",[gameTime,desired,signal,threat,enemyReach,urgency]);
}
function strategicChoice(d){
    const h=d.h,prior=d.winner;
    if(h==="tank"||h==="borg"){
        if(!familyOf(prior.name))return d; // preserve the native constructor choice
        const volume=families.reduce((s,k)=>s+issued[k],0);
        for(const opt of d.options){
            const k=familyOf(opt.name);
            if(!k)continue;
            if(desired[k]){
                const debt=(volume+1)*desired[k]-issued[k];
                opt.score+=1.5+1.15*clip(debt,1.2);
            }
        }
    }else if(h==="lab"){
        for(const o of d.options){
            const detail=macro.tech[o.name];
            if(!detail)continue;
            let direct=0;
            for(const k of families)direct+=desired[k]*(detail[k]||0);
            o.score+=direct*(2.2+.65*studyBias);
            if(detail.armour)o.score+=.4*armourBias;
            if(detail.industry)o.score+=.35*spendBias;
        }
    }else if(h==="plan"){
        for(const o of d.options){
            const mix=brain.plans[o.k];
            const push=mix[H.order.indexOf("attack")]+.5*mix[H.order.indexOf("scout")]-mix[H.order.indexOf("keep")];
            o.score+=push*(.32*attackBias+.24*urgency-.19*threat);
        }
    }
    d.winner=d.options.reduce((a,b)=>a.score>=b.score?a:b);
    d.neural=prior.name;
    return d;
}
function logStrategy(d,id){
    const k=familyOf(d.winner.name);
    if((d.h==="tank"||d.h==="borg")&&desired[k]){
        for(const f of families)issued[f]*=.95;
        issued[k]++;
    }
    log("MACRO",[gameTime,serial,d.h,id,d.neural===undefined?d.winner.name:d.neural,d.winner.name]);
}
function secondaryScore(h,i,raw){
    const key=H[h][i];
    if(h==="body")return raw+1.1*armourBias*macro.hull[key];
    if(h==="drive")return raw-1.1*armourBias*macro.speed[key];
    if(h==="priority"){
        if(key==="lab")return raw+studyBias;
        if(key==="production")return raw+spendBias+threat;
        if(key==="build")return raw-spendBias;
    }
    if((h==="tank"||h==="borg")&&key==="wait"){
        return raw-spendBias+(h==="tank"?-1:1)*vehicleBias;
    }
    return raw;
}
function orderPlants(free){
    // Bid for the next available production slot using planned ratio and current army.
    const share=state[3]>0?1-state[5]/state[3]:.5;
    const diff=.5+.28*vehicleBias-share;
    return free.slice().sort((a,b)=>diff*(Number(a.stattype===CYBORG_FACTORY)-Number(b.stattype===CYBORG_FACTORY)));
}