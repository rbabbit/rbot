// Observer shared with the previous trajectory learner. The original bot owns all tactical orders.
const dcMemory=observer(DC.catalog);
let dcObs,dcStep=-1,dcNext=0,dcChoice=0,dcCount=0,dcPending=[],dcCorrections=new Map();
function dcAvg(a,f){return a.length?a.reduce((v,i)=>v+f(i),0)/a.length:0;}
function dcLog(tag,data){dump(tag+"@"+JSON.stringify(data));}
function eventResearched(r,s,p){
    if(p===me){dcMemory.tech(r.id);dcLog("TECH",[gameTime,r.id]);}
}
function dcObserve(){
    const tick=Math.floor(gameTime/1500);
    if(dcStep===tick)return;
    dcStep=tick;
    const army=enumDroid(me), fighters=army.filter(d=>d.weapons&&d.weapons.length);
    const all=enumStruct(me),built=all.filter(s=>s.status===BUILT);
    const labs=built.filter(s=>s.stattype===RESEARCH_LAB);
    const targets=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
        .filter(o=>o.type===DROID||o.type===STRUCTURE);
    const foes=targets.filter(o=>o.type===DROID);
    const x=dcAvg(fighters,d=>d.x),y=dcAvg(fighters,d=>d.y);
    const v=[gameTime/1800000,Math.min(3,playerPower(me)/3000),queuedPower(me)/3000,
        fighters.length/150,(army.length-fighters.length)/30,fighters.filter(d=>d.propulsion==="CyborgLegs").length/150,
        dcAvg(fighters,d=>d.health)/100,x/37,y/150,dcAvg(fighters,d=>Number(d.order===DORDER_MOVE||d.order===DORDER_SCOUT)),
        dcAvg(fighters,d=>Math.hypot(d.x-x,d.y-y))/50,foes.length/100,dcAvg(foes,d=>d.x)/37,dcAvg(foes,d=>d.y)/150,
        (targets.length-foes.length)/60,all.length/120,labs.length/5,labs.filter(structureIdle).length/5,
        built.filter(s=>s.stattype===FACTORY).length/5,built.filter(s=>s.stattype===CYBORG_FACTORY).length/5,
        enumStruct(me,"A0ResourceExtractor").length/40,enumStruct(me,"A0PowerGenerator").length/10];
    dcObs=dcMemory.frame(gameTime,v,foes.map(d=>[d.id,d.x,d.y,d.weapons.length?d.weapons[0].id:"truck"]));
    dcObs.x.push(state,Math.min(2,teamRatio||0),Math.min(1,enemyDistance/150),rocketRatio,indirectRatio,flamerRatio);
    dcLog("OBS",[gameTime,dcObs.x,dcObs.dead,dcObs.force,fighters.filter(d=>d.weapons[0].lastFired>0).length]);
    if(DC.heads)dcEvaluate();
}
function dcDecide(h,base,options){
    dcObserve();
    const keys=[...new Set([base,...options])];
    if(DC.heads)return dcRank(h,keys);
    // Training games only. Vary among the original top options, never import an outside tactic.
    const picked=keys.length>1 && Math.random()<.24 ? keys[1+Math.floor(Math.random()*(keys.length-1))] : base;
    return {h,base,picked};
}
function dcCommit(d,obj,ok){
    if(!ok)return ok;
    dcLog("ACT",[gameTime,++dcCount,d.h,obj,d.base,d.picked,d.pred||null,d.options||null]);
    if(d.pred)dcPending.push({id:dcCount,d,due:gameTime+DC.horizon[d.h],dead:dcObs.dead,force:dcObs.force});
    return ok;
}
function dcPlan(base){
    if(gameTime>=dcNext){
        const d=dcDecide("plan",base,[0,1]);
        dcCommit(d,me,true);
        dcNext=gameTime+12000;
        dcChoice=d.picked;
    }
    return dcChoice;
}
function dcResearch(lab,research){
    const list=research.map(r=>[r.id,goodResearch2(r.id)]).filter(a=>isFinite(a[1])).sort((a,b)=>a[1]-b[1]);
    if(!list.length)return;
    const d=dcDecide("lab",list[0][0],list.slice(0,3).map(r=>r[0]));
    dcCommit(d,lab.id,pursueResearch(lab,d.picked));
}
function dcTank(f,name,body,prop,weap){
    if(!name)return;
    const d=dcDecide("tank",name,weap.filter(w=>componentAvailable(undefined,w)).slice(0,3));
    const order=[d.picked,...weap.filter(w=>w!==d.picked)];
    return dcCommit(d,f.id,buildDroid(f,d.picked,body,prop,0,0,order,order));
}
function dcBorg(f,w){
    let d=null;
    if(w!=="CyborgSpade"){
        const opts=cyborgWeapon.CANNON.filter(k=>componentAvailable(undefined,k)).slice(0,2);
        if(!componentAvailable(undefined,"Cannon375mmMk1")&&componentAvailable(undefined,"CyborgFlamer01"))opts.push("CyborgFlamer01");
        d=dcDecide("borg",w,opts);
        w=d.picked;
    }
    const ok=buildDroid(f,w,w.includes("Hvywpn")?"CyborgHeavyBody":"CyborgLightBody","CyborgLegs",0,0,w);
    return d?dcCommit(d,f.id,ok):ok;
}