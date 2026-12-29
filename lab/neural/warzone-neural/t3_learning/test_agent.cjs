// Simulated orders test. Real match evidence is checked by train.py separately.
const vm = require('node:vm'), fs = require('node:fs'), path = require('node:path');
const assert = require('node:assert/strict');
const T3 = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const calls=[];
const context = {
    T3,me:0,startPositions:[{x:22,y:16},{x:15,y:134}],DROID:1,STRUCTURE:2,DROID_CONSTRUCT:3,
    FACTORY:4,CYBORG_FACTORY:5,DORDER_STOP:1,DORDER_MOVE:2,DORDER_ATTACK:3,DORDER_RTR:14,DORDER_SCOUT:28,
    dump:()=>{},componentAvailable:id=>['Body1REC','wheeled01','MG1Mk1','Spade1Mk1'].includes(id),
    enumResearch:()=>[{id:T3.heads.lab[22],power:10},{id:T3.heads.lab[24],power:5}],
    pursueResearch:(lab,topic)=>{calls.push(['lab',topic]);return true;},
    droidCanReach:()=>true,makeTemplate:(_me,_name,_body,_drive,_empty,part)=>({cost:part==='Spade1Mk1'?62:85}),
    buildDroid:(...args)=>{calls.push(['build',args.at(-1)]);return true;},
    orderDroidLoc:(_d,kind,x,y)=>{calls.push([kind,x,y]);return true;},
    orderDroidObj:(_d,kind,obj)=>{calls.push([kind,obj.id]);return true;},
    orderDroid:(_d,kind)=>{calls.push([kind]);return true;}
};
vm.createContext(context);
const run=s=>vm.runInContext(s,context);
run(fs.readFileSync(path.join(__dirname,'agent.js'),'utf8'));
run('state=Array(26).fill(0); Math.random=()=>.5; visible=[]');
function prefer(head,value){
    const idx=T3.heads[head].indexOf(value);
    assert.ok(idx>=0);
    T3.params['heads.'+head+'.bias'].fill(0)[idx]=100;
}
context.d={id:7,health:55,range:896,x:18,y:20,canHitGround:true,weapons:[{lastFired:0}]};
prefer('order','scout');prefer('x',13);prefer('y',122);
run('command(d,true)');
assert.deepEqual(calls.pop(),[28,13,122]); // Single unit can advance without a minimum group.
prefer('order','rtr');run('command(d,true)');
assert.deepEqual(calls.pop(),[14]);
prefer('order','attack');run('visible=[{x:19,y:21,id:88,type:DROID}];command(d,true)');
assert.deepEqual(calls.pop(),[3,88]);
prefer('order','keep');run('command(d,true)');
assert.equal(calls.length,0);
prefer('lab',T3.heads.lab[24]);run('money=100;labs([{id:1}])');
assert.deepEqual(calls.pop(),['lab',T3.heads.lab[24]]);
prefer('tank','MG1Mk1');run('money=100;plants([{id:1,stattype:4,modules:0}],10,1)');
assert.deepEqual(calls.pop(),['build','MG1Mk1']);
prefer('tank','Spade1Mk1');run('money=70;plants([{id:1,stattype:4,modules:0}],10,1)');
assert.deepEqual(calls.pop(),['build','Spade1Mk1']);
run('money=10;plants([{id:1,stattype:4,modules:0}],10,1)');
assert.equal(calls.length,0);
console.log("Controlled policy changes and legal masks passed");
