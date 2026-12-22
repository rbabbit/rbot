const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync('balanced.js','utf8').split('// One local coin toss')[1].split('function brandBuild')[0];
const code=src.slice(src.indexOf('let cannonChoice'));
const ctx={DROID:0,guns:e=>!!e.weapons,depth:e=>e.depth,span:118,debug:()=>{}};
vm.runInNewContext(code+`
const units=(id,n=4,depth=44)=>Array.from({length:n},()=>({type:DROID,depth,weapons:[{id}],canHitGround:true}));
let gameTime=10,phase=0,siege=false,firstLine=0,missiles=false;
let draws=0;const roll=Math.random;
Math.random=()=>{draws++;return roll()};
let wins=0;
for(let i=0;i<10000;i++){
 cannonChoice="";cannonSince=0;brandActive=false;rocketOverride=false;
 gameTime=100;chooseCannon(units("Cannon1Mk1",2));chooseCannon(units("Cannon1Mk1",4,90));
 chooseCannon(units("MG2Mk1"));assert(!cannonSince);
 chooseCannon(units("Cannon2A-TMk1"));gameTime=6099;chooseCannon(units("Cannon2A-TMk1"));assert(!cannonChoice);
 gameTime=6100;chooseCannon(units("Cannon4AUTOMk1"));assert(cannonChoice);
 const first=cannonChoice;if(brandActive)wins++;
 for(let j=0;j<20;j++){gameTime+=500;chooseCannon(units("Cannon6TwinAslt"));assert(first===cannonChoice)}
 chooseCannon(units("Rocket-LtA-T"));assert(!brandActive&&rocketOverride);
}
assert(draws===10000);
console.log({draws,Brandox3:wins,Classic:draws-wins});
`,{...ctx,assert,console})
