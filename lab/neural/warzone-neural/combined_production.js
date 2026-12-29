// Reserve only power that the native research item or template actually costs.
const earlyResearch=[
    ["R-Defense-HardcreteWall","R-Defense-HardcreteGate","R-Defense-WallTower02"],
    ["R-Wpn-Flamer01Mk1"],["R-Vehicle-Prop-Halftracks"],["R-Wpn-Cannon1Mk1"],[]
];
function researchOrders(money){
    const labs=built(RESEARCH_LAB).sort((a,b)=>a.id-b.id);
    if(!labs.some(structureIdle))return money;
    const available=new Map(enumResearch().map(r=>[r.id,r]));
    const plan=labAction?labAction[3]:0;
    const priorities=rbLabs.flat();
    for(const [i,lab] of labs.entries()){
        if(!structureIdle(lab)||!available.size)continue;
        const early=earlyResearch[i%5],lane=rbLabs[i%5];
        const topics=plan===0?early.concat(lane,priorities):
            plan===1?lane.concat(early,priorities):priorities.concat(early);
        if(labAction&&labAction[7])topics.reverse();
        topics.unshift(opening[i%5]);
        for(const goalId of new Set(topics)){
            const target=getResearch(goalId,me);
            if(!target||target.started||target.done)continue;
            const item=available.get(goalId)||findResearch(goalId,me).find(x=>available.has(x.id));
            if(!item||item.power>money)continue;
            if(money<900)credit(6);
            if(labAction&&money<[0,300,900][labAction[6]])break;
            if(!pursueResearch(lab,item.id))continue;
            available.delete(item.id);
            if(goalId!==opening[i%5])credit(3,7);
            money-=item.power;
            debug("LAB_RESEARCH@"+JSON.stringify([labApplied,item.id,goalId,item.power,lab.id]));
            break;
        }
    }
    return money;
}
function design(name,body,prop,part){
    if(![body,prop,part].every(id=>componentAvailable(id)))return null;
    const args=[name,body,prop,"","",part];
    const template=makeTemplate(me,name,body,prop,"",part);
    return template?{args,cost:template.cost,part}:null;
}
function rbProduce(){
    if(!labAction)return;
    let money=researchOrders(spare());
    const army=enumDroid(me),plants=built(FACTORY),camps=built(CYBORG_FACTORY);
    const free=plants.filter(structureIdle),freeC=camps.filter(structureIdle);
    if(!free.length&&!freeC.length)return;
    let trucks=army.filter(d=>d.droidType===DROID_CONSTRUCT).length;
    let tanks=army.filter(d=>guns(d)&&d.droidType===DROID_WEAPON).length;
    for(const f of plants){
        if(structureIdle(f))continue;
        const pending=getDroidProduction(f);
        if(pending&&pending.droidType===DROID_CONSTRUCT)trucks++;
        else if(pending&&guns(pending))tanks++;
    }
    let fire=army.filter(rbBorg).length+camps.length-freeC.length;
    const body=componentAvailable("Body11ABT")?"Body11ABT":"Body5REC";
    const cannon=componentAvailable("Cannon4AUTOMk1")?"Cannon4AUTOMk1":"Cannon1Mk1";
    const mrl=componentAvailable("Rocket-MRL-Hvy")?"Rocket-MRL-Hvy":"Rocket-MRL";
    const rockets=free.length?design("Salvo",body,"HalfTrack",mrl):null;
    const flame=componentAvailable("Cyb-Wpn-Thermite")?"Cyb-Wpn-Thermite":"CyborgFlamer01";
    const tank=free.length?design("Cannon",body,"HalfTrack",cannon):null;
    const weapon=componentAvailable("CyborgRocket")?"CyborgRocket":flame;
    const borg=freeC.length?design("Cyborg","CyborgLightBody","CyborgLegs",weapon):null;
    const truckLimit=contacts.some(e=>rbY(e.y)<35)?4:15;
    const truck=trucks<truckLimit&&free.length?design("Truck","Body1REC","wheeled01","Spade1Mk1"):null;
    function produce(f,spec,role){
        if(!spec||money<spec.cost||!buildDroid(f,...spec.args))return false;
        money-=spec.cost;
        debug("LAB_PRODUCE@"+JSON.stringify([labApplied,role,spec.part,spec.cost,f.id,gameTime]));
        return true;
    }
    for(const f of free.slice()){
        if(trucks>=truckLimit)break;
        if(!produce(f,truck,"truck"))break;
        trucks++;
        free.splice(free.indexOf(f),1);
    }
    // Only a small close-screen contingent before ranged cyborgs unlock.
    for(const c of freeC){
        if(weapon!=="CyborgRocket"&&plants.length&&fire>=15)break;
        if(!borg||money<borg.cost)break;
        if(plants.length&&fire>=50&&fire<95)credit(4);
        if(plants.length&&fire>=rbFirePlan)break;
        credit(10);
        if(!labAction[10]||!produce(c,borg,"cyborg"))break;
        fire++;
    }
    for(const f of free){
        const useSalvo=rockets&&(cannon==="Cannon1Mk1"||plants.indexOf(f)%2===0);
        const spec=useSalvo?rockets:tank;
        if(!spec||money<spec.cost)continue;
        if(camps.length&&tanks>=40&&fire<95)credit(4);
        if(camps.length&&tanks>=rbTankPlan&&fire<rbFirePlan)break;
        credit(10);
        if(!labAction[10]||!produce(f,spec,"tank"))break;
        tanks++;
    }
}
function eventDroidBuilt(d,f){
    if(d.player===me)debug("LAB_UNIT@"+JSON.stringify([gameTime,d.id,f?f.id:null,guns(d)?d.weapons[0].id:d.droidType,d.cost]));
}
function eventStructureBuilt(s,d){
    if(s.player===me)debug("LAB_SITE@"+JSON.stringify([gameTime,s.id,d?d.id:null,s.x,s.y,s.stattype]));
}
function eventResearched(r,lab,player){
    if(player===me)debug("LAB_TECH@"+JSON.stringify([gameTime,r.id,lab?lab.id:null]));
}
