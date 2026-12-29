// Tactical execution. The sampled policy chooses roles, spending and objectives.
// A held advance keeps its sampled lane and order. Roles still update every tick.
const pushTicks=1;
let route=null, lastRoles={}, activePlan=null, planSeq=0, used=0;
let escaped=0, withdrawing={};
const fallingBack=new Set();
function respondToContact(){
    // Continue macro orders when nothing is in reach. Never pull a damaged
    // unit out of a repair order or rely on objects cached from an earlier tick.
    if(!labAction||gameTime-labLast<3000)return;
    const targets=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
        .filter(e=>e.type===STRUCTURE||(e.type===DROID&&!e.isVTOL&&guns(e)));
    if(!targets.length)return;
    for(const d of enumDroid(me).filter(guns)){
        if(fallingBack.has(d.id)||d.order===DORDER_RTR||d.order===DORDER_ATTACK)continue;
        const e=focus(d,targets);
        if(e&&distance(d,e)<=d.range/tileUnits&&orderDroidObj(d,DORDER_ATTACK,e)){
            debug("LAB_FOCUS@"+JSON.stringify([gameTime,d.id,e.id,d.weapons[0].lastFired]));
        }
    }
}
setTimer("respondToContact",1000);
function credit(...heads){
    for(const index of heads)used|=1<<index;
}
// Engine positions are in tiles. Droid.range is returned in world units.
const tileUnits=128;
function focus(d,targets){
    if(!d.canHitGround)return null;
    const reach=Math.max(1,d.range/tileUnits);
    let best=null,score=Infinity;
    for(const e of targets){
        const dist=distance(e,d);
        if(dist>reach+2)continue;
        const plant=e.type===STRUCTURE&&[FACTORY,CYBORG_FACTORY,VTOL_FACTORY].includes(e.stattype);
        // Nearby units share the preference for a vulnerable target in range.
        const rank=(dist>reach?4:0)+(plant?0:e.type===DROID?1:e.stattype===DEFENSE?2:3);
        const value=rank*1000+e.health+dist;
        if(value<score){score=value;best=e;}
    }
    return best;
}
function readyToPush(n,cap,continuing){
    // Rally before committing. A moving wave can tolerate some casualties.
    return n>=Math.ceil(Math.min(cap,150)*(continuing?0.18:0.42));
}
function feedback(units){
    // Count a damaged unit once per escape, only after it reaches safety.
    for(const d of units){
        if(withdrawing[d.id] && rbY(d.y)<=25 && !contacts.some(e=>distance(e,d)<10)){
            escaped++;delete withdrawing[d.id];
        }else if(d.health>=65)delete withdrawing[d.id];
    }
    return {v:2,seq:labApplied,mask:used,plan:planSeq,escaped};
}
function labApply(reply){
    const a=reply.action;
    if(!Array.isArray(a)||a.length!==jointHeads.length||
        !jointHeads.every((n,i)=>Number.isInteger(a[i])&&a[i]>=0&&a[i]<n))return;
    const group=enumDroid(me).filter(guns).sort((u,v)=>u.id-v.id);
    used=0;
    fallingBack.clear();
    const hold=rbStage===2 && route && (route.mode===1 || route.mode===2) &&
        reply.seq-route.seq<pushTicks && readyToPush(group.length,getDroidLimit(me),true) &&
        !contacts.some(e=>rbY(e.y)<36);
    if(!hold)route={target:reply.target,mode:a[1],kind:a[2],seq:reply.seq};
    labAction=a.slice();
    if(!activePlan || (gameTime>=180000 && (reply.seq-1)%6===0)){
        activePlan=[a[3],a[7]];planSeq=reply.seq;
    }
    if(activePlan){labAction[3]=activePlan[0];labAction[7]=activePlan[1];}
    labApplied=reply.seq;
    labLast=gameTime;
    labWaiting=false;
    rbFirePlan=[50,75,95][a[4]];
    rbTankPlan=135-rbFirePlan;
    const threatened=contacts.filter(e=>rbY(e.y)<48);
    const danger=nearest(threatened,home);
    const defend=Math.ceil(group.length*(danger?[.1,.35,.7]:[0,.08,.2])[a[13]]);
    const scouts=[0,1,3][a[12]];
    const spacing=[0,1,2][a[15]];
    const threshold=[25,45,65][a[14]];
    const requested=route.mode===1||route.mode===2;
    const pushing=requested&&readyToPush(group.length,getDroidLimit(me),hold);
    const repair=built(REPAIR_FACILITY);
    const targets=visibleTargets;
    if(requested&&!pushing)debug("LAB_REGROUP@"+JSON.stringify([reply.seq,group.length]));
    rbStage=pushing&&group.length?2:0;

    let accepted=0;
    lastRoles={main:0,scout:0,defend:0,retreat:0};
    for(const [i,d] of group.entries()){
        let role="main",kind=route.kind?DORDER_SCOUT:DORDER_MOVE;
        let [x,y]=route.target;
        if(d.order===DORDER_RTR && d.health<100 && repair.length)continue;
        if(d.health<threshold){
            role="retreat"; fallingBack.add(d.id); x=home.x; y=rbY(22); kind=DORDER_MOVE;
        }else if(i<scouts){
            role="scout"; x=[5,31,18][i]; y=rbY(mapHeight-32); kind=DORDER_SCOUT;
        }else if(i<defend+scouts||route.mode===3){
            role="defend";
            // Hold the friendly side of the gate. Only chase an actual breach.
            const breach=danger&&rbY(danger.y)<36;
            kind=breach?DORDER_SCOUT:DORDER_MOVE;
            x=danger?danger.x:18; y=breach?danger.y:rbY(31);
        }else if(!pushing){
            kind=DORDER_MOVE;
            y=rbY(26);
        }else if(pushing){
            // Pass through a friendly gate before turning into the base.
            if(rbY(d.y)<39){y=rbY(43);}
            else if(rbY(d.y)>=mapHeight-32){x=goal.x;y=rbY(mapHeight-10);kind=DORDER_SCOUT;}
        }
        const spread=role==="scout"?0:Math.max(1,spacing);
        x=Math.min(mapWidth-4,Math.max(4,x+(d.id%(spacing===0?3:7)-(spacing===0?1:3))*spread));
        y=Math.min(mapHeight-4,Math.max(4,y+(Math.floor(d.id/7)%5-2)*spread));
        const enemy=role==="retreat"?null:focus(d,targets);
        let ok=false;
        if(enemy){
            kind=DORDER_ATTACK;
            x=enemy.x; y=enemy.y;
            ok=orderDroidObj(d,kind,enemy);
        }else if(role==="retreat"&&repair.length){
            const facility=nearest(repair,d);
            kind=DORDER_RTR;
            x=facility.x; y=facility.y;
            ok=orderDroid(d,kind);
        }else if(Math.hypot(x-d.x,y-d.y)>=2&&droidCanReach(d,x,y)){
            ok=orderDroidLoc(d,kind,x,y);
        }
        if(ok){
            if(d.health>=25&&d.health<65)credit(14);
            if(role==="retreat" && rbY(d.y)>30)withdrawing[d.id]=true;
            if(!enemy && role!=="retreat" && i<3)credit(12);
            if(!enemy && kind!==DORDER_RTR && role!=="scout"){
                credit(15);
                if(role!=="retreat"){
                    const low=scouts+Math.ceil(group.length*(danger?.1:0));
                    const high=scouts+Math.ceil(group.length*(danger?.7:.2));
                    if(i>=low && i<high && route.mode!==3)credit(13);
                    if(i>=defend+scouts&&(!requested||pushing))credit(1);
                }
            }
            if(!enemy&&role==="main"){
                if(!pushing||rbY(d.y)<mapHeight-32)credit(0);
                if(pushing&&rbY(d.y)<mapHeight-32)credit(2);
            }
            accepted++;lastRoles[role]++;
            const r={seq:reply.seq,time:gameTime,id:d.id,from:[d.x,d.y],target:[x,y],kind,role,enemy:enemy?enemy.id:null,range:d.range,lastFired:d.weapons[0].lastFired};
            labReceipts.push(r);
            debug("LAB_ORDER@"+JSON.stringify(r));
        }
    }
    debug("LAB_ACK@"+JSON.stringify({seq:reply.seq,time:gameTime,action:a,target:reply.target,
        actual:route.target,pushing,plan:labAction[3],used,roles:lastRoles,accepted,eligible:group.length}));
}
