// Full-base engineering for T3 Cannon. All durations use simulation time in ms.
const engGate="A0HardcreteMk1Gate",engWall="A0HardcreteMk1Wall",
      engGun="WallTower02",engShop="A0RepairCentre3";
const crew={
    line:[],shops:[],factories:[],released:false,mustered:false,queued:new Set(),
    service:new Set(),jobs:new Map(),retry:new Map(),away:new Set(),alerts:new Map(),
    known:new Map(),recent:new Map(),retreated:new Map(),planFailures:0,prevCount:-1,standby:new Map(),nextEconomy:0
};
const engTile=p=>p.x+p.y*mapWidth;
const engDepth=p=>crew.dir*(p.y-crew.edge);
const engLand=p=>p.x>1&&p.x<mapWidth-2&&p.y>1&&p.y<mapHeight-2&&
    ![TER_CLIFFFACE,TER_WATER].includes(terrainType(p.x,p.y));
const engAt=(a,b)=>a.x===b.x&&a.y===b.y;
function crewReserved(p){
    return crew.line.concat(crew.shops).some(q=>engAt(p,q))||
        (Math.abs(p.x-crew.mid)<2&&engDepth(p)>=0);
}
function crewSetup(fac,trucks){
    crew.dir=Math.sign(startPositions[enemy].y-home.y)||1;
    crew.factories=fac.map(s=>({id:s.id,x:s.x,y:s.y})).sort((a,b)=>a.x-b.x);
    crew.edge=crew.dir*Math.max(...fac.map(f=>crew.dir*f.y));
    crew.mid=Math.round(g2avg(fac,f=>f.x));
    crew.cap=Math.min(15,getDroidLimit(me,DROID_CONSTRUCT));
    crew.shopCap=Math.min(5,getStructureLimit(engShop,me));
    g2emit("STARTCREW",[gameTime,crew.cap,crew.shopCap,crew.factories,
        trucks.map(d=>[d.id,d.x,d.y]),[engGate,engWall,engGun,engShop].map(k=>isStructureAvailable(k,me))]);
}
function crewPlan(trucks){
    // Find a walkable cross-section with a three-tile door centred on the factory row.
    if(crew.line.length||!trucks.length)return;
    const gun=isStructureAvailable(engGun,me)?engGun:"PillBox4";
    if(![gun,engGate,engWall].every(k=>isStructureAvailable(k,me)))return;
    for(const half of [7,6,5,4,3]){
        for(const depth of [8,9,7,10,11,12]){
            const line=[];
            for(let i=-half;i<=half;i++){
                const key=Math.abs(i)<2?engGate:Math.abs(i)===3?gun:engWall;
                const p={x:crew.mid+i,y:crew.edge+crew.dir*depth,key};
                if(!engLand(p)||!structureCanFit(key,p.x,p.y)||!trucks.some(d=>droidCanReach(d,p.x,p.y)))break;
                line.push(p);
            }
            if(line.length!==2*half+1)continue;
            crew.line=line.sort((a,b)=>Math.abs(a.x-crew.mid)-Math.abs(b.x-crew.mid));
            crew.front=depth;
            g2emit("LINE",[gameTime,crew.line]);
            return;
        }
    }
    crew.planFailures++;
}
function crewShops(trucks){
    if(crew.shops.length>=crew.shopCap||!isStructureAvailable(engShop,me))return;
    // 3x3 factories. Offset the garage from the exit, keeping the centre lane clear.
    for(const f of crew.factories){
        if(crew.shops.length>=crew.shopCap)break;
        if(crew.shops.some(p=>p.factory===f.id))continue;
        const side=f.x<crew.mid?-1:1;
        const slots=[];
        for(const z of [3,4,2])for(const dx of [side,-side,2*side,-2*side])
            slots.push({x:f.x+dx,y:f.y+z*crew.dir,key:engShop,factory:f.id});
        const p=slots.find(q=>engLand(q)&&!crewReserved(q)&&!crew.factories.some(a=>a.x===q.x)&&
            structureCanFit(engShop,q.x,q.y)&&trucks.some(d=>droidCanReach(d,q.x,q.y)));
        if(p){crew.shops.push(p);g2emit("GARAGE",[gameTime,p]);}
    }
}
function crewProduction(fac,trucks){
    for(const id of crew.queued){
        const f=fac.find(s=>s.id===id);
        if(!f||structureIdle(f))crew.queued.delete(id);
    }
    // Count both live constructors and the ones in our production queues.
    let need=crew.cap-trucks.length-crew.queued.size;
    if(!crew.released||trucks.length<4||playerPower(me)-queuedPower(me)>300){
        for(const f of fac){
            if(need<=0)break;
            if(!structureIdle(f)||crew.queued.has(f.id))continue;
            if(g2make(f,"Truck",templateBody.VLIGHT,templateProp.LIGHT,0,0,"Spade1Mk1")){
                crew.queued.add(f.id);need--;
                g2emit("HIRE",[gameTime,f.id,trucks.length,crew.queued.size]);
            }
        }
    }
    if(crew.released)dumbProduction();
}
// A hit keeps the affected sector closed even if the shooter moves out of sight.
function crewHit(v) {
    if(!crew.factories.length)return;
    const role=crew.known.get(v.id)?.role;
    if(!role&&v.droidType!==DROID_CONSTRUCT)return;
    const k=engTile(v),previous=crew.alerts.get(k);
    if(!previous)g2emit("HIT",[gameTime,v.id,v.x,v.y,role||"truck",v.health]);
    crew.alerts.set(k,{x:v.x,y:v.y,until:gameTime+9000,role:role||"truck"});
}
function crewWatch(all){
    const observed=new Map();
    for(const s of all){
        const p=crew.line.find(t=>engAt(s,t));
        let role=p?(p.key===engWall?"wall":p.key===engGate?"gate":"gun"):null;
        if(!role&&engDepth(s)>4)role="outpost";
        if(!role)continue;
        const old=crew.known.get(s.id);
        if(old&&old.hp>s.health)crewHit(s);
        observed.set(s.id,{role,hp:s.health,x:s.x,y:s.y,id:s.id});
    }
    for(const [id,old] of crew.known)if(!observed.has(id))crewHit(old);
    crew.known=observed;
    for(const [k,a] of crew.alerts)if(gameTime>=a.until)crew.alerts.delete(k);
    // Use each hostile weapon's actual range in tiles, plus room to turn around.
    const nearby=enumArmy(enemy).filter(d=>d.weapons.length&&engDepth(d)<(crew.front||8)+2*FC.reach+18)
        .map(d=>({x:d.x,y:d.y,r:Math.max(5,(objectWeaponStat(d)?.MaxRange||768)/128+2)}));
    const hits=Array.from(crew.alerts.values());
    crew.risk=p=>nearby.some(t=>(t.x-p.x)**2+(t.y-p.y)**2<=t.r*t.r)||
        hits.some(a=>(a.x-p.x)**2+(a.y-p.y)**2<=64);
    // A passing gap between salvos is not a safe route. Track enemy coverage
    // on the ground even while all builders are in shelter.
    for(const t of nearby){
        const r=t.r+1;
        for(let y=Math.max(1,Math.floor(t.y-r));y<=Math.min(mapHeight-2,t.y+r);y++){
            if((y-crew.edge)*crew.dir>(crew.front||8)+FC.reach+3)continue;
            const w=Math.floor(Math.sqrt(Math.max(0,r*r-(y-t.y)**2)));
            for(let x=Math.max(1,t.x-w);x<=Math.min(mapWidth-2,t.x+w);x++)
                crew.recent.set(y*mapWidth+x,gameTime+9000);
        }
    }
    crew.safe=p=>!crew.risk(p)&&(crew.recent.get(engTile(p))||0)<=gameTime;
    crew.pathClear=(d,p)=>{
        const steps=Math.ceil(distBetween(d,p));
        for(let i=1;i<steps;i+=2){
            if(!crew.safe({x:Math.round(d.x+(p.x-d.x)*i/steps),y:Math.round(d.y+(p.y-d.y)*i/steps)}))return false;
        }
        return true;
    };
}
function crewMove(d,back,occupied){
    // Spread out. Never use a gate, an exit or a planned construction site as parking.
    const choices=[];
    for(const depth of (back?[-6,-4,-8,-2,0,2]:[5,4,3])){
        for(let x=2;x<mapWidth-2;x++){
            const p={x,y:crew.edge+depth*crew.dir};
            if(Math.abs(x-crew.mid)<2||occupied.has(engTile(p))||!engLand(p)||crewReserved(p)||
                crew.factories.some(f=>f.x===x&&depth>=0)||!crew.safe(p))continue;
            const cost=Math.abs(d.x-x)+Math.abs(depth-(back?-5:5))*.6;
            choices.push({p,cost});
        }
    }
    choices.sort((a,b)=>a.cost-b.cost);
    const dest=choices.find(t=>droidCanReach(d,t.p.x,t.p.y))?.p;
    if(!dest){
        if(back){
            g2order(orderDroid,d,DORDER_RTB);
            g2emit("RTB",[gameTime,d.id,d.x,d.y]);
        }
        return;
    }
    occupied.add(engTile(dest));
    if(!back&&distBetween(dest,d)<2){crew.standby.set(d.id,dest);return;}
    if(g2order(orderDroidLoc,d,DORDER_MOVE,dest.x,dest.y)){
        crew.standby.set(d.id,dest);
        g2emit(back?"FALLBACK":"PARK",[gameTime,d.id,d.x,d.y,dest.x,dest.y]);
    }
}
function crewReview(trucks,all){
    const free=[],occupied=new Set(all.map(engTile));
    const ids=new Set(trucks.map(d=>d.id));
    for(const cache of [crew.jobs,crew.standby,crew.service,crew.away,crew.retreated]){
        for(const id of cache.keys())if(!ids.has(id))cache.delete(id);
    }
    for(const p of crew.standby.values())occupied.add(engTile(p));
    const withdrawal=Array.from(crew.alerts.values()).some(a=>a.role!=="truck");
    for(const d of trucks){
        const job=crew.jobs.get(d.id),standby=crew.standby.get(d.id);
        const forward=p=>p&&engDepth(p)>=4;
        const danger=crew.risk(d)||(job&&crew.risk(job))||(standby&&crew.risk(standby))||
            (withdrawal&&(forward(d)||forward(job)||forward(standby)));
        if(danger&&!crew.away.has(d.id)){
            if(job)crew.retry.set(engTile(job),gameTime+10000);
            crew.jobs.delete(d.id);crew.standby.delete(d.id);crew.away.add(d.id);
            crew.retreated.set(d.id,gameTime);
            if(!crew.risk(d)&&engDepth(d)<0){
                // A destination can become unsafe while the worker is still at home.
                g2order(orderDroid,d,DORDER_STOP);
                g2emit("CANCEL",[gameTime,d.id,d.x,d.y]);
            }else crewMove(d,true,occupied);
            continue;
        }
        if(crew.away.has(d.id)){
            if(standby&&distBetween(standby,d)<=2){
                g2emit("SHELTER",[gameTime,d.id,d.x,d.y]);
                crew.standby.delete(d.id);
            }else if(d.order===DORDER_MOVE&&standby&&gameTime-crew.retreated.get(d.id)<15000)continue;
            if(crew.risk(d)&&gameTime-crew.retreated.get(d.id)>14000){
                crew.retreated.set(d.id,gameTime);
                crewMove(d,true,occupied);
                continue;
            }
            if(danger||gameTime-crew.retreated.get(d.id)<6000)continue;
            crew.away.delete(d.id);
            g2emit("CLEAR",[gameTime,d.id,d.x,d.y]);
        }
        if(d.order===DORDER_RTR&&d.health<100)continue;
        if(d.health<55&&all.some(s=>s.stattype===REPAIR_FACILITY&&s.status===BUILT)){
            crew.jobs.delete(d.id);g2order(orderDroid,d,DORDER_RTR);continue;
        }
        if(job){
            const s=all.find(t=>engAt(t,job));
            const done=s&&s.status===BUILT&&(job.op!=="repair"||s.health>=99.99)&&
                (job.modules===undefined||s.modules>job.modules);
            if(!done){
                const distance=distBetween(d,job);
                if(distance<job.best||job.hp!==s?.health||d.action===DACTION_BUILD){
                    job.last=gameTime;job.best=distance;job.hp=s?.health;
                }
                if(gameTime-job.last<14000&&(gameTime-job.start<2500||truckBusy(d)||
                    [DORDER_REPAIR,DORDER_BUILD,DORDER_HELPBUILD].includes(d.order)))continue;
                crew.retry.set(engTile(job),gameTime+3000);
            }
            g2emit("TASKEND",[gameTime,d.id,job.op,job.key,job.x,job.y,Boolean(done),s?.id]);
            crew.jobs.delete(d.id);
        }
        free.push(d);
    }
    return {free,occupied,withdrawal};
}
function crewDispatch(state,all){
    const {free,occupied,withdrawal}=state;
    const claimed=new Set(Array.from(crew.jobs.values(),engTile));
    const garages=enumStruct(me,engShop);
    const pending=crew.shops.some(p=>!garages.some(s=>engAt(s,p)&&s.status===BUILT));
    function assign(p,op,key,service=false,target=null){
        if(!free.length||claimed.has(engTile(p))||(crew.retry.get(engTile(p))||0)>gameTime||
            !crew.safe(p)||(withdrawal&&engDepth(p)>=4))return false;
        const can=free.filter(d=>(service?crew.service.has(d.id):(!crew.service.has(d.id)||(!pending&&crew.released)))&&
            (engDepth(p)<4||!crew.retreated.has(d.id)||gameTime-crew.retreated.get(d.id)>=10000)&&
            crew.pathClear(d,p)&&(droidCanReach(d,p.x,p.y)||[1,-1].some(dx=>droidCanReach(d,p.x+dx,p.y)||droidCanReach(d,p.x,p.y+dx))));
        if(!can.length)return false;
        const d=min(can,distTo(p));
        const ok=target?g2order(orderDroidObj,d,op==="repair"?DORDER_REPAIR:DORDER_HELPBUILD,target):
            g2order(orderDroidBuild,d,DORDER_BUILD,key,p.x,p.y);
        if(!ok){crew.retry.set(engTile(p),gameTime+3000);return false;}
        const job={op,key,x:p.x,y:p.y,start:gameTime,last:gameTime,best:Infinity};
        if(op==="module")job.modules=p.modules;
        crew.jobs.set(d.id,job);
        crew.standby.delete(d.id);
        free.splice(free.indexOf(d),1);claimed.add(engTile(p));
        g2emit("TASK",[gameTime,d.id,op,key,p.x,p.y,d.x,d.y]);
        return true;
    }
    function build(p,service){
        const s=all.find(t=>engAt(t,p));
        if(s){
            if(s.status!==BUILT)assign(p,"finish",p.key,service,s);
            else if(s.health<99.99)assign(p,"repair",p.key,service,s);
        }else if(isStructureAvailable(p.key,me)&&structureCanFit(p.key,p.x,p.y))
            assign(p,"build",p.key,service);
    }
    for(const p of crew.shops)build(p,true);
    for(const p of crew.line)build(p,false);
    if(!crew.released)return;
    for(const s of all.filter(s=>s.health<99.99||s.status!==BUILT).sort((a,b)=>a.health-b.health)){
        if(crew.shops.concat(crew.line).some(p=>engAt(s,p)))continue;
        assign(s,s.status===BUILT?"repair":"finish","base",false,s);
    }
    if(fcOrder){
        const {item,loc}=fcOrder;
        if(isStructureAvailable(item.key,me)&&playerPower(me)-queuedPower(me)>=item.cost&&
            !crewReserved(loc)&&structureCanFit(item.key,loc.x,loc.y)&&assign(loc,"field",item.key)){
            g2emit("SITE",[gameTime,Array.from(crew.jobs.keys()).pop(),item.key,loc.x,loc.y,true]);
            fcOrder=null;
        }
    }
    if(free.length&&gameTime>=crew.nextEconomy){
        crew.nextEconomy=gameTime+3000;
        crewEconomy(free,assign);
    }
    if(!withdrawal)for(const d of free){
        // After retreat, leave shelter only for a useful job. Move workers off
        // the doors after a completed job, never rally them into a bombardment.
        if(!crew.standby.has(d.id)&&!crew.away.has(d.id)&&!crew.service.has(d.id)&&
            (!crew.retreated.has(d.id)||engDepth(d)>=4)){
            crewMove(d,false,occupied);
        }
    }
}
function crewEconomy(free,assign){
    const oil=countStruct("A0ResourceExtractor",me);
    const output=Math.min(oil,4*countStruct("A0PowerGenerator",me));
    const aircraft=enumDroid(me,DROID_WEAPON).filter(isVTOL).length;
    const jobs=[["A0LightFactory",Math.floor(2+output/8)],["A0ResearchFacility",5],
        ["A0PowerGenerator",Math.ceil(oil/4)],["A0CyborgFactory",Math.ceil(output/6)],
        ["A0ResearchModule1",5],["A0PowMod1"],["A0CommandCentre",2],["A0FacMod1"],
        ["A0LasSatCommand"],["A0VTolFactory1"],["A0VtolPad",aircraft],["Sys-SensoTowerWS",1],
        ["Sys-CB-Tower01",1],["Emplacement-Howitzer-Incendiary",5],["Emplacement-Howitzer150",10],
        ["X-Super-MassDriver",1],["A0Sat-linkCentre"]];
    if(oil<4*getStructureLimit("A0PowerGenerator",me))
        for(const p of derrickPositions)if(!haveOil(p.x,p.y)&&!crew.risk(p)&&assign(p,"oil","A0ResourceExtractor"))return;
    for(const [key,limit] of jobs){
        if(!isStructureAvailable(key,me)||structureTooMuch(key,limit)||
            Array.from(crew.jobs.values()).some(j=>j.key===key))continue;
        const mod=key in _coreMod;
        const sites=structurePositions(key,home,free.slice(0,3)).filter(Boolean);
        for(const p of sites){
            if(engDepth(p)>2||crewReserved(p)||crew.risk(p))continue;
            if(assign(p,mod?"module":"economy",key))return;
        }
    }
}
function crewTick(){
    const fac=enumStruct(me,"A0LightFactory").filter(s=>s.status===BUILT);
    const trucks=enumDroid(me,DROID_CONSTRUCT);
    if(!crew.factories.length){
        if(!fac.length)return;
        crewSetup(fac,trucks);
    }
    if(crew.prevCount!==trucks.length||gameTime%5000<500||crew.away.size){
        crew.prevCount=trucks.length;
        g2emit("FLEET",[gameTime,trucks.map(d=>[d.id,d.x,d.y,d.order,d.action,d.health])]);
    }
    if(!crew.mustered&&trucks.length>=crew.cap){
        crew.mustered=true;
        g2emit("MUSTER",[gameTime,trucks.length]);
    }
    if(crew.mustered&&trucks.length){
        const all=enumStruct(me);
        crewPlan(trucks);
        crewWatch(all);
        const state=crewReview(trucks,all);
        if(crew.service.size<4){
            const prior=crew.service.size;
            const candidates=state.free.filter(d=>!crew.service.has(d.id)).sort((a,b)=>engDepth(a)-engDepth(b));
            while(candidates.length&&crew.service.size<Math.min(4,Math.max(0,trucks.length-1)))
                crew.service.add(candidates.shift().id);
            if(crew.service.size!==prior)g2emit("CREW",[gameTime,Array.from(crew.service)]);
        }
        crewShops(trucks);
        if(!crew.released){
            const line=crew.line.map(p=>enumStruct(me,p.key).find(s=>engAt(p,s)&&s.status===BUILT));
            const ready=line.length>0&&line.every(Boolean);
            // Keep the AI playable on maps that cannot physically fit a defence line.
            if((ready&&trucks.length>=crew.cap)||crew.planFailures>=30){
                crew.released=true;
                g2emit("RELEASE",[gameTime,trucks.length,ready,line.map(s=>s&&[s.id,s.x,s.y])]);
            }
        }
        crewDispatch(state,all);
    }
    crewProduction(fac,trucks);
}