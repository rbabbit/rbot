// Observations only. Read the native repair actions and positions before T3 orders.
function observeFacilities(own) {
    const centres=enumStruct(me,"A0RepairCentre3").filter(s=>s.status===BUILT);
    if(!centres.length)return;
    const seen=[];
    let mobile=0;
    for(const d of own) {
        if(d.droidType===DROID_REPAIR)mobile++;
        if(d.droidType!==DROID_WEAPON && d.droidType!==DROID_CYBORG)continue;
        if(d.health===100 && d.order!==DORDER_RTR)continue;
        if(!centres.some(s=>(d.x-s.x)**2+(d.y-s.y)**2<=25))continue;
        seen.push([d.id,d.x,d.y,d.health,d.order,d.action]);
    }
    g2emit("FACILITY",[gameTime,centres.map(s=>[s.id,s.x,s.y]),mobile,seen]);
}