// Isolated inputs. No games or saved training data.
const assert=require("node:assert/strict");
let gameTime=300002,released=false,mustering=false,search=false,chosen=true;
const crew={released:true},me=0,wallY=40,uy=1,span=118,DROID_WEAPON=1,DROID=2,DROID_ANY=88;
const enumDroid=()=>[],depth=d=>d.y-16;
const getResearch=()=>({done:true}),playerPower=()=>2600,queuedPower=()=>50;
const burst=["Cannon6TwinAslt","Cannon5VulcanMk1"],anti=["RailGun1Mk1"];
const medium=["Cannon4AUTOMk1","Cannon2A-TMk1","Cannon1Mk1"];
const countDroid=()=>150,getDroidLimit=()=>150;
const samples=[],g2emit=(k,v)=>{if(k==="TIMING")samples.push(v);},debug=()=>{};
let sortie=[],scouts=[],motionState=null,motionEpoch=0,motionSeen={};
const DORDER_ATTACK=3,Stats={Weapon:{Test:{MaxRange:1280}}},nearest=()=>null;
let moves=0;const move=()=>{moves++};
const army=Array.from({length:110},(_,i)=>({x:12,y:25,id:i,health:93,droidType:DROID_WEAPON,weapons:[{id:"Cannon6TwinAslt",fullname:"Test"}]}));
const foes=[{type:DROID,x:10,y:43,health:72}];
for(let i=0;i<120;i++){
 t4Column(army,foes,false);
 gameTime+=10000;
}
console.log(JSON.stringify(samples));
const force=(u)=>{timingRandom=Math.floor(u*2147483647/16807);};
rally=null;offensive=null;released=false;
force(.9998);t4Column(army,foes,false);assert(!released);
gameTime+=10000;force(.0001);t4Column(army,foes,false);assert(released&&offensive);
gameTime+=500;force(.0001);t4Column(army,foes,false);assert(released);
gameTime+=9500;force(.9998);t4Column(army,foes,false);assert(released);
gameTime+=10000;force(.0001);moves=0;t4Column(army,foes,false);assert(!released&&rally&&moves===110);