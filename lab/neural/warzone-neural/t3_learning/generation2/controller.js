// The same observer runs on both training slots. No orders or random draws for the teacher.
const g2cap=(v,a,b)=>Math.max(a,Math.min(b,v));
const g2avg=(a,fn)=>a.length?a.reduce((v,x)=>v+fn(x),0)/a.length:0;
const g2emit=(kind,row)=>dump(kind+"@"+JSON.stringify(row));
const g2dot=(w,b,x)=>w.map((v,i)=>v.reduce((n,k,j)=>n+k*x[j],b[i]));
let g2High=2,g2Low=0,g2Until=0,g2Last=null,g2Target=null;
let g2Count={},g2Built={},g2Research=[],g2Rejected=0,g2Overrides=0;
function g2order(fn,d,o,...rest) {
    const ok=fn(d,o,...rest);
    if(ok)g2Count[o]=(g2Count[o]||0)+1;
    else g2Rejected++;
    return ok;
}
function g2make(f,n,...rest){
    const ok=buildDroid(f,n,...rest);
    if(ok)g2Built[n]=(g2Built[n]||0)+1;
    return ok;
}
function g2study(lab,k){
    const ok=pursueResearch(lab,k);
    if(ok)g2Research.push(k);
    return ok;
}
function g2choice(net,x) {
    const h=g2dot(net.w,net.b,x).map(Math.tanh);
    const z=g2dot(net.actor,net.bias,h),q=g2dot(net.q,net.offset,h);
    const best=Math.max(...z),e=z.map(v=>Math.exp(v-best)),den=e.reduce((a,b)=>a+b);
    const p=e.map(v=>v/den);
    let a=z.indexOf(best);
    if(G2.explore){
        let u=Math.random();a=0;
        while(a<p.length-1&&(u-=p[a])>0)a++;
    }
    return [a,p,q];
}
function g2snapshot(){
    if(enemy===me||enemy===undefined)return;
    const own=enumDroid(me),opp=enumDroid(enemy),base=enumStruct(me),foe=enumStruct(enemy);
    const armed=enumArmy(me),threats=enumArmy(enemy),distance=Math.max(1,distBetween(home,startPositions[enemy]));
    const live=armed.filter(d=>d.health>=40),enemyBase=startPositions[enemy];
    const pressure=g2avg(live,d=>1-Math.min(1,distBetween(d,enemyBase)/distance));
    const borg=armed.filter(d=>d.droidType===DROID_CYBORG);
    const fac=base.filter(s=>s.stattype===FACTORY||s.stattype===CYBORG_FACTORY),labs=base.filter(s=>s.stattype===RESEARCH_LAB);
    const vals=[gameTime/5400000,own.length/150,opp.length/150,Math.min(3,playerPower(me)/3000),
        base.length/80,foe.length/80,(own.length-opp.length)/150,
        1, g2cap(teamRatio,0,2)/2,g2cap(enemyDistance/distance,0,1),pressure,
        g2avg(armed,d=>d.health*.01),g2avg(threats,d=>d.health*.01),borg.length/(1+armed.length),
        flamerRatio,rocketRatio,mortarRatio,indirectRatio,state,Number(psi),Math.min(2,_weaponRange/12),
        Math.min(2,_weaponRangeRatio)||0,Math.min(1,attackedByArtillery/100),Math.min(2,queuedPower(me)/3000)];
    // Use the original T3 encoder on its own input scale alongside global intelligence.
    const enc=[vals[0],vals[3],queuedPower(me)/3000,armed.length/150,enumDroid(me,DROID_CONSTRUCT).length/30,
        borg.length/150,vals[11],g2avg(armed,d=>d.x)/37,g2avg(armed,d=>d.y)/150,
        g2avg(armed,d=>Number(d.order===DORDER_MOVE||d.order===DORDER_SCOUT)),
        g2avg(armed,d=>distBetween(d,home))/50,opp.length/100,g2avg(opp,d=>d.x)/37,g2avg(opp,d=>d.y)/150,
        foe.length/60,base.length/120,labs.length/5,labs.filter(structureIdle).length/5,
        fac.filter(s=>s.stattype===FACTORY).length/5,fac.filter(s=>s.stattype===CYBORG_FACTORY).length/5,
        countStruct("A0ResourceExtractor",me)/40,countStruct("A0PowerGenerator",me)/10,
        home.x/37,home.y/150,enemyBase.x/37,enemyBase.y/150,0,0,0,0,0,0,0];
    const x=vals.concat(g2dot(G2.encoder.w,G2.encoder.b,enc).map(v=>.25*Math.tanh(v))).map(v=>Number.isFinite(v)?v:0);
    let high=null,low=null;
    if(!G2.teacher){
        if(gameTime>=g2Until){
            high=G2.stage==="combat"?[2,[0,0,1],[0,0,0]]:g2choice(G2.high,x);
            g2High=high[0];g2Until=gameTime+30000;
        }
        low=g2choice(G2.low,x.concat([0,1,2].map(i=>Number(i===g2High))));
        g2Low=low[0];
        // When there is a viable route, an assault can commit to a reachable economic target.
        if(state===1&&g2High===1&&armed.length&&teamRatio>=.9){
            const sites=foe.filter(o=>(o.stattype===FACTORY||o.stattype===RESEARCH_LAB||o.stattype===POWER_GEN)
                &&droidCanReach(armed[0],o.x,o.y));
            if(sites.length){
                const cost=o=>distBetween(pos||enemyBase,o)+.025*o.health+threats.filter(d=>distBetween(o,d)<7).length;
                pos=sites.find(o=>o.id===g2Target)||min(sites,cost);
                g2Target=pos.id;
            }
        }else g2Target=null;
    }
    const totals=[own.length,opp.length,base.length,foe.length,pressure,
        g2avg(armed,d=>d.health*.01)*armed.length,g2avg(threats,d=>d.health*.01)*threats.length,
        foe.reduce((v,s)=>v+s.health/100,0),base.reduce((v,s)=>v+s.health/100,0)];
    const input=[gameTime,x,high,low,totals,state,pos?[pos.x,pos.y,pos.id||0]:null,
        g2Count,g2Built,g2Research,g2Rejected,g2Overrides,g2High];
    g2emit(G2.teacher?"TEACH":"T3",input);
    g2Count={};g2Built={};g2Research=[];g2Rejected=0;g2Overrides=0;
}
function g2weapon(base,ownAT,ownSupport,enemyTanks,enemyBorgs){
    // Shift the switch point, leaving an adaptive combined-arms option.
    const ratio=(ownAT+1)*(1+enemyBorgs.length)/((1+enemyTanks.length)*(1+ownSupport.length));
    const alternate=templateWeapon.ROCKET2.some(k=>componentAvailable(k));
    if(g2High===0&&ratio<1.85)return templateWeapon.ROCKET;
    if(g2High===1&&ratio>.65&&alternate)return templateWeapon.ROCKET2;
    return base;
}
function g2priority(k){
    const p=researches[k]||1;
    if(g2High===0&&/Rocket|Missile|Metals/.test(k))return p*2.5;
    if(g2High===1&&/MRL|ArtMissile|Sensor|Rocket-Damage/.test(k))return p*3;
    return p;
}
function g2mode(d,stat,proposed){
    // Keep repair, collision, sensor and legality guards in the native adapter.
    if(!stat.FireOnMove)return proposed;
    if(g2Low===2&&distBetween(d,rpos)>10&&d.health<85){
        g2Overrides++;
        return -1;
    }
    const result=g2Low===1?DORDER_PATROL:g2Low===0?DORDER_MOVE:proposed;
    if(result!==proposed)g2Overrides++;
    return result;
}
function g2tick(){
    dumbState();dumbProduction();dumbResearch();dumbTank();dumbTruck();dumbComm();
}
