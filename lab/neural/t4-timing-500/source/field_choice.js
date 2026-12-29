// Two contextual bandits share observations. The implementation of each
// legal action is separate from the learned decision to take it.
const fcModel=FC.model;
const fcDot=(x,y)=>x.reduce((s,v,i)=>s+v*y[i],0);
const fcSum=(a,f)=>a.reduce((s,v)=>s+f(v),0);
const fcLedger=new Set();
let fcPrevious=null,fcNext=0,fcStance=null,fcObjective=null,fcOrder=null,fcStudy=null;
let fcHome=null;
function fcChoose(actions,x) {
    const predictions=actions.map(k=>{
        const m=fcModel[k], v=m.inv.map(a=>fcDot(a,x));
        const mean=fcDot(v,m.b), uncertainty=Math.sqrt(Math.max(0,fcDot(v,x)));
        const value=mean+(FC.training?FC.exploration*uncertainty:0);
        return [k,mean,uncertainty,value];
    });
    const peak=Math.max(...predictions.map(s=>s[3]));
    let i=predictions.findIndex(s=>s[3]===peak);
    if(FC.training){
        const weights=predictions.map(s=>Math.exp((s[3]-peak)/FC.temperature));
        let r=Math.random()*fcSum(weights,v=>v);
        i=0;while(i+1<weights.length&&(r-=weights[i])>0)i++;
    }
    return [actions[i],predictions];
}
function fcLearn(k,x,r){
    const m=fcModel[k],u=m.inv.map(a=>fcDot(a,x)),d=1+fcDot(x,u);
    for(let i=0;i<x.length;i++){
        m.b[i]+=r*x[i];
        for(let j=0;j<x.length;j++)m.inv[i][j]-=u[i]*u[j]/d;
    }
}
function fcObserve(base){
    const sites=[];
    for(const item of FC.structures){
        for(const s of enumStruct(me,item.key)){
            sites.push({s,item});
            if(s.status===BUILT&&!fcLedger.has(s.id)){
                fcLedger.add(s.id);
                g2emit("FORT",[gameTime,s.id,s.x,s.y,item.key,item.role]);
            }
        }
    }
    return sites;
}
function fcPrepare(fac,foe) {
    // Search the actual land in front of the full base. Leave a continuous
    // passage to the enemy and the factory exits unobstructed.
    const dir=Math.sign(foe.y-home.y)||1;
    const depth=p=>dir*(p.y-home.y);
    const edge=Math.max(0,...fac.map(f=>depth(f)+2));
    const mid=fac.length?g2avg(fac,f=>f.x):home.x;
    const centre=home.y+dir*edge;
    const plots=[];
    for(let z=1;z<=2*FC.reach;z++){
        let y=centre+z*dir;
        if(y<1||y>=mapHeight-1)continue;
        for(let x=1;x<mapWidth-1;x++){
            if(Math.abs(x-mid)<=2)continue;
            const t=terrainType(x,y);
            if(t!==TER_CLIFFFACE&&t!==TER_WATER)plots.push({x,y,z});
        }
    }
    return {dir,mid,centre,plots};
}
function fcSite(item,trucks,sites,threat,base){
    const {dir,mid,centre,plots}=fcHome;
    const taken=new Set(base.map(s=>s.y*mapWidth+s.x));
    const def=sites.map(v=>v.s);
    const tx=threat?threat.x:mid;
    const exit=base.filter(s=>s.stattype===FACTORY||s.stattype===CYBORG_FACTORY||s.stattype===REPAIR_FACILITY);
    const choices=[];
    for(const p of plots){
        if(taken.has(p.y*mapWidth+p.x)||exit.some(s=>distBetween(s,p)<4))continue;
        const nearest=def.length?Math.min(...def.map(s=>distBetween(p,s))):Infinity;
        const pathCost=Math.min(...trucks.map(d=>distBetween(p,d)));
        // Local geometry assigns sites, never the decision to spend power.
        const align=def.length?Math.abs(nearest-(item.role==="wall"?1:FC.reach/2)):0;
        const access=Math.abs(p.x-tx)+Math.abs(p.x-mid);
        const cost=pathCost/FC.reach+align+access/mapWidth+
            Math.abs(p.z-FC.reach)/FC.reach;
        choices.push({p,cost});
    }
    choices.sort((a,b)=>a.cost-b.cost);
    for(const {p} of choices){
        if(!structureCanFit(item.key,p.x,p.y))continue;
        if(!trucks.some(d=>droidCanReach(d,p.x,p.y)))continue;
        return p;
    }
    return null;
}
function fcStep(armed,threats,own,opp,base,foe,fac,inputs) {
    if(!fcHome)fcHome=fcPrepare(fac,startPositions[enemy]);
    const sites=fcObserve(base);
    const ready=sites.filter(v=>v.s.status===BUILT);
    const threat=threats.length?min(threats,distTo(home)):null;
    if(gameTime>=fcNext){
        const power=playerPower(me)-queuedPower(me);
        const builders=own.filter(d=>d.droidType===DROID_CONSTRUCT);
        const val=d=>(FC.weapons[d.weapons[0]?.id]||0);
        const force=a=>fcSum(a,d=>d.health*.01);
        const assets=a=>fcSum(a,s=>s.health*.01*(s.cost||1));
        const armedHP=force(armed),enemyHP=force(threats);
        const walls=ready.filter(v=>v.item.role==="wall").length;
        const guns=ready.length-walls;
        const advanced=g2avg(armed,d=>Number(d.body==="CyborgHeavyBody"));
        const pair=[armedHP-enemyHP,assets(base)-assets(foe),inputs[10],armed.length,threats.length];
        let gain=null;
        if(fcPrevious){
            const past=fcPrevious.pair;
            // Count casualties between decisions regardless of new production.
            const dead=(ids,list)=>{const live=new Set(list.map(d=>d.id));return ids.filter(i=>!live.has(i)).length;};
            const lost=dead(fcPrevious.our,armed),killed=dead(fcPrevious.their,threats);
            const economic=(ids,list)=>{const live=new Set(list.map(d=>d.id));return fcSum(ids,q=>live.has(q[0])?0:q[1]);};
            const damage=economic(fcPrevious.other,foe)-economic(fcPrevious.base,base);
            const exchange=(killed-lost)/(killed+lost+1);
            const delta=(pair[0]-past[0])/getDroidLimit(me);
            gain=Math.tanh(exchange+delta+damage/FC.economicScale+pair[2]-past[2]);
            if(FC.training){
                fcLearn(fcPrevious.stance,fcPrevious.x,gain);
                fcLearn(fcPrevious.invest,fcPrevious.x,gain);
            }
            g2emit("PAYOFF",[gameTime,gain,killed,lost,damage]);
        }
        const x=[1,inputs[1],inputs[2],Math.tanh(power/FC.economicScale),inputs[6],inputs[9],inputs[10],
            inputs[11],inputs[12],inputs[13],inputs[15],inputs[17],inputs[21],advanced,
            g2avg(armed,val),g2avg(threats,val),walls/(1+ready.length),Math.tanh(guns/FC.reach),
            (armedHP-enemyHP)/getDroidLimit(me),gain||0,
            g2avg(armed,d=>Number(d.weapons[0]?.id==="Cannon6TwinAslt")),
            Math.tanh(ready.length/mapWidth),inputs[23],Math.tanh(pair[1]/FC.economicScale)];
        const manoeuvre=fcChoose(["hold","advance"],x);
        const candidates={};
        const available=FC.structures.filter(a=>isStructureAvailable(a.key,me)&&a.cost<=power);
        const legal=["save"];
        const buildable=builders.filter(d=>!truckBusy(d));
        for(const role of ["wall","gun"]){
            const options=available.filter(q=>q.role===role);
            if(!options.length||!buildable.length)continue;
            const item=max(options,s=>s.value);
            const loc=fcSite(item,buildable,sites,threat,base);
            if(loc){candidates[role]={item,loc};legal.push(role);}
        }
        const targets=new Set(FC.structures.map(a=>a.research));
        const tech=enumResearch().filter(r=>targets.has(r.id));
        if(tech.length&&enumStruct(me,RESEARCH_LAB).length)legal.push("develop");
        const purchase=fcChoose(legal,x);
        const invest=purchase[0];
        fcOrder=candidates[invest]||null;
        fcStudy=invest==="develop"?max(tech,r=>FC.structures.find(i=>i.research===r.id).value).id:null;
        fcStance=manoeuvre[0];
        const heading=threat||startPositions[enemy];
        fcObjective=ready.length?min(ready.map(v=>v.s),distTo(heading)):
            {x:Math.round(fcHome.mid),y:fcHome.centre+fcHome.dir*FC.reach};
        const inventory=a=>a.map(s=>[s.id,s.cost||1]);
        fcPrevious={x,pair,stance:fcStance,invest,our:armed.map(d=>d.id),their:threats.map(d=>d.id),
            base:inventory(base),other:inventory(foe)};
        g2emit("CHOICE",[gameTime,x,manoeuvre,purchase,walls,guns,fcOrder,fcStudy]);
        fcNext=gameTime+FC.interval;
    }
    state=Number(fcStance==="advance");
    if(!state)pos=fcObjective;
    else if(threat)pos=threat;
    else pos=foe.length?min(foe,distTo(home)):startPositions[enemy];
}
function fcDefend(d){
    if(d.order===DORDER_RTR && d.health<100)return;
    if(d.health<repairThreshold*_repairMod[dumbSchema]&&countStruct("A0RepairCentre3",me))
        return g2order(orderDroid,d,DORDER_RTR);
    const side=Math.sign(d.x-fcHome.mid)||1;
    const width=Math.max(1,Math.floor(FC.reach/2));
    const x=g2cap(fcObjective.x+side*(d.id%width),1,mapWidth-2);
    const y=fcObjective.y-fcHome.dir*(1+Math.floor(d.id/width)%width);
    const ok=terrainType(x,y)!==TER_CLIFFFACE&&terrainType(x,y)!==TER_WATER&&droidCanReach(d,x,y);
    const target=ok?{x,y}:{x:Math.round(fcHome.mid),y:fcHome.centre};
    if(distBetween(d,target)<=1)return;
    return g2order(orderDroidLoc,d,DORDER_MOVE,target.x,target.y);
}
function fcBuild(idle){
    if(!fcOrder||!idle.length)return;
    const {item,loc}=fcOrder;
    if(!isStructureAvailable(item.key,me)||playerPower(me)-queuedPower(me)<item.cost||
        !structureCanFit(item.key,loc.x,loc.y))return;
    const can=idle.filter(d=>droidCanReach(d,loc.x,loc.y));
    if(!can.length)return;
    const truck=min(can,distTo(loc));
    const ok=g2order(orderDroidBuild,truck,DORDER_BUILD,item.key,loc.x,loc.y);
    g2emit("SITE",[gameTime,truck.id,item.key,loc.x,loc.y,ok]);
    if(ok)idle.splice(idle.indexOf(truck),1);
    fcOrder=null;
}