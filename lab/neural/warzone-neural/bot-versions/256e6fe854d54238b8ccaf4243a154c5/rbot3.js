const neuralLayers = [{"weights":[[-0.22624297440052032,-0.3718196749687195,-0.6029055118560791],[-0.3325400948524475,0.36270472407341003,-0.30233773589134216],[0.1763555407524109,-0.29806840419769287,0.1478099375963211],[-0.11800310015678406,-0.2624441683292389,-0.8161579370498657],[0.40082111954689026,0.4080744981765747,-0.04175712540745735],[-0.1248047798871994,0.4539819359779358,0.17201142013072968],[0.03425726294517517,-0.03203823044896126,-0.36541834473609924],[0.16433902084827423,0.5026293992996216,-0.7674503326416016],[-0.02506149373948574,0.48868095874786377,-0.05360675975680351],[0.0786537304520607,-0.3820206820964813,-0.05975145474076271],[0.36415231227874756,-0.12176664918661118,-0.12527000904083252],[0.6044406294822693,0.148329496383667,0.044219519942998886],[-0.47213271260261536,-0.15381520986557007,0.04651365801692009],[0.6077337861061096,0.012444688007235527,-0.27131372690200806],[0.4928414225578308,0.222085639834404,0.05789031460881233],[-0.49490129947662354,0.6625752449035645,0.00866376981139183]],"bias":[0.002075512195006013,-0.0004970850422978401,0.0014322716742753983,0.004309982061386108,-0.001874139765277505,0.00038144938298501074,-0.0013618411030620337,-0.001774199539795518,-0.0019600798841565847,-7.937119517009705e-05,-0.0010062340879812837,-0.0007312084198929369,0.0013845785288140178,-0.0013851351104676723,-0.0009295301279053092,-0.0013744888128712773]},{"activation":"tanh"},{"weights":[[-0.34014585614204407,-0.40148869156837463,-0.254635751247406,0.23355603218078613,0.09127548336982727,-0.20484615862369537,0.23681022226810455,-0.2953186631202698,-0.5182218551635742,0.04427088424563408,-0.36807215213775635,0.1154785305261612,0.4742682874202728,0.20590952038764954,0.6870546340942383,-0.4924626350402832],[-0.2682197093963623,0.6508107781410217,-0.25172027945518494,-0.16431613266468048,0.05482860282063484,-0.3509089946746826,0.3015153706073761,-0.2527312934398651,-0.32784831523895264,-0.06608355790376663,-0.3227679133415222,0.3940480351448059,-0.1763732135295868,-0.8282593488693237,-0.21650271117687225,0.01486566849052906],[0.23780933022499084,-0.613805890083313,-0.05549406260251999,0.21750368177890778,0.07948865741491318,0.01825803704559803,0.33937275409698486,0.6455590128898621,0.06658764183521271,-0.2767333686351776,0.040215861052274704,0.5686323642730713,-0.5095177292823792,-0.2864522933959961,-0.08518525958061218,-0.4729631245136261],[-0.3693166971206665,-0.31584370136260986,0.9040287733078003,0.127395361661911,0.36165815591812134,-0.2016502469778061,0.030128346756100655,-0.20063525438308716,0.11291824281215668,-0.4030427038669586,0.2910374701023102,-0.28055936098098755,0.23474286496639252,-0.5638359189033508,0.02908267453312874,-0.0029954419005662203],[-0.6193881630897522,0.03937622532248497,-0.002929552923887968,0.05144677683711052,0.0030193219427019358,0.5532417297363281,0.04134213179349899,0.7596763968467712,-0.0937734916806221,0.5737559199333191,-0.23705817759037018,-0.4022518992424011,0.16853336989879608,-0.36711785197257996,-0.02646133117377758,-0.05336397886276245],[-0.6840319633483887,-0.5237919092178345,-0.6701318621635437,0.06658075749874115,0.3671722710132599,-0.00829624105244875,-0.11457445472478867,-0.3903738558292389,0.2719936668872833,0.03832198306918144,0.20733888447284698,-0.10373786091804504,-0.47090765833854675,0.023463519290089607,-0.19922351837158203,0.3312045931816101],[-0.10519274324178696,-0.4954065978527069,0.29982924461364746,-0.6234595775604248,-0.8661655187606812,0.009660846553742886,0.31567591428756714,-0.36888718605041504,0.06946498900651932,0.42063555121421814,-0.0630778819322586,-0.0007840120233595371,-0.256248414516449,-0.13959601521492004,0.0021399983670562506,-0.03996766358613968],[0.12107937783002853,-0.1135643869638443,-0.18140685558319092,-0.23476694524288177,-0.1251298487186432,-0.5395582318305969,0.17033198475837708,0.44238242506980896,-0.07406404614448547,-0.4888513684272766,-0.41505154967308044,-0.7190123796463013,-0.2825973331928253,-0.024161972105503082,0.3858587145805359,0.43165889382362366],[0.06763780117034912,0.15471303462982178,-0.00023209999199025333,-0.5004808306694031,0.32806670665740967,0.7103661298751831,-0.007235451601445675,-0.1720139980316162,0.4232614040374756,-0.25440120697021484,-0.1643459051847458,0.22390349209308624,-0.1513957679271698,-0.19288556277751923,0.8219828009605408,0.05346955731511116],[0.005311140324920416,0.25249016284942627,0.457204133272171,-0.03543267399072647,0.5314896702766418,-0.009993841871619225,0.21862900257110596,-0.14669102430343628,-0.4008542001247406,0.3686186969280243,-0.059901367872953415,-0.29066500067710876,-0.8481001257896423,0.4085316061973572,0.04340440407395363,-0.32021987438201904],[-0.03546355664730072,-0.15976795554161072,0.3162851929664612,0.5299005508422852,-0.29669487476348877,0.18522176146507263,-0.7962864637374878,-0.1338202804327011,-0.27451905608177185,-0.07084531337022781,-0.6306911110877991,0.24962398409843445,-0.38706696033477783,-0.12216240912675858,0.09012627601623535,0.3275298774242401],[-0.05861282721161842,0.1171688362956047,-0.2993770241737366,-0.1721678376197815,-0.35906824469566345,0.27033987641334534,-0.5125336050987244,-0.07493259012699127,-0.4632323086261749,-0.46722182631492615,0.5262865424156189,-0.4183572828769684,-0.2101772576570511,-0.2276904433965683,0.04130870848894119,-0.6393846273422241],[0.6150453686714172,-0.36968111991882324,-0.14622224867343903,0.025854745879769325,0.25344401597976685,0.405642569065094,0.24718338251113892,-0.1673828363418579,-0.7319005131721497,0.19786028563976288,0.2717214822769165,-0.12235505133867264,0.12123540788888931,-0.3660193979740143,-0.01452139113098383,0.5727943181991577],[0.44655054807662964,0.05750710517168045,-0.1995464563369751,0.43591251969337463,-0.005459359847009182,-0.3802224099636078,-0.220775306224823,-0.1370878368616104,0.4811961054801941,0.6494039297103882,0.15796281397342682,-0.2912510931491852,-0.13872084021568298,-0.5407677292823792,0.46113619208335876,-0.24631774425506592],[-0.20637215673923492,-0.04633551836013794,0.11248239874839783,-0.5000081062316895,0.14813843369483948,-0.501117467880249,-0.5232933163642883,0.43865031003952026,-0.32564255595207214,0.33209529519081116,0.5079881548881531,0.4967677593231201,-0.01419038139283657,0.03848860412836075,0.39807450771331787,0.26409226655960083],[-0.3262667655944824,0.3621242046356201,0.07264912873506546,0.6298237442970276,-0.5020903944969177,0.12384436279535294,0.5175006985664368,0.05184323340654373,-0.05317217856645584,-0.11948756128549576,0.583063542842865,0.13834881782531738,-0.24373644590377808,0.1364355832338333,0.4737394452095032,0.38066259026527405]],"bias":[0.003735029837116599,0.0009915484115481377,-0.001428284216672182,0.0017791836289688945,-0.0046997880563139915,-0.0013340889709070325,0.0016515065217390656,-0.0010699527338147163,-0.004309327807277441,-0.0010029686382040381,0.0013448651880025864,0.0026310596149414778,0.001613976201042533,0.0025950430426746607,-0.0014313104329630733,-0.001290236134082079]},{"activation":"tanh"},{"weights":[[-0.0007699182024225593,-0.0042984746396541595,0.00651911785826087,-0.0008264456409960985,0.0008082178537733853,0.002956982934847474,-0.002501485636457801,0.0007149588200263679,-0.0008532293140888214,0.000395002803998068,-0.001594090019352734,0.0009563477942720056,-0.0006245069671422243,-0.0013791347155347466,0.0015726103447377682,0.002945368643850088],[-0.0028920453041791916,0.0036230531986802816,0.0021483595483005047,0.0001859920157585293,0.0034276163205504417,-0.0012757054064422846,-0.0012223441153764725,-0.0031528219114989042,0.0025836557615548372,-0.0073531623929739,0.0020793627481907606,0.0005444620619527996,0.002127827377989888,-0.0014243831392377615,-0.003366517135873437,-0.0012770355679094791]],"bias":[-0.0005398820503614843,0.0005398822831921279]}];
function neuralLogits(input) {
 let x = input.slice();
 for (const l of neuralLayers) {
  if (l.activation) x = x.map(v => Math.tanh(v));
  else x = l.weights.map((r,i) => r.reduce((s,w,j) => s+w*x[j], l.bias[i]));
 }
 return x;
}
// Appended to the exported actor in a disposable training controller.
// 0 permits new research spending, 1 defers it briefly. Existing work continues.
let economyTick = -1, economyAction = 0, economyDeferrals = 0;
function neuralAllowResearch() {
    const tick = Math.floor(gameTime / 2000);
    if (tick !== economyTick) {
        economyTick = tick;
        if (economyDeferrals >= 2) {
            economyAction = 0;
            economyDeferrals = 0;
        } else {
            const labs = enumStruct(me, RESEARCH_LAB);
            const power = Math.max(0, playerPower(me));
            const queued = Math.max(0, queuedPower(me));
            const obs = [Math.min(1, power / 10000),
                labs.length ? labs.filter(s => s.status === BUILT && structureIdle(s)).length / labs.length : 0,
                queued / Math.max(1, power + queued)];
            const logits = neuralLogits(obs);
            const p = 1 / (1 + Math.exp(logits[1] - logits[0]));
            economyAction = Math.random() < p ? 0 : 1;
            economyDeferrals = economyAction === 1 ? economyDeferrals + 1 : 0;
            debug("ECON_STEP@" + JSON.stringify({time: gameTime, obs, action: economyAction}));
        }
    }
    return economyAction === 0;
}

