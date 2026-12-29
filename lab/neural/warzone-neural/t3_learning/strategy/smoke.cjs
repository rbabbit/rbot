const assert=require("node:assert/strict"),fs=require('node:fs'),vm=require('node:vm');
const c={me:0,startPositions:[{x:22,y:16},{x:15,y:134}],gameTime:202,dump:()=>{},mapWidth:37,mapHeight:150};
vm.createContext(c);
const run=s=>vm.runInContext(s,c);
run(fs.readFileSync(process.argv[2],"utf8"));
run('state=Array(26).fill(0);state[4]=4/30;visible=[];observe([]);scanBattle([],[]);start();Math.random=()=>.5;strategy()');
assert.equal(run('choose("tank",["Spade1Mk1"])'),'Spade1Mk1');
assert.ok(run('Object.values(desired).reduce((a,b)=>a+b,0)===1'));
assert.ok(run('["body","drive","tank","borg","priority","lab"].every(h=>H[h].every((v,i)=>Number.isFinite(score(h,i))))'));
assert.ok(run('Object.keys(macro.plan.mix).every(f=>Object.values(macro.tech).some(v=>v[f]===1))'));
const old=run('JSON.stringify(desired)');
run('gameTime+=31000;credit[families[0]].harm=20;scanBattle([],[])');
assert.notEqual(old,run('JSON.stringify(desired)'));
assert.ok(run('desired[families[0]]<macro.plan.mix[families[0]]'));
console.log("Legal actions, research links, dynamic reweighting and neural scores verified")