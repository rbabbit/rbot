// Small deterministic checks for rare states. These mocks do not establish game performance.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const path=require("node:path");
const scripts=["combined_base.js","combined_production.js","combined_orders.js"]
    .map(f=>fs.readFileSync(path.join(__dirname,f),"utf8")).join("\n");
let army=[],sites=[],orders=[],acks=[],stock=[],oil=[],time=0;
const globals={
    assert,me:0,gameTime:0,mapWidth:37,mapHeight:150,startPositions:[{x:22,y:16},{x:15,y:134}],
    setTimer(){},debug(s){if(s.startsWith("LAB_ACK@"))acks.push(JSON.parse(s.slice(8)))},
    getDroidLimit:()=>150,playerPower:()=>5000,queuedPower:()=>0,
    enumStruct:(player,kind)=>stock.filter(s=>!kind||s.kind===kind),
    enumFeature:player=>{assert.equal(player,0);return oil},
    enumDroid:(player,kind)=>army.filter(d=>!kind||d.droidType===kind),
    isStructureAvailable:()=>true, pickStructLocation:()=>({x:20,y:18}),droidCanReach:()=>true,
    orderDroidLoc:(d,kind,x,y)=>{orders.push([d.id,kind,x,y]);return true},
    orderDroid:(d,kind)=>{orders.push([d.id,kind]);return true},
    orderDroidBuild:(d,order,kind,x,y)=>{sites.push([kind,x,y]);return true},
    jointHeads:[3,4,2,3,3,2,3,2,2,2,2,2,3,3,3,3]
};
for(const k of ["DORDER_SCOUT","DORDER_MOVE","DORDER_ATTACK","DORDER_REPAIR","DORDER_BUILD","DORDER_RTR","DORDER_STOP","DORDER_DEMOLISH","DORDER_HELPBUILD","REPAIR_FACILITY","DROID_CONSTRUCT","BUILT","FACTORY","CYBORG_FACTORY","VTOL_FACTORY","DROID","STRUCTURE","DEFENSE"])
    globals[k]=k;
const context=vm.createContext(globals);
const run=s=>vm.runInContext(s,context);
// Mirror train_combined.make_controller(hold_push=True) for BFC.
run(scripts.replace("const pushTicks=1;","const pushTicks=6;"));
const truck={id:200,x:18,y:22,droidType:"DROID_CONSTRUCT",order:"DORDER_BUILD"};
function decision(seq,size){
    orders=[];
    army=[truck,...Array.from({length:size},(_,id)=>({id,x:10,y:24,health:100,range:1280,
        canHitGround:true,weapons:[{lastFired:0}]}))];
    globals.gameTime=time+=10000;
    run("labApply({action:[0,1,1,0,0,0,0,0,0,1,1,0,0,0,0,0],target:[9,122],seq:"+seq+"});rbWall()");
    assert(!orders.some(o=>o[0]===truck.id));
    return acks.at(-1).pushing;
}
assert.equal(decision(1,30),false);
assert.equal(decision(2,30),false);
assert.equal(decision(3,63),true);
assert.equal(decision(4,30),true);
assert.equal(decision(5,26),false);
assert.equal(run("focus({x:0,y:0,range:1280,canHitGround:true},[{type:DROID,health:10,x:13,y:0}])"),null);
assert.equal(run("focus({x:0,y:0,range:1280,canHitGround:true},[{type:DROID,health:1,x:8,y:0},{type:STRUCTURE,stattype:FACTORY,health:80,x:7,y:0}]).x"),7);
stock=[{kind:"A0ResourceExtractor",x:12,y:12}];
run("used=0;managementInfrastructure([{id:42}],()=>{})");
assert.equal(run("used"),256);
assert.equal(sites.length,0);
run("labAction[8]=1;managementInfrastructure([{id:42},{id:43}],()=>{})");
assert.deepEqual(sites,[["A0PowerGenerator",20,18]]);
stock.push({kind:"A0PowerGenerator",x:20,y:18});
oil=[{x:8,y:12}];
run("managementInfrastructure([{id:42},{id:43}],()=>{})");
assert.deepEqual(sites.at(-1),["A0ResourceExtractor",8,12]);
assert.equal(sites.length,2);
console.log("Passed controller checks for launch, regroup, safe builders, targeting and resource recovery.");