// Standalone Warzone 2100 4.7 skirmish AI for RO_1v1Full_FIX, T1 full bases.
// Original production, lab priorities and wall plan from TurnMiddle.
// Orders and observations use friendly objects and currently visible enemies.
const home=startPositions[me], goal=startPositions[1-me];
const uy=Math.sign(goal.y-home.y);
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
function nearest(list,p){
 let found=null, min=Infinity;
 for(const x of list){const d=(x.x-p.x)**2+(x.y-p.y)**2;if(d<min){min=d;found=x;}}
 return found;
}
const built=k=>enumStruct(me,k).filter(s=>s.status===BUILT);
const spare=()=>playerPower(me)-queuedPower(me);
const guns=d=>d.weapons&&d.weapons.length>0;
const rbY=y=>uy>0?y:mapHeight-1-y;
const gateType="A0HardcreteMk1Gate",rbTower="WallTower02";
const rbFire=d=>guns(d)&&["CyborgFlamer01","Cyb-Wpn-Thermite"].includes(d.weapons[0].id);
let rbStage=0,rbTrucks=4,rbRepairs=0;
const rbLabs=[["R-Cyborg-Metals01", "R-Cyborg-Metals02", "R-Defense-Pillbox05", "R-Defense-HardcreteGate", "R-Cyborg-Metals03", "R-Struc-Factory-Upgrade04", "R-Struc-Research-Upgrade06"], ["R-Wpn-Flamer-Damage03", "R-Vehicle-Metals01", "R-Vehicle-Metals02", "R-Vehicle-Body11", "R-Vehicle-Metals03", "R-Vehicle-Metals04", "R-Vehicle-Metals05"], ["R-Struc-Factory-Upgrade01", "R-Vehicle-Body05", "R-Wpn-Cannon-Damage03", "R-Wpn-Flamer-Damage04", "R-Sys-Sensor-Upgrade01", "R-Wpn-Flame2"], ["R-Wpn-Cannon-Damage02", "R-Wpn-Cannon-Accuracy01", "R-Wpn-Cannon4AMk1", "R-Cyborg-Metals04", "R-Cyborg-Metals05"], ["R-Struc-Research-Upgrade02", "R-Struc-Research-Upgrade03", "R-Struc-Research-Upgrade04", "R-Struc-Research-Upgrade05", "R-Sys-Sensor-Upgrade02", "R-Wpn-Cannon-Damage04"]];
function rbProduce(){
 const army=enumDroid(me),plants=built(FACTORY),camps=built(CYBORG_FACTORY);
 let money=spare();
 for(const [i,l] of built(RESEARCH_LAB).sort((a,b)=>a.id-b.id).entries()){
  if(!structureIdle(l)||money<80)continue;
  if(!neuralAllowResearch())continue;
  const lane=rbLabs[i%5];
  const early=[["R-Defense-HardcreteWall","R-Defense-HardcreteGate","R-Defense-WallTower02"],["R-Wpn-Flamer01Mk1"],["R-Vehicle-Prop-Halftracks"],["R-Wpn-Cannon1Mk1"],[]];
  const topics=early[i%5].concat(lane,rbLabs.flat());
  for(const id of topics){
   const r=getResearch(id,me);
   if(r&&!r.done&&pursueResearch(l,id)){money-=80;break}
  }
 }
 const idleC=camps.filter(structureIdle);
 let count=army.filter(rbFire).length+camps.length-idleC.length;
 const flame=componentAvailable("Cyb-Wpn-Thermite")?"Cyb-Wpn-Thermite":"CyborgFlamer01";
 for(const c of idleC){
  if((plants.length&&count>=rbFirePlan)||money<75||!componentAvailable(flame))break;
  if(buildDroid(c,"Flamer","CyborgLightBody","CyborgLegs",0,0,flame)){count++;money-=75}
 }
 const body=componentAvailable("Body11ABT")?"Body11ABT":"Body5REC";
 let tanks=army.filter(d=>guns(d)&&d.droidType===DROID_WEAPON).length+plants.filter(f=>!structureIdle(f)).length;
 for(const f of plants.filter(structureIdle)){
  if(money<85)break;
  if(rbTrucks<15){
   if(buildDroid(f,"Truck","Body1REC","wheeled01",0,0,"Spade1Mk1")){rbTrucks++;money-=85}
   continue;
  }
  if(body==="Body5REC"&&tanks>=40||camps.length&&tanks>=rbTankPlan&&count<rbFirePlan||!componentAvailable(body)||!componentAvailable("HalfTrack")||!componentAvailable("Cannon1Mk1"))break;
  if(buildDroid(f,"Light Cannon",body,"HalfTrack",0,0,"Cannon1Mk1")){tanks++;money-=140}
 }
}
const rbFront=[],rbBack=[],rbClaims={};
for(let x=4;x<=32;x++)rbFront.push({x,y:rbY(37),kind:gateType});
// Keep the left approach free of hardpoints.
for(const x of [17,22,26,30])rbFront.push({x,y:rbY(36),kind:rbTower});
for(let x=4;x<=32;x++)rbBack.push({x,y:rbY(38),kind:gateType});
for(let x=25;x<=32;x++)rbBack.push({x,y:rbY(26),kind:"PillBox5"});
let parked={},clearing=false;
// The replay lost every truck at rows 36-38. Keep a rear reserve, and
// withdraw working crews as soon as contacts can fire on the gate line.
function exposed(p){
 return contacts.some(e=>distance(e,p)<=Math.max(9,Math.ceil((e.range||0)/128)+2));
}
const assignedSite={};
function parkTrucks(trucks,offset=0){
 let clear=true;
 for(const [i,d] of trucks.slice().sort((a,b)=>a.id-b.id).entries()){
  const busy=[DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR].includes(d.order);
  if(busy)orderDroid(d,DORDER_STOP);
  if(d.x<=15&&rbY(d.y)>=22)clear=false;
  const bay=tileAt(17+(i+offset)%15,23-Math.floor((i+offset)/15));
  if(distance(d,bay)<=1&&d.x>15&&rbY(d.y)<25){
   if(d.order===DORDER_MOVE)orderDroid(d,DORDER_STOP);
   continue;
  }
  if(!busy&&d.order===DORDER_MOVE&&parked[d.id]===bay.x)continue;
  if(orderDroidLoc(d,DORDER_MOVE,bay.x,bay.y))parked[d.id]=bay.x;
 }
 return clear;
}
function gateCounts(){
 const gates=built(gateType);
 return [37,38].map(y=>gates.filter(g=>rbY(g.y)===y).length);
}
function rbWall(){
 const all=enumStruct(me);
 let trucks=enumDroid(me,DROID_CONSTRUCT).sort((a,b)=>a.id-b.id);

 if(clearing||rbStage===2){parkTrucks(trucks);return;}
 // Use all builders before contact. Then keep the rear quarter safe and
 // evacuate individual work sites rather than abandoning both gate rows.
 const reserve=contacts.length?Math.ceil(trucks.length/4):0;
 const safe=[];
 for(const [i,d] of trucks.entries()){
  const site=assignedSite[d.id];
  if(i<reserve||exposed(d)||(site&&exposed(site))){
   delete assignedSite[d.id];parkTrucks([d],i);
  }else safe.push(d);
 }
 trucks=safe;
 const idle=trucks.filter(d=>![DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR,DORDER_DEMOLISH].includes(d.order));
 function spend(d){idle.splice(idle.indexOf(d),1)}
 if(rbStage!==2){
  const hurt=all.filter(s=>s.status===BUILT&&rbY(s.y)>=25&&s.health<100&&!exposed(s)).sort((a,b)=>a.health-b.health);
  for(const s of hurt){
   if(!idle.length)break;
   const d=nearest(idle,s);
   if(!d)continue;
   if(orderDroidObj(d,DORDER_REPAIR,s)){
    assignedSite[d.id]={x:s.x,y:s.y};delete parked[d.id];spend(d);rbRepairs++;
    if(rbRepairs%25===1)debug("PATCH "+gameTime+" "+s.id+" "+s.health+" "+rbRepairs);
   }
  }
 }
 // During recovery, rebuild only from behind the line, away from contacts.
 const front=rbFront.filter(p=>!roundNo||!contacts.some(e=>distance(p,e)<10));
 const plan=front.concat(rbBack).filter(p=>!exposed(p));
 const jobs=plan.filter(p=>{
  const s=all.find(q=>q.x===p.x&&q.y===p.y);
  const owner=trucks.find(d=>d.id===rbClaims[p.x+100*p.y]);
  return (!s||s.status!==BUILT)&&!(owner&&[DORDER_BUILD,DORDER_HELPBUILD].includes(owner.order))&&isStructureAvailable(p.kind,me);
 });
 for(const d of idle.slice()){
  const allowed=jobs;
  const frontGates=allowed.filter(j=>j.kind===gateType&&rbY(j.y)===38);
  const pool=frontGates.length?frontGates:allowed.filter(j=>j.kind===gateType);
  const p=nearest(pool.length?pool:allowed,d);
  if(!p)continue;
  if(spare()<50)break;
  const s=all.find(q=>q.x===p.x&&q.y===p.y);
  delete parked[d.id];
  if(s?orderDroidObj(d,DORDER_HELPBUILD,s):orderDroidBuild(d,DORDER_BUILD,p.kind,p.x,p.y)){
   assignedSite[d.id]={x:p.x,y:p.y};rbClaims[p.x+100*p.y]=d.id;spend(d);jobs.splice(jobs.indexOf(p),1);
  }
 }
 for(const d of idle){
  const index=trucks.findIndex(q=>q.id===d.id);
  const pos=tileAt(17+index%15,23);
  if(d.order!==DORDER_MOVE&&distance(d,pos)>2&&droidCanReach(d,pos.x,pos.y))orderDroidLoc(d,DORDER_MOVE,pos.x,pos.y);
 }
}


