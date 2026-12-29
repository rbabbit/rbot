// Recordings from the first build. Visibility alone must not decide the launch.
for(const sample of premature){
 const decision=columnRox.t4Ready(sample);
 assert.equal(columnRox.t4Ready({...sample,enemyHealth:0}),decision);
 assert.equal(columnRox.t4Ready({...sample,enemyHealth:200}),decision);
 assert.equal(columnRox.t4Ready({...sample,upgraded:0,atCapacity:false}),'');
 assert.equal(columnRox.t4Ready({...sample,breached:true}),'');
}
assert.equal(columnRox.t4Ready(ready),'formed');
assert.equal(columnRox.t4Ready({...ready,gate:100}),'');
const back={...ready,retry:true,previous:110,restored:14000,capacity:130,returning:false,home:88,fresh:92,superBorg:24,upgraded:51,recentGate:14,gate:5};
assert.equal(columnRox.t4Ready(back),'reformed');
for(const patch of [{returning:true},{home:25},{previous:130},{recentGate:55},{gate:48},{restored:0},{loader:false},{breached:true},{upgraded:6}]){
 assert.equal(columnRox.t4Ready({...back,...patch}),'');
}
assert.equal(columnRox.t4Ready({...ready,loader:false,atCapacity:true,stalled:true}),'saturated');
assert.equal(columnRox.t4Fail(110,59,51,true,true,true,0),true);
assert.equal(columnRox.t4Fail(110,59,22,true,true,true,0),false);
assert.equal(columnRox.t4Fail(110,59,51,true,true,false,0),false);
assert.equal(columnRox.t4Fail(110,59,51,false,true,true,0),false);
assert.equal(columnRox.t4Fail(110,84,65,true,true,false,12),true);
assert.equal(columnRox.t4Fail(110,35,28,true,true,false,0),true);
assert.equal(columnRox.t4Fail(110,35,0,true,false,true,0),false);