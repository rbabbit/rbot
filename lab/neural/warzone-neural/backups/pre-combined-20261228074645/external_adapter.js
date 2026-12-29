/* Local Warzone adapter. Only the external process selects army objectives. */
let contacts=[], roundNo=0;
let labSeq=0, labSent=-1, labWaiting=false, labApplied=0, labLast=-1;
let labAction=null, labReceipts=[], labDeaths=0;
function eventDestroyed(obj) {
    if(obj.player===me && obj.type===DROID) labDeaths++;
}
function labSense(){
    const units=enumDroid(me).filter(guns);
    const avg=(xs,fn)=>xs.length?xs.reduce((s,d)=>s+fn(d),0)/xs.length:0;
    const enemy=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true);
    contacts=enemy.filter(e=>e.type===DROID&&!e.isVTOL&&guns(e));
    const structures=enemy.filter(e=>e.type===STRUCTURE);
    const labs=built(RESEARCH_LAB), factories=built(FACTORY), camps=built(CYBORG_FACTORY);
    const cx=avg(units,d=>d.x), cy=avg(units,d=>d.y);
    const row=gateCounts();
    return {seq:++labSeq,time:gameTime,player:me,width:mapWidth,height:mapHeight,
        home:[home.x,home.y],goal:[goal.x,goal.y],power:playerPower(me),queued:queuedPower(me),
        units:units.length, capacity:getDroidLimit(me),deaths:labDeaths,
        cyborgs:units.filter(rbFire).length,health:avg(units,d=>d.health),
        x:cx,y:cy,spread:avg(units,d=>Math.hypot(d.x-cx,d.y-cy)),
        moving:avg(units,d=>Number(d.order===DORDER_MOVE||d.order===DORDER_SCOUT)),
        enemies:contacts.length,ex:avg(contacts,d=>d.x),ey:avg(contacts,d=>d.y),
        visibleBuildings:structures.length,buildings:enumStruct(me).length,
        labs:labs.length,idle:labs.filter(structureIdle).length,
        factories:factories.length,camps:camps.length,gates:row,
        trucks:enumDroid(me,DROID_CONSTRUCT).length,
        advance:avg(units,d=>uy*(d.y-home.y)/Math.max(1,Math.abs(goal.y-home.y)))};
}
function labProgress(){
    if(!labReceipts.length)return;
    const byId={};
    for(const d of enumDroid(me))byId[d.id]=d;
    for(const r of labReceipts){
        const d=byId[r.id];
        if(d)debug("LAB_POS@"+JSON.stringify({seq:r.seq,id:d.id,time:gameTime,x:d.x,y:d.y,order:d.order}));
    }
    labReceipts=[];
}
function labApply(reply){
    const a=reply.action, want=reply.target;
    if(!Array.isArray(a)||a.length!==6||![5,7,2,3,3,2].every((n,i)=>Number.isInteger(a[i])&&a[i]>=0&&a[i]<n)
       ||!Array.isArray(want)||want.length!==2||!want.every(Number.isInteger)
       ||want[0]<1||want[0]>=mapWidth-1||want[1]<1||want[1]>=mapHeight-1)return;
    labAction=a;
    labApplied=reply.seq;
    labLast=gameTime;
    labWaiting=false;
    rbFirePlan=[50,75,95][a[4]];
    rbTankPlan=135-rbFirePlan;
    const kind=a[2]?DORDER_SCOUT:DORDER_MOVE;
    let accepted=0;
    const group=enumDroid(me).filter(guns);
    for(const d of group){
        const x=Math.max(2,Math.min(mapWidth-3,want[0]+(d.id%7)-3));
        const y=Math.max(2,Math.min(mapHeight-3,want[1]+(Math.floor(d.id/7)%5)-2));
        if(Math.hypot(x-d.x,y-d.y)<2||!droidCanReach(d,x,y))continue;
        if(orderDroidLoc(d,kind,x,y)){
            accepted++;
            const r={seq:reply.seq,time:gameTime,id:d.id,from:[d.x,d.y],target:[x,y],kind};
            labReceipts.push(r);
            debug("LAB_ORDER@"+JSON.stringify(r));
        }
    }
    debug("LAB_ACK@"+JSON.stringify({seq:reply.seq,time:gameTime,action:a,target:want,accepted,eligible:group.length}));
}
function labTick(){
    if(labWaiting){
        const reply=includeJSON("decision.json",true);
        if(reply && reply.seq===labSeq && reply.time===labSent && gameTime-labSent<=5000)labApply(reply);
        if(labWaiting && gameTime-labSent>5000){
            debug("LAB_TIMEOUT@"+labSeq);
            labWaiting=false;
        }
    }
    if(labReceipts.length && gameTime-labLast>=3000)labProgress();
    if(!labWaiting && (labSent<0 || gameTime-labSent>=10000)){
        labProgress();
        const frame=labSense();
        labSent=gameTime;
        labWaiting=true;
        debug("LAB_OBS@"+JSON.stringify(frame));
    }
}
setTimer("labTick",200);
setTimer("rbProduce",800);
setTimer("rbWall",500);
