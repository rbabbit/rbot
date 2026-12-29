const brain=columnRox;
const staged={fresh:110,capacity:135,upgraded:40,assault:17,rail:0,superBorg:12,gate:33,breached:false,atCapacity:false,damage:true,loader:true,recent:80};
assert.equal(brain.optionsFor(staged,0)[0],"strike");
assert.equal(brain.optionsFor({...staged,breached:true},0)[0],"");
assert.equal(brain.optionsFor({...staged,fresh:98,upgraded:33},-25)[0],"");
assert.equal(brain.optionsFor({...staged,fresh:98,upgraded:33},0)[0],"strike");
assert.equal(brain.optionsFor({...staged,retry:true,returning:true,home:110},0)[0],"");
assert.equal(brain.optionsFor({...staged,retry:true,previous:122,rest:16000,home:108,superBorg:25},0)[0],"renew");
const contact={hp:56,peak:110,change:-12,engaged:true,front:48,local:50,breach:0};
assert.equal(brain.fate(contact,-18),"withdraw");
assert.equal(brain.fate(contact,0),"go");
assert.equal(brain.fate({...contact,change:5},-18),"go");
assert.equal(brain.fate({...contact,breach:10},0),"base");
assert(Number.isFinite(brain.predictStrength(Array(12).fill(0))));
const next=brain.prioritiesFor({capital:0,proposal:"screen"},k=>k==="R-Struc-Research-Upgrade04");
assert(next.indexOf("R-Struc-Power-Upgrade01")<next.indexOf("R-Wpn-RailGun01"));
assert(next.indexOf("R-Wpn-Cannon-Damage04")<next.indexOf("R-Wpn-Cannon-Damage06"));
assert(next.includes("R-Wpn-PlasmaCannon"));
assert(next.includes("R-Wpn-RailGun03"));
const DROID=87,ENEMIES=12,DORDER_SCOUT=31,DORDER_MOVE=2;
const enumRange=()=>Array.from({length:10},(_,i)=>({id:i+500,type:DROID,weapons:[{id:"Rocket-HvyA-T"}],x:15,y:44}));
units=Array.from({length:60},(_,i)=>({id:100+i,x:18,y:32,health:90,droidType:DROID_WEAPON,weapons:[{id:"Cannon1Mk1"}]}));
brain.observe();
assert.equal(brain.plan.visible,10);
assert.equal(brain.plan.proposal,"screen");
assert(brain.plan.screen>.45);
assert.equal(brain.plan.pressure,10);
assert.equal(brain.plan.history.length,1);
for(let i=0;i<60;i++){
 const d=units[i], left=i%2===0;
 d.x=left?15:21; d.y=left?32:40; d.health=75;
 if(left){d.droidType=DROID_CYBORG;d.order=DORDER_MOVE;}
}
gameTime+=1500;
brain.observe();
const samples=auditEvents.filter(([k])=>k==="PLAN").map(([,v])=>v[1]);
assert.equal(samples.length,2);
for(let n=0;n<2;n++){
 assert.equal(samples[n].length,12);
 samples[n].forEach((value,i)=>assert(Math.abs(value-expectedFeatures[n][i])<1e-8,"input "+i+" actual "+value+" expected "+expectedFeatures[n][i]));
}