const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const T3=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
let logs=[],calls=[];
const context={T3,gameTime:202,me:0,startPositions:[{x:22,y:16},{x:15,y:134}],DROID:1,STRUCTURE:2,DROID_CONSTRUCT:3,
    FACTORY:4,CYBORG_FACTORY:5,DORDER_STOP:1,DORDER_MOVE:2,DORDER_ATTACK:3,DORDER_RTR:14,DORDER_SCOUT:28,
    dump:s=>logs.push(s),componentAvailable:id=>['Body1REC','wheeled01','MG1Mk1','Spade1Mk1'].includes(id),
    enumResearch:()=>[{id:T3.heads.lab[22],power:10},{id:T3.heads.lab[24],power:5}],
    pursueResearch:(lab,topic)=>{calls.push(['lab',topic]);return true;},
    droidCanReach:()=>true,makeTemplate:(_me,_name,_body,_drive,_empty,part)=>({cost:part==='Spade1Mk1'?62:85}),
    buildDroid:(...args)=>{calls.push(['build',args.at(-1)]);return true;},
    orderDroidLoc:(_d,kind,x,y)=>{calls.push([kind,x,y]);return true;},
    orderDroidObj:(_d,kind,obj)=>{calls.push([kind,obj.id]);return true;},
    orderDroid:(_d,kind)=>{calls.push([kind]);return true;}};
vm.createContext(context);
const run=s=>vm.runInContext(s,context);
run(['perception.js','policy.js','native.js'].map(f=>fs.readFileSync(path.join(__dirname,f),'utf8')).join('\n'));
run('state=Array(26).fill(0);state[4]=4/30;Math.random=()=>.5;visible=[];observe([]);strategy()');
const before=run('predict("tank",1).pred');
run('gameTime=1702;observe([[1,1,2,"MG1Mk1"]])');
assert.notDeepEqual(run('predict("tank",1).pred'),before);
// Disable the legitimate idle option only in this mock to exercise both adapters.
for(const key of ['tank','lab'])T3.params['heads.'+key+'.bias'][0]=-100;
run('money=10;plants([{id:1,stattype:4,modules:0}],10,1)');
assert.equal(calls.length,0);
run('money=70;plants([{id:1,stattype:4,modules:0}],10,1)');
assert.deepEqual(calls.pop(),['build','Spade1Mk1']);
run('labs([{id:2}]);gameTime=95000;observe([])');
assert.ok(run('corrections.size>=2 && agenda.length===0'));
assert.ok(!logs.some(s=>s.includes('null')));
assert.ok(run('brain.plans.every(p=>p.length===H.order.length+2)'));
console.log('Fixture checks passed: observation sensitivity, budget, legal orders and delayed feedback');