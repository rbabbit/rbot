// Tactical execution. The sampled policy chooses roles, spending and objectives.
// Lock the research opening and maintain each offensive route for 30 game seconds.
let opening=null, route=null, lastRoles={}, activePlan=null;
function labApply(reply){
    const a=reply.action;
    if(!Array.isArray(a)||a.length!==jointHeads.length||
        !jointHeads.every((n,i)=>Number.isInteger(a[i])&&a[i]>=0&&a[i]<n))return;
    if(!opening)opening=[a[3],a[7]];
    const group=enumDroid(me).filter(guns).sort((u,v)=>u.id-v.id);
    if(!route||(reply.seq-1)%3===0){
        route={target:reply.target,mode:a[1],kind:a[2]};
        // Regroup depleted waves. Never prevent a defence or a scout sortie.
        const minimum=Math.ceil(Math.min(150,getDroidLimit(me))*(rbStage===2 ? .20 : .55));
        if((a[1]===1||a[1]===2)&&group.length<minimum)
            route={target:[reply.target[0],rbY(30)],mode:0,kind:0};
    }
    labAction=a.slice();
    if(gameTime<180000){labAction[3]=opening[0];labAction[7]=opening[1];}
    else if((reply.seq-1)%6===0||!activePlan)activePlan=[a[3],a[7]];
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
    const threshold=[15,35,55][a[14]];
    const pushing=route.mode===1||route.mode===2;
    rbStage=pushing?2:0;
    clearing=pushing;
    if(clearing)parkTrucks(enumDroid(me,DROID_CONSTRUCT));
    let accepted=0;
    lastRoles={main:0,scout:0,defend:0,retreat:0};
    for(const [i,d] of group.entries()){
        let role="main",kind=route.kind?DORDER_SCOUT:DORDER_MOVE;
        let [x,y]=route.target;
        if(d.health<threshold){
            role="retreat"; x=home.x; y=rbY(22); kind=DORDER_MOVE;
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
        if(Math.hypot(x-d.x,y-d.y)<2||!droidCanReach(d,x,y))continue;
        if(orderDroidLoc(d,kind,x,y)){
            accepted++;lastRoles[role]++;
            const r={seq:reply.seq,time:gameTime,id:d.id,from:[d.x,d.y],target:[x,y],kind,role};
            labReceipts.push(r);
            debug("LAB_ORDER@"+JSON.stringify(r));
        }
    }
    debug("LAB_ACK@"+JSON.stringify({seq:reply.seq,time:gameTime,action:a,target:reply.target,
        actual:route.target,plan:labAction[3],roles:lastRoles,accepted,eligible:group.length}));
}