const rbFirePlan=75,rbTankPlan=60;

// Mirror depth for the south start. Left is map-left as in the replay.
const tileAt=(x,y)=>({x,y:rbY(y)});
const median=a=>a.sort((a,b)=>a-b)[Math.floor(a.length/2)];
const researched=id=>{const r=getResearch(id,me);return !!r&&r.done};
const approach=mapHeight-30, factoryFront=mapHeight-22;
let contacts=[],roundNo=0,wave={},sent=0,orders={};
// Friendly gates open automatically. No gap detector or demolition orders.
function leftExits(structures){
 const gates=new Set(built(gateType).map(s=>s.id));
 const blocked=new Set(structures.filter(s=>[36,37,38].includes(rbY(s.y))&&!gates.has(s.id)).map(s=>s.x));
 const exits=[];
 for(let x=4;x<=14;x++)if(!blocked.has(x))exits.push(x);
 return exits;
}
function issue(d,step,p,kind=DORDER_MOVE){
 const prev=orders[d.id];
 // Keep accepted orders intact, including attacks during a native scout order.
 if(prev&&prev.step===step){
  if(d.order===kind||distance(d,p)<2)return;
  if(gameTime-prev.at<4000)return;
  if(kind===DORDER_SCOUT&&(d.action||d.order===DORDER_ATTACK))return;
 }
 if(droidCanReach(d,p.x,p.y)&&orderDroidLoc(d,kind,p.x,p.y))
  orders[d.id]={step,at:gameTime};
}
function rally(army){
 for(const d of army){
  // A common gathering area, with no tank/borg sorting.
  if(d.x>=4&&d.x<=14&&rbY(d.y)>=26&&rbY(d.y)<=34&&d.order!==DORDER_MOVE)continue;
  issue(d,"rally",tileAt(6+d.id%6,28+Math.floor(d.id/6)%5));
 }
}
function rbAdvance(){
 const all=enumDroid(me),army=all.filter(guns);
 if(!army.length&&rbStage!==2){rbStage=0;clearing=false;parked={};return;}
 const cap=Math.min(150,getDroidLimit(me));
 const full=all.length>=cap;
 const structures=enumStruct(me);
 contacts=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
           .filter(e=>e.type===DROID&&!e.isVTOL&&guns(e));

 if(gameTime%10000<500)debug("LINEUP "+[gameTime,army.length,all.length,rbStage,army.filter(d=>d.x<=14&&rbY(d.y)>=24).length,...gateCounts()].join(" "));
 const invaded=contacts.some(e=>rbY(e.y)<25);
 const staged=army.filter(d=>d.x<=14&&rbY(d.y)>=24&&rbY(d.y)<=36);
 const ready=researched("R-Cyborg-Metals04")&&researched("R-Sys-Sensor-Upgrade01");
 const equipped=researched("R-Vehicle-Metals04")&&researched("R-Sys-Sensor-Upgrade02");
 const canResearch=built(RESEARCH_LAB).length>0;
 if(rbStage===0){

  // One production batch of tolerance on the opening. Refill to cap on retries.
  const reserve=roundNo?0:built(FACTORY).length;
  if(all.length+reserve<cap||(!ready&&canResearch&&!invaded)){if(roundNo)rally(army);return;}
  rbStage=1;
  debug("ASSEMBLE "+gameTime+" "+army.length);
 }
 if(rbStage===1){
  const exits=leftExits(structures);
  const packed=staged.length>=army.length*.9;
  // Launch through the friendly line, even with every gate intact.
  if(!exits.length||!packed||(!equipped&&canResearch&&!invaded)||
     (!full&&(roundNo||!invaded))||!staged.some(d=>droidCanReach(d,exits[Math.floor(exits.length/2)],rbY(42)))){
   rally(army);
   return;
  }
  clearing=true;
  const builders=enumDroid(me,DROID_CONSTRUCT);
  if(!parkTrucks(builders))return;
  debug("CLEAR "+gameTime+" "+gateCounts().join(" ")+" "+builders.map(d=>[d.id,d.x,d.y].join(":")).join(","));
  wave={};orders={};sent=army.length;roundNo++;rbStage=2;
  for(const d of army){
   const x=exits[d.id%exits.length];
   wave[d.id]={exit:tileAt(x,42)};
  }
  debug("DRIVE "+[gameTime,roundNo,sent,staged.length,exits.length,army.map(d=>d.id).join(",")].join(" "));
 }
 const active=army.filter(d=>wave[d.id]);
 const inside=active.filter(d=>rbY(d.y)>=approach);
 const resistance=contacts.filter(e=>rbY(e.y)>=approach-5);
 // Recall a broken wave earlier when outnumbered. Don't abort a successful finish.
 if(!active.length||(active.length<sent/2&&resistance.length>inside.length&&inside.length<sent/3)||
    (active.length<sent/4&&inside.length===0)){
  debug("REGROUP "+[gameTime,active.length,inside.length,resistance.length].join(" "));
  rbStage=0;clearing=false;parked={};wave={};orders={};rally(army);return;
 }
 // Keep newly produced units home until the next full push.
 rally(army.filter(d=>!wave[d.id]));
 const middle=inside.length&&median(inside.map(d=>d.x))>=mapWidth/2-2;
 const plants=enumRange(goal.x,goal.y,Math.max(mapWidth,mapHeight),ENEMIES,true)
  .filter(e=>e.type===STRUCTURE&&[FACTORY,CYBORG_FACTORY,VTOL_FACTORY].includes(e.stattype));
 for(const d of active){
  const u=wave[d.id],y=rbY(d.y);
  if(u.exit&&y<39){
   issue(d,"gate",u.exit);
   continue;
  }
  u.exit=null;
  if(y>=approach)u.arrived=true;
  if(!u.arrived){
   // Hold the left half all the way downfield before turning.
   issue(d,"left",tileAt(6+d.id%6,approach+4));continue;
  }
  // Sweep across the front in open ground. No individual defender targeting.
  if(!u.crossed&&(d.x>=mapWidth/2-3||y>factoryFront||middle))u.crossed=true;
  if(!u.crossed){
   issue(d,"sweep",tileAt(Math.floor(mapWidth/2)+d.id%5,factoryFront-d.id%3));continue;
  }
  if(y>=factoryFront+4)u.entered=true;
  if(!u.entered){
   // Choose an open aisle from the actual visible factory footprints.
   if(!u.entry){
    const lanes=[];
    for(let x=10;x<mapWidth-5;x++){
     if(plants.some(s=>s.stattype===FACTORY&&Math.abs(x-s.x)<=1))continue;
     if(droidCanReach(d,x,rbY(factoryFront+4)))lanes.push(x);
    }
    if(!lanes.length){issue(d,"blocked",goal,DORDER_SCOUT);continue;}
    const pivot={x:Math.floor(mapWidth/2)+(d.id%13)-6,y:rbY(factoryFront+4)};
    u.entry=nearest(lanes.map(x=>tileAt(x,factoryFront+4)),pivot);
   }
   issue(d,"enter",u.entry);continue;
  }
  // Warzone engages defenders on the way to the generator area.
  if(!u.deep&&y>=mapHeight-12)u.deep=true;
  if(!u.deep&&(resistance.length||!plants.length)){
   issue(d,"advance",tileAt(16+3*(d.id%4),mapHeight-9),DORDER_SCOUT);continue;
  }
  if(d.action||d.order)continue;
  const target=nearest(plants,d);
  if(target)orderDroidObj(d,DORDER_ATTACK,target);
  else issue(d,"search",goal,DORDER_SCOUT);
 }
}
setTimer("rbProduce",800);
setTimer("rbWall",500);
setTimer("rbAdvance",500);
