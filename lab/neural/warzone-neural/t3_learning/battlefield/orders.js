function fieldWork(idle,all){
    const l=lineOfDefence,F=field,occupied=new Set(all.map(p=>tile(p.x,p.y)));
    const busy=new Set([...ordersAt.values()].filter(p=>p.until>gameTime).map(p=>p.builder));
    const taken=new Set(),tasks=[];
    const available=k=>isStructureAvailable(k,me);
    const sites=all.filter(s=>s.status!==BUILT||s.health<93);
    for(const s of sites)tasks.push({x:s.x,y:s.y,target:s,key:s.status===BUILT?"repair":"assist",score:7+(100-s.health)/20});
    function submit(p,key,role,score){
        const i=tile(p.x,p.y);
        if(dry(p.x,p.y)&&!occupied.has(i)&&!ordersAt.has(i)&&T3.costs[key]<=money&&
            (key===oilKey||T3.costs[key]<=F.spend))tasks.push({x:p.x,y:p.y,key,role,score});
    }
    if(F.oils.length&&available(oilKey))for(const o of F.oils)submit(o,oilKey,"oil",16);
    const pending=[...ordersAt.values()];
    if(!F.shop&&available(shopKey)&&!pending.some(p=>p.key===shopKey)){
        for(const side of [1,-1])for(let j=2;j<=4;j++)submit(loc(l.x+side*j,l.z-4),shopKey,"repair bay",8);
    }
    const emplacements=F.cover.concat(pending.filter(p=>inventory.guns[p.key]&&!occupied.has(tile(p.x,p.y))));
    const guns=Object.keys(inventory.guns).filter(k=>T3.costs[k]<=Math.min(money,F.spend)&&available(k));
    const gunScore=k=>{
        const g=inventory.guns[k],reach=g.reach;
        const synergy=desired[g.family]||0;
        return 1.3*synergy+.12*reach+Math.min(1,g.damage/65)-T3.costs[k]/Math.max(120,F.spend)+
            .6*yes(reach>enemyReach)+.3*yes(g.indirect&&emplacements.length>1);
    };
    guns.sort((a,b)=>gunScore(b)-gunScore(a));
    if(guns.length){
        const k=guns[0],r=inventory.guns[k].reach;
        // Place both wings within range of the entrance. Outlying guns cover
        // neighbouring emplacements and exposed oil rather than the entire map.
        const step=Math.max(2,Math.floor(r*.7));
        for(const side of [-1,1])for(let i=0;i*step<=l.half-2;i++){
            const x=l.x+side*(Math.max(2,Math.floor(r*.43))+i*step);
            if(x<l.a||x>l.b)continue;
            const p=loc(x,l.z-2);
            if(!emplacements.some(e=>dist(p,e)<2)){
                const overlap=emplacements.some(e=>dist(p,e)<=Math.min(r,(e.range||r*128)/128));
                submit(p,k,"crossfire",9-i*1.5+yes(overlap)-.3*emplacements.length+F.pressure);
            }
        }
        if(F.forwardOil&&!emplacements.some(e=>dist(e,F.forwardOil)<r*.7)){
            for(const dx of [-2,2])submit(loc(F.forwardOil.x+dx,depth(F.forwardOil)+1),k,"outpost",8);
        }
    }
    const wall=available(wallKey),gate=available(gateKey);
    if(wall||gate){
        for(const side of [-1,1])for(let j=2;j<=l.half;j++){
            const x=l.x+j*side;
            if(x<l.a||x>l.b)continue;
            const isGate=j===2;
            if(isGate?!gate:!wall)continue;
            const p=loc(x,l.z),inRange=emplacements.some(e=>dist(p,e)<(e.range||inventory.guns[e.key]?.reach*128||640)/128);
            submit(p,isGate?gateKey:wallKey,isGate?"gate":"wall",4+2*yes(inRange)-.18*j+doctrine.cover);
        }
    }
    if(!tasks.length)return;
    let routes;
    for(const d of idle){
        if(busy.has(d.id))continue;
        tasks.sort((a,b)=>b.score-a.score+.12*(dist(a,d)-dist(b,d)));
        for(const p of tasks){
            const i=tile(p.x,p.y),key=p.key;
            if(taken.has(i)||ordersAt.has(i)&&!p.target||!droidCanReach(d,p.x,p.y))continue;
            let ok=false;
            if(p.target){
                ok=orderDroidObj(d,key==="repair"?DORDER_REPAIR:DORDER_HELPBUILD,p.target);
            }else{
                const price=T3.costs[key];
                if(price>money||price>F.spend||key===shopKey&&[...ordersAt.values()].some(v=>v.key===shopKey))continue;
                routes=routes||routeMap(all);
                if(!routes(p)||!structureCanFit(key,p.x,p.y))continue;
                ok=orderDroidBuild(d,DORDER_BUILD,key,p.x,p.y);
                if(ok){
                    money-=price;F.spend-=price;
                    ordersAt.set(i,{...p,builder:d.id,until:gameTime+Math.max(18000,1000*dist(p,d)+12000)});
                    routes=null;
                    log("PLACE",[gameTime,d.id,key,p.x,p.y,p.role,price]);
                }
            }
            finish(d.id,ok,["build",key,p.x,p.y]);
            if(ok){taken.add(i);break;}
        }
    }
}
function fieldCommand(d,repairs,targets,op){
    const F=field,l=lineOfDefence,rank=F.ranks.get(d.id),reach=(d.range||0)/128;
    const support=Object.prototype.hasOwnProperty.call(T3.borgs,d.weapons[0].id);
    const rear=!!d.hasIndirect;
    const send=(key,ok,p,id=null)=>{
        if(ok&&key!=="keep"&&key!=="attack")active.delete(d.id);
        finish(d.id,ok,[key,d.x,d.y,p.x,p.y,id,d.order,d.weapons[0].lastFired]);
    };
    const recovering=mending.has(d.id)&&d.health<(repairs?96:63);
    const hurt=d.health<21+doctrine.repair*32+F.pressure*8||op==="rtr"&&d.health<63;
    if(!recovering)mending.delete(d.id);
    if(repairs&&(hurt||recovering)){
        if(d.order===DORDER_RTR){send("keep",true,d);return;}
        if(orderDroid(d,DORDER_RTR)){
            mending.add(d.id);marching.delete(d.id);send("rtr",true,d);return;
        }
    }
    const fallback=(hurt||recovering)&&!F.breach;
    const retreat=F.stance==="regroup"||fallback;
    const wing=F.stance==="advance"&&!rear&&((rank*7)%17)/17<.55*doctrine.flank;
    const baseX=F.stance==="advance"||F.stance==="intercept"?F.focus.x:F.forwardOil?.x||l.x;
    const lane=wing?F.wing:baseX,spacing=(rank%5-2)*1.5;
    const spacingZ=rear?Math.max(3,reach*.55):support?2:Math.max(0,(reach-F.ready)*.45);
    let z=F.march-spacingZ-Math.floor(rank%15/5);
    if(retreat)z=Math.max(l.out+1,l.z-3-(rank%3));
    if(rear&&!retreat)z=Math.max(l.out+1,Math.min(z,F.center+2));
    const engage=targets.filter(e=>dist(d,e)<=reach+(rear||retreat?0:op==="attack"?4:2)&&
        (F.breach||depth(e)<=F.march+reach+3));
    if(!fallback&&engage.length&&(!retreat||depth(d)<=l.z)){
        const neural=point(d,engage);
        let choice,high=-Infinity;
        for(const e of engage){
            const value=(F.guard.get(e.id)||0)+.85*yes(e.id===neural.id)+.95*yes(e.id===F.focus.id)+
                1.75*yes(dist(d,e)<=reach)-.17*dist(d,e)+.65*yes(active.get(d.id)===e.id);
            if(value>high){high=value;choice=e;}
        }
        if(active.get(d.id)===choice.id&&d.order===DORDER_ATTACK){send("keep",true,choice,choice.id);return;}
        if(orderDroidObj(d,DORDER_ATTACK,choice)){
            active.set(d.id,choice.id);marching.delete(d.id);send("attack",true,choice,choice.id);return;
        }
    }
    // Pull the centre of the group through the reserved opening before fanning out.
    const crossing=(depth(d)-l.z)*(z-l.z)<=0&&Math.abs(depth(d)-l.z)>2;
    let x=retreat?l.x+spacing:lane+spacing;
    if(crossing){x=l.x+(rank%3-1);z=l.z+(retreat?-2:2);}
    const prev=marching.get(d.id);
    const cmd=retreat||rear||op==="move"||wing?"move":"scout";
    for(const dx of [0,2,-2,4,-4]){
        const p=loc(clampTo(x+dx,2,mapWidth-3),clampTo(z,-home.y+2,mapHeight-home.y-3));
        if(!dry(p.x,p.y)||!droidCanReach(d,p.x,p.y))continue;
        if(dist(p,d)<1.7){
            if(retreat&&d.order===DORDER_ATTACK)send("stop",orderDroid(d,DORDER_STOP),d);
            else send("keep",true,d);
            return;
        }
        if(prev&&prev.cmd===cmd&&dist(prev,p)<3&&gameTime-prev.t<10500&&
            (d.order===DORDER_MOVE||d.order===DORDER_SCOUT)){send("keep",true,p);return;}
        const ok=orderDroidLoc(d,cmd==="move"?DORDER_MOVE:DORDER_SCOUT,p.x,p.y);
        if(ok){
            marching.set(d.id,{...p,cmd,t:gameTime});
            log("ROLE",[gameTime,d.id,retreat?"withdraw":rear?"artillery":wing?"flank":support?"support":"front",p.x,p.y]);
        }
        send(cmd,ok,p);return;
    }
    send("keep",true,d);
}
