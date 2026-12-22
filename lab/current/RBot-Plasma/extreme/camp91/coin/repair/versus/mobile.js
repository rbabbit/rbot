const net=[[-1.9411, 1.2112, -0.2944, 1.851, -0.3899, 1, 8, 1.0023, -0.3589, -0.9185, 3.8186, 2.4371, 896.5857, 82.8276, -0.4738, -0.8751, 1.1431, 0, 3, 2.035, -0.0754, 0.9282, 64.0879, 79.0879, 140.8557, 0, 2, -0.8158, -0.2092, -0.6152, 24], [0.4083, 0.0516, 2, 3, 1.6153, 1, 2.5256, -1.514, -0.2297, -4.1324, -2.9797, 6.5828, 704.6819, 79.3172, -0.8985, 2.0241, 1.5473, 0, 3, 1.0164, 0.4445, 5.5624, 42.55, 112, 148.8703, 1, 2, -0.685, -0.0304, 4.7745, 26], [], [], [-0.279, 0.209, 0.5644, 1.7596, 1.5441, 0.0348, 3.1191, 0.2553, -0.8363, -0.1331, 3.6286, 2.0587, 474.3862, 73.2632, -1.8109, -2.7727, 0.7571, 3, 3, 1.0088, 0.8012, 3.328, 36.1677, 97.8034, 96.9299, 1, 2, 0.0635, 0.3013, 2.8524, -0.4563, 0.658, 0.1862, 2.1872, 1.8313, 0.0498, 5.3228, -0.1761, -0.8363, -0.8856, 6.3762, 2.1217, 441.9449, 100.3957, -1.8109, -2.7727, 1.1974, 3, 3, 0.9862, 1.664, 2.4013, 44.2923, 71.6568, 83.2947, 1, 2, -0.726, -0.5222, 4.4157]];
let mustering=false;
// One allocation ledger per decision tick. No game objects retained.
let allocatedFire={},spread=0;
function allocate(force){
 allocatedFire={};
 if(!W.length||!force.length)return;
 const depths=force.map(depth).sort((a,b)=>a-b);
 spread=depths[Math.floor(depths.length*.6)];
}
function claim(d,e){
 if(!orderDroidObj(d,DORDER_ATTACK,e))return false;
 allocatedFire[e.id]=(allocatedFire[e.id]||0)+1;
 orders[1]++;
 return true;
}
// Residual controller. Only normal visible contacts and friendly telemetry enter the policy.
let mode=-1,W=[],lastFrame=0,losses=0,orders=[0,0,0,0],killed=0,recentLoss=0;
function eventDestroyed(o){
 columnRox.eventDestroyed(o);
 sightings.delete(o.id);
 if(o.player===me&&o.type===DROID&&o.isVTOL){
  aircraftLosses.push(gameTime);
  if(o.id===scoutPlane){failedFlights++;scoutPlane=0;scoutDue=gameTime+12000;}
 }
 if(o.type!==DROID)return;
 motionDeath(o);if(o.player===me&&o.droidType===DROID_CONSTRUCT)debug("TL "+gameTime+" "+o.x+" "+o.y+" "+phase+" "+castleCount);
 if(o.player===me){losses++;recentLoss++;}
 else if(o.player===1-me)killed++;
}
function perceive(force,targets){
 if(!chosen)return;
 const ground=targets.filter(e=>e.type===DROID);
 if(mode<0||mode===2){
  const flame=thermalSeen||ground.some(d=>/Flam|Thermite/i.test(d.weapons[0].id));
  const missile=rocketsSeen||ground.some(d=>/Rocket|Lancer/i.test(d.weapons[0].id));
  mode=flame?3:missile?0:scouted&&pressureHistory>0&&pressureHistory<10?4:ground.length>=10&&!campSeen?1:2;
  // Keep the undefeated north baseline for heavy contact.
  W=uy>0&&(mode===0||mode===1)?[]:net[mode]||[];
 }
 if(mode===4&&net[4].length===60)W=net[4].slice(uy>0?0:30,uy>0?30:60);
 if(W.length>=30){mix=W[25];tech=W[26];}
 allocate(force);
 if(gameTime-lastFrame>=10000){
  const avg=force.reduce((n,d)=>n+depth(d),0)/Math.max(1,force.length);
  debug("XP "+[gameTime,mode,force.length,ground.length,Math.round(avg),killed,losses,...orders].join(" "));
  lastFrame=gameTime;recentLoss=0;
 }
}
function hardpoint(k){
 const offset=W.length>17?W[17]:0;
 const setback=W.length>18?W[18]:3;
 const column=(k*7+offset)%12;
 return {x:5+column*2,y:wallY-Math.sign(uy)*(setback+3*Math.floor(k/12))};
}
function localOrder(d,near,gap,range,lane,targets,army,buildings){
 if(!W.length||!released||!near||gap>16||depth(d)<10)return false;
 if((d.y-wallY)*uy<2&&gap>5)return false;
 let friends=0,hostile=0,best=null,cost=1e6;
 for(const f of army)if((f.x-d.x)**2+(f.y-d.y)**2<64)friends++;
 for(const e of targets){
  const dd=(e.x-d.x)**2+(e.y-d.y)**2;
  if(dd<100)hostile++;
  if(dd>range*range)continue;
  // Penalise redundant fire on a target already covered by nearby allies.
  const load=(allocatedFire[e.id]||0)/Math.max(1,e.health/20);
  const value=W[19]*Math.max(0,load-1)+dd/(range*range)+W[7]*e.health*.01+(e.type===STRUCTURE?W[8]:0);
  if(value<cost){cost=value;best=e;}
 }
 const advantage=(friends-hostile)/(friends+hostile+1);
 const exposed=Math.max(0,Math.min(1,(depth(d)-spread-4)/10));
 const support=clamp((friends-hostile)/15,-1,1);
 const risk=(W.length>=30?W[27]*support:0)+W[20]*exposed+W[0]+W[1]*(1-d.health*.01)-W[2]*advantage+W[3]*(1-gap/range)+W[4]*Math.min(1,recentLoss/10);
 const side=clamp(lane*W[5]+across(near)*(1-W[5]),-13,13);
 if(risk>0&&gap<=range+1&&depth(d)>16){
  const p=tile(depth(d)-W[6],across(d)*.8+side*.2);
  if(droidCanReach(d,p.x,p.y)&&orderDroidLoc(d,DORDER_MOVE,p.x,p.y)){orders[0]++;return true;}
 }
 if(best&&(risk>W[9]||(W.length>=30&&advantage>W[28]))&&claim(d,best))return true;
 const advance=(W.length>=30&&d.droidType===DROID_CYBORG?W[29]:0)+W[10]+W[11]*advantage-W[21]*exposed;
 const p=tile(Math.max(depth(d)-2,depth(near)+advance),side);
 if(distance(d,p)<1.6)return false;
 if(droidCanReach(d,p.x,p.y)&&orderDroidLoc(d,DORDER_MOVE,p.x,p.y)){orders[2]++;return true;}
 return false;
}
const options=[[0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 0, 2], [0, 0, 1, 0], [0, 0, 1, 1], [0, 0, 1, 2], [0, 0, 2, 0], [0, 0, 2, 1], [0, 0, 2, 2], [0, 1, 0, 0], [0, 1, 0, 1], [0, 1, 0, 2], [0, 1, 1, 0], [0, 1, 1, 1], [0, 1, 1, 2], [0, 1, 2, 0], [0, 1, 2, 1], [0, 1, 2, 2], [0, 2, 0, 0], [0, 2, 0, 1], [0, 2, 0, 2], [0, 2, 1, 0], [0, 2, 1, 1], [0, 2, 1, 2], [0, 2, 2, 0], [0, 2, 2, 1], [0, 2, 2, 2], [1, 0, 0, 0], [1, 0, 0, 1], [1, 0, 0, 2], [1, 0, 1, 0], [1, 0, 1, 1], [1, 0, 1, 2], [1, 0, 2, 0], [1, 0, 2, 1], [1, 0, 2, 2], [1, 1, 0, 0], [1, 1, 0, 1], [1, 1, 0, 2], [1, 1, 1, 0], [1, 1, 1, 1], [1, 1, 1, 2], [1, 1, 2, 0], [1, 1, 2, 1], [1, 1, 2, 2], [1, 2, 0, 0], [1, 2, 0, 1], [1, 2, 0, 2], [1, 2, 1, 0], [1, 2, 1, 1], [1, 2, 1, 2], [1, 2, 2, 0], [1, 2, 2, 1], [1, 2, 2, 2], [2, 0, 0, 0], [2, 0, 0, 1], [2, 0, 0, 2], [2, 0, 1, 0], [2, 0, 1, 1], [2, 0, 1, 2], [2, 0, 2, 0], [2, 0, 2, 1], [2, 0, 2, 2], [2, 1, 0, 0], [2, 1, 0, 1], [2, 1, 0, 2], [2, 1, 1, 0], [2, 1, 1, 1], [2, 1, 1, 2], [2, 1, 2, 0], [2, 1, 2, 1], [2, 1, 2, 2], [2, 2, 0, 0], [2, 2, 0, 1], [2, 2, 0, 2], [2, 2, 1, 0], [2, 2, 1, 1], [2, 2, 1, 2], [2, 2, 2, 0], [2, 2, 2, 1], [2, 2, 2, 2]],params=[[0.891148086625123, 1.104945099166003, 1.0848837667647728, 1.1092710290776397, 1.2101649941701025, 1.1901036617688723, 1.1506872694869583, 1.251581234579421, 1.2315199021781909, 0.8703970266461596, 0.9712909917386222, 0.951229659337392, 0.975616921650259, 1.0765108867427216, 0.9604481390772228, 1.0170331620595774, 1.1179271271520401, 1.09786579475081, 1.1080062297047037, 1.2089001947971665, 1.1888388623959363, 1.2132261247088032, 1.314120089801266, 1.2940587574000357, 1.2546423651181215, 1.4181569993170309, 1.335474997809354, 1.1596560821770172, 1.26055004726948, 1.2404887148682497, 1.2648759771811167, 1.466923800846478, 1.3457086098723492, 1.306292217590435, 1.4071861826828977, 1.3871248502816675, 1.0260019747496363, 1.126895939842099, 1.1068346074408688, 1.1312218697537357, 1.2321158348461985, 1.2120545024449683, 1.1342854542768581, 1.2735320752555168, 1.2534707428542866, 1.2636111778081807, 1.3645051429006432, 1.4348599257802932, 1.36883107281228, 1.4697250379047426, 1.4496637055035124, 1.4102473132215985, 1.480671933178741, 1.4910799459128308, 1.0659833899067153, 1.166877354999178, 1.1468160225979478, 1.1712032849108147, 1.2720972500032774, 1.2520359176020472, 1.212619525320133, 1.3135134904125958, 1.396208856372716, 0.9323292824793343, 0.9003115229962881, 1.0131619151705669, 1.0375491774834338, 1.1384431425758965, 1.1183818101746663, 1.0789654178927521, 1.1798593829852149, 1.1597980505839847, 1.1699384855378785, 1.2708324506303412, 1.250771118229111, 1.375112002501122, 1.3760523456344407, 1.3559910132332105, 1.3165746209512963, 1.417468586043759, 1.3974072536425288], [0.16588903081659423, 0.3493150324120611, 0.30218538645093124, 0.12398485860725277, 0.2766566479223006, 0.22952700196117076, 0.2669987637696182, 0.41967055308466594, 0.3725409071235361, 0.187668001379997, 0.34033979069504483, 0.293210144733915, 0.11500961689023655, 0.26768140620528436, 0.18351043712421491, 0.25802352205260193, 0.41069531136764975, 0.36356566540651986, 0.42363144991939083, 0.5763032392344387, 0.5291735932733088, 0.35097306542963036, 0.5036448547446782, 0.45651520878354834, 0.4939869705919957, 0.7926698484176274, 0.5995291139459137, 0.16233015363747075, 0.3150019429525186, 0.2678722969913887, 0.08967176914771025, 0.19950387738772554, 0.1952139125016282, 0.23268567431007564, 0.38535746362512346, 0.3382278176639936, 0.1533549119204545, 0.30602670123550235, 0.25889705527437246, 0.080696527430694, 0.23336831674574182, 0.18623867078461195, 0.18889959412743368, 0.3763822219081072, 0.3292525759469773, 0.3893183604598483, 0.5419901497748961, 0.6941453887099664, 0.3166599759700878, 0.46933176528513565, 0.42220211932400586, 0.4596738811324532, 0.612345670447501, 0.5652160244863712, 0.05563348933371315, 0.20830527864876097, 0.1611756326876311, -0.01702489515604738, 0.13564689415900044, 0.0885172481978706, 0.12598901000631801, 0.27866079932136584, 0.19314750516648102, 0.0466582476166969, 0.15871603198309064, 0.15220039097061486, -0.02600013687306363, 0.1266716524419842, 0.07954200648085435, 0.11701376828930177, 0.26968555760434965, 0.22255591164321978, 0.2826216961560907, 0.43529348547113855, 0.38816383951000866, 0.1779431695903027, 0.3626351009813781, 0.3155054550202482, 0.3529772168286956, 0.5056490061437434, 0.4585193601826136], [1.0042074410758313, 1.0457584648402802, 1.054314914108447, 1.047797408732095, 1.0893484324965441, 1.0979048817647106, 1.0488570768035694, 1.0904081005680184, 1.098964549836185, 0.9835523316211983, 1.0251033553856472, 1.033659804653814, 1.027142299277462, 1.068693323041911, 1.0772497723100776, 1.0282019673489364, 1.0697529911133854, 1.078309440381552, 1.0637477582917567, 1.105298782056206, 1.1138552313243724, 1.1073377259480206, 1.1488887497124696, 1.157445198980636, 1.1083973940194949, 1.149948417783944, 1.1585048670521105, 1.066571040153233, 1.108122063917682, 1.1166785131858485, 1.1101610078094968, 1.1517120315739457, 1.1602684808421122, 1.111220675880971, 1.1527716996454203, 1.1613281489135867, 1.0459159306986, 1.087466954463049, 1.0960234037312155, 1.0895058983548638, 1.1310569221193127, 1.1396133713874792, 1.090565566426338, 1.1321165901907873, 1.1406730394589537, 1.1261113573691586, 1.1676623811336075, 1.1762188304017742, 1.1697013250254222, 1.2112523487898712, 1.2198087980580379, 1.1707609930968967, 1.2123120168613457, 1.2208684661295124, 1.023766747552396, 1.065317771316845, 1.0738742205850116, 1.0673567152086596, 1.1089077389731088, 1.1174641882412752, 1.068416383280134, 1.109967407044583, 1.1185238563127498, 1.003111638097763, 1.044662661862212, 1.0532191111303786, 1.0467016057540266, 1.0882526295184758, 1.0968090787866422, 1.047761273825501, 1.08931229758995, 1.0978687468581168, 1.0833070647683214, 1.1248580885327706, 1.133414537800937, 1.1268970324245853, 1.1684480561890342, 1.177004505457201, 1.1279567004960596, 1.1695077242605088, 1.1780641735286752], [1.172848392863271, 1.3473951351275149, 1.3565530530506926, 1.3654022651379407, 1.4286247933869582, 1.437782711310136, 1.3529645499985388, 1.416187078247556, 1.4253449961707338, 1.3232177802611191, 1.3864403085101364, 1.3955982264333142, 1.4044474385205625, 1.4676699667695798, 1.5052681520233109, 1.3920097233811606, 1.4552322516301779, 1.4643901695533557, 1.3427386889068846, 1.405961217155902, 1.4151191350790797, 1.423968347166328, 1.4871908754153453, 1.496348793338523, 1.4115306320269259, 1.4824860989566908, 1.4839110781991212, 1.3553800383473706, 1.418602566596388, 1.4277604845195657, 1.436609696606814, 1.5194478175471144, 1.5089901427790091, 1.424171981467412, 1.4873945097164294, 1.4965524276396072, 1.3944252117299925, 1.4576477399790098, 1.4668056579021875, 1.4756548699894356, 1.5388773982384532, 1.5480353161616307, 1.4853481140485998, 1.526439683099051, 1.5355976010222288, 1.4139461203757577, 1.4771686486247753, 1.4905749684197598, 1.4951757786352011, 1.5442080675472627, 1.533759867828067, 1.4827380634957992, 1.5459605917448165, 1.5551185096679943, 1.33956237931497, 1.4027849075639873, 1.411942825487165, 1.4207920375744134, 1.4840145658234307, 1.4931724837466085, 1.4083543224350112, 1.4715768506840288, 1.4974142965672648, 1.3786075526975916, 1.4523758272419327, 1.4509879988697867, 1.459837210957035, 1.5230597392060523, 1.53221765712923, 1.447399495817633, 1.5106220240666504, 1.5197799419898281, 1.398128461343357, 1.4613509895923746, 1.4705089075155522, 1.5022403474985837, 1.5425806478518178, 1.5517385657749956, 1.4669204044633986, 1.5301429327124159, 1.5393008506355936], [1.2650171167837732, 1.2567750408773104, 1.2653314901454769, 1.3276077717829944, 1.3193656958765314, 1.327922145144698, 1.3269013914278964, 1.3186593155214335, 1.3272157647896, 1.278855751213624, 1.270613675307161, 1.2791701245753277, 1.3414464062128453, 1.3332043303063823, 1.3417607795745488, 1.340740025857747, 1.3324979499512841, 1.3410543992194508, 1.3337321947300775, 1.3254901188236146, 1.334046568091781, 1.3963228497292985, 1.3880807738228356, 1.3966372230910022, 1.3956164693742006, 1.3873743934677376, 1.3959308427359043, 1.338249720961642, 1.330007645055179, 1.3385640943233454, 1.400840375960863, 1.3925983000544, 1.4011547493225667, 1.400133995605765, 1.391891919699302, 1.4004483689674687, 1.3520883553914926, 1.3438462794850297, 1.3524027287531963, 1.4146790103907139, 1.406436934484251, 1.4149933837524176, 1.4365870676202053, 1.405730554129153, 1.4142870033973194, 1.4069647989079461, 1.3987227230014831, 1.4072791722696496, 1.4695554539071671, 1.4613133780007044, 1.4698698272688708, 1.4688490735520692, 1.4606069976456062, 1.4691634469137729, 1.311126351630498, 1.3028842757240353, 1.3114407249922018, 1.3737170066297193, 1.3654749307232563, 1.374031379991423, 1.3730106262746213, 1.3647685503681584, 1.3733249996363248, 1.324964986060349, 1.316722910153886, 1.3252793594220527, 1.3875556410595702, 1.3793135651531072, 1.3878700144212737, 1.386849260704472, 1.378607184798009, 1.3871636340661757, 1.3798414295768024, 1.3715993536703395, 1.380155802938506, 1.4558229077856784, 1.4341900086695605, 1.4427464579377272, 1.4417257042209255, 1.4334836283144625, 1.4420400775826292]],explore=-1;
// Condition choices on contacts detected by our own units.
let mix=1,tech=0,posture=0,caution=1,chosen=false;
let pressureHistory=0,thermalSeen=0,rocketsSeen=0;
const withdrawUntil={},regroupAt={};
let fallbacks=0,commands=0,researchOrders=0;
function decide(army,enemies,planes){
 if(chosen)return;
 const seen=enemies.filter(e=>e.type===DROID);
 for(const e of seen){
  const w=e.weapons[0].id;
  if(/Flam|Thermite/i.test(w))thermalSeen=1;
  if(/Rocket|Lancer/i.test(w))rocketsSeen=1;
 }
 pressureHistory=Math.max(pressureHistory,seen.length);
 if(gameTime<295000)return;
 // Bucket by observed pressure, never by the opponent's name.
 const context=thermalSeen?0:rocketsSeen?1:pressureHistory>0||lastPressure>0?2:scouted?3:4;
 const x=[thermalSeen,rocketsSeen,pressureHistory,Number(scouted),army.length];
 const values=params[context];
 const policy=explore>=0?explore:values.indexOf(Math.max(...values));
 [mix,tech,posture,caution]=options[policy];
 debug("LEARN "+JSON.stringify({x,context,policy,actions:options[policy],time:gameTime}));
 chosen=true;
}
function researchList(){
 if(!chosen)return opening;
 return doctrine;
}
function fallback(d,gap,range,near,retreatLane){
 if(!chosen||!near||depth(d)<11||gap>range+1)return false;
 const contact=gap<range-[4.5,2.5,1][caution];
 const low=d.health<[20,49,76][caution];
 if(regroupAt[d.id]>gameTime&&withdrawUntil[d.id]<=gameTime)return false;
 if(!contact&&!low&&!(withdrawUntil[d.id]>gameTime))return false;
 if(!(withdrawUntil[d.id]>gameTime)){
  withdrawUntil[d.id]=gameTime+[900,1700,2900][caution];
  regroupAt[d.id]=withdrawUntil[d.id]+2200;fallbacks++;
 }
 const p=tile(depth(d)-[3,4,6][caution],across(d)*.85+retreatLane*.15);
 if(!droidCanReach(d,p.x,p.y))return false;
 if(orderDroidLoc(d,DORDER_MOVE,p.x,p.y)){commands++;return true;}
 return false;
}
function record(){
 const army=enumDroid(me).filter(guns);
 const dr=army.filter(d=>d.droidType===DROID_CYBORG);
 const avg=Math.round(army.reduce((a,d)=>a+depth(d),0)/Math.max(1,army.length));
 debug("FIELD "+[gameTime,army.length,dr.length,avg,fallbacks,commands,researchOrders,army.filter(d=>d.weapons[0].id==="Cannon4AUTOMk1").length].join(" "));
}
setTimer("record",15000);
// RBot Aggressive | Warzone 2100 4.7.0 | high-oil, T1, full-base 1v1
// Only plain values and IDs survive a decision tick. No engine objects are retained.
const home=startPositions[me], goal=startPositions[1-me];
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const span=Math.max(1,distance(home,goal));
const ux=(goal.x-home.x)/span, uy=(goal.y-home.y)/span;
const depth=p=>(p.x-home.x)*ux+(p.y-home.y)*uy;
const across=p=>(p.y-home.y)*ux-(p.x-home.x)*uy;
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
function tile(f,s){
 return {x:clamp(Math.round(home.x+ux*f-uy*s),2,mapWidth-3),
         y:clamp(Math.round(home.y+uy*f+ux*s),2,mapHeight-3)};
}
function nearest(list,p){
 let found=null, min=Infinity;
 for(const x of list){const d=(x.x-p.x)**2+(x.y-p.y)**2;if(d<min){min=d;found=x;}}
 return found;
}
const built=k=>enumStruct(me,k).filter(s=>s.status===BUILT);
const spare=()=>playerPower(me)-queuedPower(me);
const guns=d=>d.weapons&&d.weapons.length>0;
const visible=()=>enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
 .filter(x=>x.type===STRUCTURE||(x.type===DROID&&!x.isVTOL));


// Scout both lanes before committing reserves. Falling back to defence is
// important when a quiet opening turns into a delayed ground push.
let lastPressure=0, lastAir=-1000000, campSeen=false, scouted=false;
let scouts=[], nextRecon=230000, airCount=0;
const flak="AAGun2Mk1", site="AASite-QuadBof";
const isFlak=d=>guns(d)&&d.weapons[0].id===flak;
function quiet(){return gameTime>=340000&&gameTime-lastPressure>180000;}
function airRisk(){return gameTime-lastAir<120000;}
function recon(all,ground,air){
 if(ground.some(e=>e.type===DROID&&guns(e)&&depth(e)<span*.58))lastPressure=gameTime;
 if(air.length){
  campSeen=true;lastAir=gameTime;
 }
 airCount=air.length;
 if(released){scouts=[];return;}
 if(gameTime>=nextRecon&&gameTime-lastPressure>170000&&!campSeen&&!scouted){
  scouts=all.filter(d=>guns(d)&&d.canHitGround&&d.order!==DORDER_RECYCLE).slice(0,4).map(d=>d.id);
  nextRecon=gameTime+100000;
 }
 for(const d of all){
  const i=scouts.indexOf(d.id);
  if(i<0)continue;
  if(depth(d)>span*.60)scouted=true;
  const p=tile(span-6,[-11,11,-5,5][i]);
  if(d.order!==DORDER_MOVE&&distance(d,p)>3)move(d,p);
 }
}
// Keep three flak vehicles at home and escort both sides of the column.
function cover(aa,planes,line){
 const lead=line.length?line.map(depth).sort((a,b)=>b-a)[Math.floor(line.length*.25)]:15;
 for(let i=0;i<aa.length;i++){
  const d=aa[i];
  const target=nearest(planes,d);
  if(target&&distance(d,target)<=11.8){
   if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,target);
   continue;
  }
  const forward=i>=3&&released;
  if(forward&&(d.y-wallY)*uy<2&&lead>27){
   move(d,{x:d.x<18?7:29,y:wallY+Math.sign(uy)*5});continue;
  }
  const row=forward?Math.max(15,Math.min(span-6,lead-4)):i<3?6:16;
  move(d,tile(row,(i%5-2)*5));
 }
}
function defendSky(idle){
 if(!airRisk()||!isStructureAvailable(site,me)||spare()<280)return;
 const cells=enumStruct(me,site);
 for(let i=cells.length;i<Math.min(12,cells.length+2)&&idle.length;i++){
  const p={x:6+((i*3)%4)*8,y:home.y+Math.sign(uy)*(18-5*Math.floor(i/4))};
  const d=nearest(idle,p);
  const loc=pickStructLocation(d,site,p.x,p.y);
  if(loc&&distance(loc,p)<7&&orderDroidBuild(d,DORDER_BUILD,site,loc.x,loc.y))idle.splice(idle.indexOf(d),1);
 }
}

const opening=["R-Vehicle-Prop-Halftracks", "R-Vehicle-Body05", "R-Cyborg-Metals01", "R-Defense-HardcreteGate", "R-Defense-WallTower02", "R-Struc-Research-Upgrade02", "R-Struc-Factory-Upgrade01", "R-Wpn-Cannon4AMk1", "R-Wpn-Cannon-Damage03", "R-Struc-Factory-Upgrade03", "R-Vehicle-Metals02", "R-Cyborg-Metals02", "R-Struc-Research-Upgrade04"];
const researchPlan=["R-Vehicle-Prop-Halftracks","R-Vehicle-Body05","R-Cyborg-Metals01","R-Defense-HardcreteGate","R-Defense-WallTower02","R-Struc-Factory-Upgrade01","R-Struc-Research-Upgrade02","R-Wpn-Cannon-Damage02","R-Cyborg-Metals02","R-Defense-WallUpgrade03","R-Vehicle-Metals02","R-Struc-Research-Upgrade04","R-Wpn-Cannon-Accuracy01","R-Wpn-Cannon-Damage04","R-Struc-Factory-Upgrade04","R-Struc-Power-Upgrade01","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5","R-Vehicle-Engine03","R-Cyborg-Metals03","R-Wpn-Cannon-Damage06","R-Struc-Research-Upgrade06","R-Wpn-Cannon-Accuracy02","R-Wpn-Cannon6TwinAslt","R-Vehicle-Metals04","R-Cyborg-Hvywpn-Acannon","R-Wpn-Cannon-ROF03","R-Sys-Sensor-Upgrade01","R-Struc-Power-Upgrade01c","R-Vehicle-Metals06","R-Wpn-Cannon-Damage07","R-Struc-Factory-Upgrade07","R-Cyborg-Metals06","R-Wpn-Cannon-ROF05","R-Wpn-Cannon-Damage09"];
const priorities=[["R-Wpn-Cannon-Damage05", "R-Wpn-Cannon-ROF02", "R-Cyborg-Hvywpn-HPV", "R-Vehicle-Metals04", "R-Cyborg-Metals03", "R-Wpn-Cannon-Accuracy02"], ["R-Vehicle-Armor-Heat03", "R-Defense-WallUpgrade04", "R-Wpn-Cannon-Damage04", "R-Cyborg-Armor-Heat02", "R-Cyborg-Hvywpn-HPV", "R-Wpn-Cannon-ROF02"], ["R-Wpn-Cannon5", "R-Wpn-Cannon-Damage05", "R-Wpn-Cannon6TwinAslt", "R-Cyborg-Hvywpn-Acannon", "R-Wpn-Cannon-ROF02"]].map(p=>[...p,...opening,...researchPlan,"R-Vehicle-Armor-Heat04","R-Wpn-Cannon-Damage09"]);
let completed={};
function eventDroidBuilt(d,factory){
 columnRox.eventDroidBuilt(d,factory);
 if(d.player===me)debug("RBUNIT "+gameTime+" "+d.body+" "+d.propulsion+" "+(guns(d)?d.weapons[0].id:"truck"));
 if(d.player===me&&guns(d))completed[d.weapons[0].id]=(completed[d.weapons[0].id]||0)+1;
}
const doctrine=[...opening,"R-Vehicle-Body11","R-Vehicle-Metals03","R-Struc-Factory-Upgrade04","R-Wpn-Cannon-Damage04","R-Struc-Research-Upgrade05","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5","R-Vehicle-Metals04","R-Struc-Power-Upgrade01","R-Wpn-Cannon-Damage05","R-Struc-Research-Upgrade06","R-Wpn-Cannon6TwinAslt","R-Wpn-Cannon-ROF02","R-Cyborg-Hvywpn-Acannon","R-Cyborg-Metals05","R-Vehicle-Metals05","R-Struc-Research-Upgrade07","R-Wpn-Cannon-Damage06","R-Struc-RprFac-Upgrade04","R-Sys-Autorepair-General","R-Struc-Research-Upgrade08","R-Vehicle-Metals07","R-Wpn-Cannon-ROF04","R-Cyborg-Metals07","R-Wpn-Cannon-Damage09","R-Vehicle-Metals09","R-Cyborg-Metals09",...researchPlan,...priorities[1]];
function weapons(){return ["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon4AUTOMk1","Cannon1Mk1"];}
function produce(){
 if(rocketOverride&&!siege)return columnRox.produce();
 let funds=spare();
 for(const lab of built(RESEARCH_LAB).filter(structureIdle)){
  if(funds<80)break;
  const priority=airRisk()
   ?["R-Wpn-Cannon4AMk1","R-Wpn-AAGun01","R-Defense-AASite-QuadBof",...researchList()]:researchList();
  // One additional prerequisite. Keep the existing order of all other topics.
  if(gameTime>=100000&&!getResearch("R-Struc-RepairFacility",me).done&&pursueResearch(lab,"R-Struc-RepairFacility")){
   researchOrders++;funds-=85;break;
  }
  const normal=mixed&&!missiles?[...armourTech,...doctrine]:mixed?[...supportTech.slice(0,2),...opening,...supportTech.slice(2),...doctrine]:closeAssault?["R-Wpn-Flamer01Mk1",...priority.slice(0,5),"R-Wpn-Flamer-Damage03","R-Cyborg-Metals02",...priority.slice(5)]:priority;
  const goals=gameTime>65000?["R-Defense-Pillbox05"]:[]; 
  if(gameTime>290000)goals.push("R-Wpn-PlasmaCannon","R-Defense-PlasmaCannon");
  if(airRisk()||quiet())goals.unshift("R-Defense-AASite-QuadBof");
  if(getResearch("R-Wpn-PlasmaCannon",me).done)goals.push("R-Defense-Super-Cannon","R-Struc-VTOLFactory","R-Struc-VTOLPad","R-Wpn-Bomb05");
  for(const id of [...(siege?siegeTech:duel()?(brandActive?["R-Wpn-Mortar01Lt","R-Wpn-Mortar-Damage02",...brandTech]:["R-Wpn-Mortar01Lt","R-Wpn-Mortar-Damage02",...armorPath.slice(0,5),"R-Sys-MobileRepairTurret01",...armorPath.slice(5)]):[]),...goals,...normal]){
   const topic=getResearch(id,me);
   if(topic&&!topic.done&&pursueResearch(lab,id)){researchOrders++;funds-=85;break;}
  }
 }
 const forces=enumDroid(me);if(siege){groundBuild(forces,funds);return}if(duel()){
  let count=forces.filter(d=>guns(d)&&d.weapons[0].id==="Cyb-Wpn-Grenade").length;
  if(componentAvailable("Cyb-Wpn-Grenade")&&forces.length<135){
   for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
    if(count>=(brandActive?36:40)||funds<150)break;
    if(buildDroid(f,"Grenadier","CyborgLightBody","CyborgLegs",0,0,"Cyb-Wpn-Grenade")){count++;funds-=80;}
   }
  }
  brandBuild(forces,funds);return
 }if(phase){lateProduction(forces,funds);return}
 let trucks=forces.filter(d=>d.droidType===DROID_CONSTRUCT).length;
 let screen=forces.filter(d=>d.droidType===DROID_CYBORG).length;
 let escort=forces.filter(isFlak).length;
 const need=0;
 const lineCount=forces.filter(d=>guns(d)&&d.droidType===DROID_WEAPON).length;
 const gun=weapons().find(w=>componentAvailable(w));
 const plants=built(FACTORY);
 if(wallDone&&built(repairBay).length===5&&gameTime>=nextSite){
  if(isStructureAvailable(station,me)&&stationCount<30)funds-=365;
  else if(countFort<50&&gameTime%7200<4000)funds-=115;
 }
 const underAttack=gameTime<dangerUntil;
 const maxWorkers=underAttack||dangerEnd>gameTime?3:wallDone?6:10;
 const queued=plants.filter(f=>!structureIdle(f)).map(f=>getDroidProduction(f));
 let engineering=queued.filter(d=>d&&d.droidType===DROID_CONSTRUCT).length;
 let newEngineers=0;
 let plasmaCount=forces.filter(plasmaUnit).length+queued.filter(plasmaUnit).length;
 let batterySize=forces.filter(indirect).length;
 const fireScreen=!mixed&&closeAssault&&componentAvailable("CyborgFlamer01")&&!componentAvailable("Cyb-Hvywpn-HPV")&&!componentAvailable("Cyb-Hvywpn-Acannon");
 if(fireScreen){
  for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
   if(funds<75||screen>=60||forces.length>=145)break;
   if(buildDroid(f,"Flamer","CyborgLightBody","CyborgLegs",0,0,componentAvailable("Cyb-Wpn-Thermite")?"Cyb-Wpn-Thermite":"CyborgFlamer01")){screen++;funds-=75;}
  }
 }
 for(const f of plants.filter(structureIdle)){
  if(funds<90||!componentAvailable("HalfTrack"))break;
  if(trucks+engineering<maxWorkers&&gameTime>=nextTruck){
   if(buildDroid(f,"Engineer","Body1REC","HalfTrack",0,0,"Spade1Mk1")){engineering++;newEngineers++;if(wallDone||gameTime>180000)nextTruck=gameTime+30000;funds-=85;}
   continue;
  }
  if(!componentAvailable("Body5REC"))break;
  if(escort<need&&componentAvailable(flak)&&buildDroid(f,"Cyclone","Body5REC","HalfTrack",0,0,flak)){
   escort++;funds-=220;continue;
  }
  if(componentAvailable(plasmaGun)&&plasmaCount<25){
   if(funds>=400&&buildDroid(f,"Plasma",componentAvailable("Body11ABT")?"Body11ABT":"Body5REC","HalfTrack",0,0,plasmaGun)){funds-=580;plasmaCount++;}
   continue;
  }
  if(!componentAvailable(plasmaGun)&&getResearch("R-Struc-Research-Upgrade06",me).done&&forces.length>=124)continue;
  if(mixed&&missiles&&batterySize<20&&(componentAvailable("Mortar3ROTARYMk1")||componentAvailable("Mortar1Mk1"))){
   if(buildDroid(f,"Support","Body5REC","HalfTrack",0,0,componentAvailable("Mortar3ROTARYMk1")?"Mortar3ROTARYMk1":"Mortar1Mk1")){batterySize++;funds-=175;continue;}
  }
  if(mixed&&!missiles&&gun==="Cannon1Mk1"&&lineCount>=32)break;
  if((!mixed||missiles)&&chosen&&lineCount>=[125,95,58][mix]&&screen<[10,38,78][mix])continue;
  if(gun==="Cannon1Mk1"&&forces.length>=(airRisk()?122:135))continue;
  const body=componentAvailable("Body11ABT")&&gun!=="Cannon1Mk1"?"Body11ABT":"Body5REC";
  if(gun&&buildDroid(f,"Line "+gun,body,"HalfTrack",0,0,gun))funds-=230;
 }
 for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
  if(mixed&&!missiles&&screen>=12)break;
  if(fireScreen||funds<160||screen>=(chosen?[10,38,78][mix]:17)||forces.length>140)break;
  if(mixed&&missiles&&componentAvailable("Cyb-Wpn-Grenade")&&batterySize<35&&buildDroid(f,"Grenadier","CyborgLightBody","CyborgLegs",0,0,"Cyb-Wpn-Grenade")){batterySize++;screen++;funds-=80;continue;}
  const heavy=["Cyb-Hvywpn-Acannon","Cyb-Hvywpn-HPV","Cyb-Hvywpn-Mcannon"].find(w=>componentAvailable(w));
  if(buildDroid(f,"Guard "+(heavy||"LC"),heavy?"CyborgHeavyBody":"CyborgLightBody","CyborgLegs",0,0,heavy||"CyborgCannon")){funds-=120;screen++;}
 }
}
// RO_1v1Full_FIX has 29 traversable columns between the cliffs.
const wallY=home.y<goal.y?40:mapHeight-41;
const gateColumns=[6,7,8,28,29,30];
const plan=[];
for(let x=4;x<=32;x++){
 const gate=gateColumns.includes(x);
 const kind=gate?"A0HardcreteMk1Gate":(x%3===0||x===4||x===32?"WallTower02":"A0HardcreteMk1Wall");
 plan.push({x:x,y:wallY,kind:kind});
}
plan.sort((a,b)=>Math.abs(a.x-18)-Math.abs(b.x-18));
let assigned={};
const repairBay="A0RepairCentre3";
let sitePending=0, lastBuilt=0;
function buildRepairs(workers,idle){
 const bays=enumStruct(me,repairBay),ready=bays.filter(s=>s.status===BUILT);
 if(ready.length!==lastBuilt){
  lastBuilt=ready.length;
  debug("CENTRES "+gameTime+" "+lastBuilt+" "+ready.map(s=>s.x+","+s.y).join(" "));
 }
 if(ready.length>=5)return false;
 const site=bays.find(s=>s.status!==BUILT);
 if(site){
  sitePending=0;
  let helping=0;
  for(const d of idle)if(droidCanReach(d,site.x,site.y)&&orderDroidObj(d,DORDER_HELPBUILD,site))helping++;
  if(helping)debug("ASSIST "+gameTime+" "+site.id+" "+helping+" "+idle.length+" "+workers.length);
  return true;
 }
 if(gameTime<sitePending)return true;
 if(!isStructureAvailable(repairBay,me)||spare()<100)return false;
 // Stay behind the line and leave both gate lanes clear.
 const y=wallY-16*Math.sign(uy);
 for(const shift of [0,4,-4])for(const x of [11,25,18,14,22]){
  const pos={x,y:y+shift*Math.sign(uy)};
  if(bays.some(b=>distance(b,pos)<3))continue;
  const lead=nearest(idle,pos);
  const loc=pickStructLocation(lead,repairBay,pos.x,pos.y);
  if(!loc||distance(pos,loc)>2||gateColumns.includes(loc.x)||bays.some(b=>distance(b,loc)<3))continue;
  if(droidCanReach(lead,loc.x,loc.y)&&orderDroidBuild(lead,DORDER_BUILD,repairBay,loc.x,loc.y)){
   sitePending=gameTime+8000;
   debug("BAY "+gameTime+" "+lead.id+" "+loc.x+" "+loc.y);
   return true;
  }
 }
 return false;
}
// Remember the actual starting economy, including mirrored spawn and module counts.
const essential=['A0LightFactory','A0CyborgFactory','A0PowerGenerator','A0ResourceExtractor','A0ResearchFacility','A0CommandCentre'];
const modulesByKind={A0LightFactory:'A0FacMod1',A0PowerGenerator:'A0PowMod1',A0ResearchFacility:'A0ResearchModule1'};
let blueprint=[],homeCounts='',dangerUntil=0;
function restore(workers,idle){
 const tasks=[],counts=[],risk=gameTime<dangerUntil;
 const bad=risk?enumRange(home.x,home.y,34,ENEMIES,true).filter(e=>e.type===DROID&&guns(e)):[];
 for(const [index,kind] of essential.entries()){
  if(phase===2&&kind==="A0LightFactory")continue;
  const list=enumStruct(me,kind);
  if(!blueprint[index])blueprint[index]=list.map(s=>({kind,x:s.x,y:s.y,modules:s.modules||0,until:0}));
  const count=list.filter(s=>s.status===BUILT).length;
  counts.push(count);
  for(const p of blueprint[index]){
   const s=list.find(s=>s.x===p.x&&s.y===p.y);
   if(!idle.length)continue;
   const mod=modulesByKind[kind];
   const upgrade=s&&s.status===BUILT&&mod&&s.modules<p.modules;
   const damaged=s&&s.status===BUILT&&s.health<85;
   if(s&&s.status===BUILT&&!upgrade&&!damaged)continue;
   if(bad.some(e=>distance(e,p)<6))continue;
   const job=upgrade?mod:kind;
   if((upgrade||!s)&&(!isStructureAvailable(job,me)||gameTime<p.until||spare()<0))continue;
   const priority=count===0&&index<3?-10:index;
   tasks.push({p,s,job,score:priority+(s&&s.status!==BUILT?-2:damaged?6:upgrade?1:0)});
  }
 }
 if(counts.join()!=homeCounts){
  homeCounts=counts.join();debug('ECON '+gameTime+' '+homeCounts);
 }
 let budget=Math.min(idle.length,Math.max(1,Math.ceil(workers.length*.6)));
 for(const {p,s,job} of tasks.sort((a,b)=>a.score-b.score)){
  if(!budget)break;
  const d=nearest(idle,p);
  if(!droidCanReach(d,p.x,p.y))continue;
  let ok;
  if(!s||job!==p.kind){
   ok=orderDroidBuild(d,DORDER_BUILD,job,p.x,p.y);
   p.until=gameTime+8000;
   if(ok)debug('RESTORE '+[gameTime,job,p.x,p.y,d.id].join(' '));
  }else if(s.status!==BUILT)ok=orderDroidObj(d,DORDER_HELPBUILD,s);
  else ok=orderDroidObj(d,DORDER_REPAIR,s);
  if(ok){budget--;idle.splice(idle.indexOf(d),1);}
 }
}

const plasmaGun="Laser4-PlasmaCannon",fort="PillBox5",station="Emplacement-PlasmaCannon";
const plasmaUnit=d=>d&&guns(d)&&d.weapons[0].id===plasmaGun;
let wallDone=false, dangerEnd=0, nextTruck=0, nextSite=0, readyWave=false, nextStep=0;
const rear=n=>wallY-Math.sign(uy)*n;
const fortSites=[];
for(const row of [12,10,8,6,4]){
 for(const x of [10,17,26,12,20,24,14,22,5,31])fortSites.push({x,y:rear(row)});
}
let countFort=0;
function shelterBuild(idle,risks){
 if(countFort<50)develop(idle,fort,50,110,risks);
 else if(stationCount<30)develop(idle,station,30,370,risks);
}
function plasmaFight(group,foes){
 if(!group.length){readyWave=false;return}
 if(!readyWave&&group.length>=25){
  readyWave=true;launched=gameTime;debug("LAUNCH25 "+gameTime+" "+group.length);
 }
 if(gameTime<nextStep)return;
 nextStep=gameTime+1500;
 let aiming=0,repairing=0;
 for(const d of group){
  if(d.order===DORDER_RTR)repairing++;
  const target=nearest(foes.filter(o=>distance(d,o)<=9.7),d);
  if(target){
   aiming++;
   if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,target);
   continue;
  }
  if(d.order===DORDER_ATTACK||d.order===DORDER_MOVE)continue;
  if(!readyWave){move(d,{x:10+d.id%17,y:rear(17+d.id%2)});continue}
  const p=nearest(foes,d)||goal;
  const r=Math.max(1,distance(d,p)),step=Math.min(5,r);
  move(d,{x:Math.round(d.x+(p.x-d.x)*step/r),y:Math.round(d.y+(p.y-d.y)*step/r)});
 }
 debug("PLGROUP "+gameTime+" "+group.length+" "+aiming+" "+repairing);
}

const castle="X-Super-Cannon",airPlant="A0VTolFactory1",pad="A0VtolPad",bomb="Bomb5-VTOL-Plasmite";
let phase=0, launched=0, raid=false, raids=0,buildAfter=0,progressAt=0,airTick=0;
const plots={},taken={},anchor={};
let castleCount=0,stationCount=0,lastBaseContact=0;
const ordersDue={};
function eventStructureBuilt(s){
 if(s.player!==me||taken[s.id])return;
 taken[s.id]=true;
 if(s.stattype===DEFENSE){
  if(enumStruct(me,fort).some(e=>e.id===s.id)){countFort++;debug("SITE "+gameTime+" "+s.x+" "+s.y+" "+countFort)}
  if(enumStruct(me,castle).some(e=>e.id===s.id)){castleCount++;debug("CASTLE "+gameTime+" "+s.x+" "+s.y+" "+castleCount)}
  if(enumStruct(me,station).some(e=>e.id===s.id)){stationCount++;debug("STATION "+gameTime+" "+s.x+" "+s.y+" "+stationCount)}
 }
}
function slots(kind){
 if(plots[kind])return plots[kind];
 const list=[];
 if(kind===fort){
  list.push(...fortSites);
  for(const off of [13,11,9,7,5])for(const x of [4,10,13,16,19,22,25,32])list.push({x,y:rear(off)});
 }else if(kind===castle){
  for(const offset of [5,2,-2,-5,-8,-11,-14,-17,-20,-23,-26])
   for(const x of [5,31,10,26,13,23,16,20])list.push({x,y:rear(offset)});
 }else if(kind===airPlant){
  list.push(...blueprint[0]);
 }else{
  const rows=kind===station?[14,12,10,8,6,4,2,18,16]:[34,36,32,30,28,26,24,22,20,18,16,14,12,10,8,6];
  for(const off of rows)for(let x=4;x<=32;x+=2)if(!gateColumns.includes(x))list.push({x,y:rear(off)});
 }
 if(kind===pad)for(let y=35;y>=2;y-=2)for(let x=5;x<=31;x+=2)if(!gateColumns.includes(x))list.push({x,y:rear(y)});
 plots[kind]=list;return list
}
function develop(idle,kind,limit,price,risks){
 if(!idle.length||!isStructureAvailable(kind,me))return;
 const safe=kind===castle?18:11;
 const items=enumStruct(me,kind),pending=items.filter(s=>s.status!==BUILT);
 for(const s of pending){
  if(!idle.length||risks.some(e=>distance(e,s)<safe))continue;
  const d=nearest(idle,s);
  if(orderDroidObj(d,DORDER_HELPBUILD,s))idle.splice(idle.indexOf(d),1);
 }
 // Count trucks en route as well as visible foundations.
 const due=ordersDue[kind]||(ordersDue[kind]=[]);
 for(let i=due.length-1;i>=0;i--){
  const q=due[i];
  if(items.some(a=>a.x===q.x&&a.y===q.y)){due.splice(i,1);continue}
  if(gameTime>=q.until){
   // A delayed builder still owns its slot until it stops or the order is cancelled.
   if(kind===fort&&enumDroid(me,DROID_CONSTRUCT).some(d=>d.id===q.worker&&d.order===DORDER_BUILD)){
    q.until=gameTime+1600;continue;
   }
   due.splice(i,1);
  }
 }
 if(due.length+(kind===fort?countFort+pending.length:kind===castle?castleCount+pending.length:kind===station?stationCount+pending.length:items.length)>=limit||!idle.length||gameTime<buildAfter||spare()<price||pending.filter(s=>!risks.some(e=>distance(e,s)<safe)).length>=3)return;
 const sites=slots(kind),start=anchor[kind]||0;
 for(let j=0;j<sites.length;j++){
  const idx=(start+j)%sites.length,p=sites[idx];
  if((p.retry||0)>gameTime||risks.some(e=>distance(e,p)<safe)||!structureCanFit(kind,p.x,p.y))continue;
  p.retry=gameTime+45000;
  const d=nearest(idle.filter(u=>droidCanReach(u,p.x,p.y)),p);
  if(!d)continue;
  if(orderDroidBuild(d,DORDER_BUILD,kind,p.x,p.y)){
   due.push({worker:d.id,x:p.x,y:p.y,until:gameTime+45000});
   debug("BUILD6 "+gameTime+" "+kind+" "+p.x+" "+p.y);
   anchor[kind]=(idx+1)%sites.length;buildAfter=gameTime+2400;
   idle.splice(idle.indexOf(d),1);
   if(kind===castle)for(let k=0;k<1&&idle.length;k++){
    const helper=nearest(idle,p);
    if(orderDroidBuild(helper,DORDER_BUILD,kind,p.x,p.y))idle.splice(idle.indexOf(helper),1);
   }
   return;
  }
 }
}
function expansion(idle,risks){
 if(phase===1){
  if(countFort<50)develop(idle,fort,50,110,risks);
  else if(stationCount<30)develop(idle,station,30,350,risks);
  else if(castleCount<50)develop(idle,castle,50,1000,risks);
  else if(isStructureAvailable(airPlant,me)&&componentAvailable(bomb)){
   phase=2;debug("CONVERT "+gameTime);
  }
 }
 if(phase===2){
  const old=enumStruct(me,"A0LightFactory");
  if(old.length>1&&idle.length){
   const d=nearest(idle,old[0]);
   if(orderDroidObj(d,DORDER_DEMOLISH,old[0]))idle.splice(idle.indexOf(d),1);
  }
  for(const f of built(airPlant)){
   if(!idle.length||f.modules>=2||!isStructureAvailable("A0FacMod1",me))continue;
   const d=nearest(idle,f);
   if(orderDroidBuild(d,DORDER_BUILD,"A0FacMod1",f.x,f.y))idle.splice(idle.indexOf(d),1);
  }
  if(built(airPlant).length<4)develop(idle,airPlant,4,100,risks);
  else develop(idle,pad,Math.min(55,getStructureLimit(pad,me)),100,risks);
 }
}
function lateProduction(forces,funds){
 const workers=forces.filter(d=>d.droidType===DROID_CONSTRUCT);
 if(phase===1&&workers.length<13&&gameTime>=nextTruck){
  const plant=built(FACTORY).find(structureIdle);
  if(plant&&buildDroid(plant,"Engineer",componentAvailable("Body11ABT")?"Body11ABT":"Body5REC","HalfTrack",0,0,"Spade1Mk1"))nextTruck=gameTime+14000;
 }
 const aircraft=forces.filter(d=>d.isVTOL);
 if(phase===1&&forces.length<52&&funds>1800){
  const factory=built(FACTORY).find(structureIdle);
  if(factory)buildDroid(factory,"Fallback plasma","Body11ABT","HalfTrack",0,0,plasmaGun);
 }
 const excess=forces.length-aircraft.length-(Math.min(150,getDroidLimit(me))-101);
 if(phase===2&&excess>0){
  const pool=forces.filter(d=>guns(d)&&!d.isVTOL).sort((a,b)=>Number(plasmaUnit(a))-Number(plasmaUnit(b))||a.health-b.health);
  let n=excess-pool.filter(d=>d.order===DORDER_RECYCLE).length;
  for(const d of pool)if(n>0&&d.order!==DORDER_RECYCLE&&orderDroid(d,DORDER_RECYCLE))n--;
 }
 if(phase<2||built(pad).length<Math.min(50,getStructureLimit(pad,me)))return;
 const factories=built(airPlant);
 let count=aircraft.length+factories.filter(f=>!structureIdle(f)).length;
 for(const f of factories.filter(structureIdle)){
  if(count>=100||funds<450)break;
  if(buildDroid(f,"Plasmite","Body1REC","V-Tol",0,0,bomb)){count++;funds-=470}
 }
}
// Fly on move orders to the left edge before enabling Warzone's Alt-patrol.
let wing={},strikeAt=0,stageAt=0,cleared=false,baseSeen=false,dropSeen={};
function airPlan(units,foes){
 if(gameTime<airTick)return;
 airTick=gameTime+(raid?500:1500);
 const fleet=units.filter(d=>d.isVTOL&&guns(d)&&d.weapons[0].id===bomb);
 const armed=fleet.filter(d=>d.weapons[0].armed===100);
 const north=goal.y<home.y;
 const fromEdge=n=>north?n:mapHeight-1-n;
 const side=d=>fromEdge(d.y);
 const mid=Math.floor(mapWidth/2);
 const targets=foes.filter(o=>o.type===STRUCTURE&&side(o)<24);
 const tanks=foes.filter(o=>o.type===DROID&&guns(o));
 checkCorridor(armed);if(!raid&&armed.length>=100){raid=true;stageAt=gameTime;debug("AIR100 "+gameTime+" "+armed.length)}
 if(raid&&targets.length){baseSeen=true;lastBaseContact=gameTime}
 if(strikeAt&&baseSeen&&!cleared&&gameTime-lastBaseContact>15000&&fleet.some(d=>side(d)<24)){
  cleared=true;debug("CLEANUP "+gameTime)
 }
 let ready=0;
 for(const d of fleet){
  if(d.weapons[0].lastFired&&!dropSeen[d.id]){
   dropSeen[d.id]=1;debug("DROP "+gameTime+" "+d.id+" "+d.x+" "+d.y);
  }
  if(d.weapons[0].armed!==100){delete wing[d.id];continue}
  if(!raid){if(d.id===scoutPlane||d.order===DORDER_RTB)continue;if(d.order!==DORDER_HOLD)orderDroid(d,DORDER_HOLD);continue}
  // After the first run, sweep the surviving structures. Each group covers a sector.
  if(strikeAt&&gameTime-strikeAt>30000){
   if(targets.length){
    const remaining=targets.filter(o=>[FACTORY,CYBORG_FACTORY,VTOL_FACTORY,POWER_GEN,RESEARCH_LAB].includes(o.stattype));
    const group=remaining.length?remaining:targets;
    const aim=group[Math.floor(d.id/2)%group.length];
    if(!wing[d.id]||wing[d.id]===2||gameTime-wing[d.id]>13000){
     if(orderDroidLoc(d,DORDER_PATROL,aim.x,aim.y)){
      if(!wing[d.id]||wing[d.id]===2)debug("SWEEP "+gameTime+" "+aim.x+" "+aim.y);
      wing[d.id]=gameTime;
     }
    }
    continue;
   }
   if(cleared&&tanks.length){
    if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,nearest(tanks,d));
    continue;
   }
   if(d.order!==DORDER_MOVE)orderDroidLoc(d,DORDER_MOVE,6+d.id%24,fromEdge(20+d.id%3));
   continue;
  }
  if(wing[d.id]===2&&d.order===DORDER_PATROL)continue;
  if(side(d)<=16&&(north?d.x<=9:d.x>=27)){wing[d.id]=1;ready++;continue}
  if(wing[d.id]!==1&&d.order!==DORDER_MOVE){
   orderDroidLoc(d,DORDER_MOVE,north?4+d.id%4:32-d.id%4,fromEdge(6+Math.floor(d.id/4)%10));
  }
 }
 if(!strikeAt&&raid&&(ready>=100||ready>=75&&gameTime-stageAt>42000)){
  strikeAt=gameTime;debug("STAGED "+gameTime+" "+ready+" "+armed.length);
 }
 if(strikeAt&&gameTime-strikeAt<=30000)for(const d of armed){
  if(wing[d.id]!==1||cleared&&!targets.length)continue;
  if(orderDroidLoc(d,DORDER_PATROL,mid,fromEdge(12))){
   wing[d.id]=2;raids++;if(raids<=3)debug("BOMB "+gameTime+" "+d.id+" "+mid+" "+fromEdge(12))
  }
 }
 if(raid&&!strikeAt&&gameTime%5000<500)debug("FORM "+gameTime+" "+ready+" "+armed.length);
 if(gameTime>=progressAt){
  progressAt=gameTime+30000;
  if(fleet.length)debug("OBS "+[goal.x,goal.y,foes.length,targets.length,fleet[0].x,fleet[0].y,fleet[0].order,fleet[0].weapons[0].armed].join(" "));
  debug("CREW "+units.filter(d=>d.droidType===DROID_CONSTRUCT).map(d=>[d.x,d.y,d.order].join(",")).join(" "));
  debug("EXT "+[gameTime,phase,built(station).length,built(castle).length,built(FACTORY).length,built(airPlant).length,built(pad).length,fleet.length,armed.length,raids,built(site).length,units.length,spare()].join(" "));
 }
}
function fallbackLine(units,foes){
 for(const d of units){
  if(!guns(d)||d.isVTOL||d.order===DORDER_RECYCLE||d.order===DORDER_RTR)continue;
  const near=nearest(foes,d);
  // Only ground forces pursue surviving units after the base raid.
  if(raids&&lastBaseContact&&gameTime-lastBaseContact>40000){
   if(near&&distance(d,near)<10){
    if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,near);
   }else if(d.order!==DORDER_MOVE)move(d,near||{x:9+d.id%18,y:goal.y-Math.sign(uy)*10});
   continue;
  }
  if(near&&distance(d,near)<9.7&&depth(d)<43){if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,near)}
  else {
   const dest={x:6+d.id%25,y:rear(phase===2?10+d.id%4:castleCount<14?-6-d.id%4:-Math.min(41,16+Math.floor((castleCount-14)/6)*5)-d.id%4)};
   if(d.order!==DORDER_MOVE&&distance(d,dest)>5)move(d,dest);
  }
 }
}

function maintain(){
 if(rocketOverride&&!siege)return columnRox.maintain();
 const workers=enumDroid(me,DROID_CONSTRUCT);
 const risks=enumRange(18,wallY,60,ENEMIES,true).filter(e=>guns(e)&&!e.isVTOL);
 const exposed=workers.filter(d=>risks.some(e=>distance(d,e)<(phase?14:11))||phase&&d.health<70);
 for(const d of exposed){
  if(d.health<70&&built(repairBay).length){if(d.order!==DORDER_RTR)orderDroid(d,DORDER_RTR)}
  else if(d.order!==DORDER_MOVE||risks.some(e=>distance(d,e)<12))move(d,{x:d.x<18?7:29,y:rear(13)});
 }
 const idle=workers.filter(d=>!exposed.includes(d)).filter(d=>![DORDER_BUILD,DORDER_HELPBUILD,DORDER_RTR,DORDER_REPAIR,DORDER_DEMOLISH].includes(d.order));
 if(!idle.length)return;
 if(siege)reclaimGround(idle);
 restore(workers,idle);
 if(!idle.length||((!phase||built(repairBay).length<2)&&buildRepairs(workers,idle)))return;
 if(siege||duel()){defendSky(idle);return}
 if(phase){
  defendSky(idle);
  expansion(idle,risks);
  return;
 }
 const here=enumStruct(me).filter(s=>s.y===wallY);
 if(here.filter(s=>s.status===BUILT).length>=28||gameTime>220000)wallDone=true;
 if(enumRange(18,wallY,20,ENEMIES,true).some(guns))dangerEnd=gameTime+45000;
 if(wallDone||dangerEnd>gameTime){
  defendSky(idle);
  if(idle.length)shelterBuild(idle,risks);
  for(const d of idle)if(d.order!==DORDER_MOVE&&(d.y-wallY)*uy>-12)move(d,{x:10+d.id%17,y:rear(18)});
  return;
 }
 const cells={};
 for(const s of here)cells[s.x]=s;
 for(const cell of plan){
  if(!idle.length)break;
  const x=cell.x, s=cells[x];
  if(s&&s.status===BUILT)continue;
  const owner=workers.find(d=>d.id===assigned[x]);
  if(owner&&[DORDER_BUILD,DORDER_HELPBUILD].includes(owner.order))continue;
  if(!isStructureAvailable(cell.kind,me)||spare()<50)continue;
  const d=nearest(idle,cell);
  if(s?orderDroidObj(d,DORDER_HELPBUILD,s):orderDroidBuild(d,DORDER_BUILD,cell.kind,x,wallY)){
   assigned[x]=d.id;idle.splice(idle.indexOf(d),1);
  }
 }
 for(const s of here.filter(s=>s.status===BUILT&&s.health<96).sort((a,b)=>a.health-b.health)){
  if(!idle.length)break;
  const d=nearest(idle,s);
  if(orderDroidObj(d,DORDER_REPAIR,s))idle.splice(idle.indexOf(d),1);
 }
 defendSky(idle);
 // Clear gate approaches once the builders have sealed the line.
 for(const d of idle){
  if(!released&&(d.y-wallY)*uy>-3&&d.order!==DORDER_MOVE)
   orderDroidLoc(d,DORDER_MOVE,clamp(d.x,10,26),wallY-Math.sign(uy)*7);
 }
 if(released||!idle.length||spare()<220)return;
 const oldTowers=enumStruct(me,"WallTower02").filter(s=>s.y!==wallY);
 for(let i=0;i<2&&idle.length&&oldTowers.length+i<24;i++){
  const k=oldTowers.length+i;
  const pos=hardpoint(k);
  const d=nearest(idle,pos);
  const loc=pickStructLocation(d,"WallTower02",pos.x,pos.y);
  if(loc&&distance(loc,pos)<3&&orderDroidBuild(d,DORDER_BUILD,"WallTower02",loc.x,loc.y)){orders[3]++;idle.splice(idle.indexOf(d),1);}
 }
}
let released=false, nextRotate=0, search=false;
function move(d,p){
 if(distance(d,p)<1.6)return;
 if(droidCanReach(d,p.x,p.y))orderDroidLoc(d,DORDER_MOVE,p.x,p.y);
}
// Use observed ground contacts only. A group attacking one gate should draw
// reinforcements before it opens. Leave the opposite wing covered.
let alarmUntil=0, alarmX=18, alarmActive=false;
function assignGuard(army,enemies){
 const front=e=>(e.y-wallY)*uy;
 const near=enemies.filter(e=>e.type===DROID&&front(e)<8);
 const intruders=near.filter(e=>front(e)<-1);
 const left=near.filter(e=>e.x<15),right=near.filter(e=>e.x>21);
 const group=left.length>=right.length?left:right;
 if(intruders.length||group.length>=6){
  const focus=intruders.length?intruders:group;
  alarmX=Math.round(focus.reduce((v,e)=>v+e.x,0)/focus.length);
  alarmUntil=gameTime+12000;
 }
 const active=gameTime<alarmUntil;
 if(active!==alarmActive)debug("GUARD "+gameTime+" "+active+" "+alarmX);
 alarmActive=active;
 if(!active)return false;
 const anchor={x:alarmX,y:wallY-uy*5};
 const local=army.filter(d=>front(d)<12).sort((a,b)=>distance(a,anchor)-distance(b,anchor));
 const concentrate=local.length>=12&&near.length>=4&&choose5("allocation",near.length>local.length?"outnumbered":"supported");
 const count=Math.ceil(local.length*(intruders.length ? .85 : concentrate ? .78 : .68));
 if(local.length>=12&&near.length>=4&&!intruders.length)mark5("allocation",count);
 const deep=intruders.filter(e=>front(e)<-7);
 for(let i=0;i<count;i++){
  const d=local[i];
  const pursuing=deep.length&&i<Math.min(count*.65,deep.length*3+10);
  const target=nearest(pursuing?deep:intruders,d);
  if(target&&front(d)>-16&&fallback(d,distance(d,target),7,target,across(d)))continue;
  if(!chosen&&target&&distance(d,target)<4&&front(d)>-16){
   move(d,{x:clamp(d.x+(d.x<target.x?-3:3),4,32),y:d.y-3*Math.sign(uy)});continue;
  }
  if(target){orderDroidObj(d,DORDER_ATTACK,target);continue;}
  // Stagger ranks across the pressured shoulder, with a clear gate approach.
  const x=clamp(alarmX+(alarmX<18?1:-1)*((d.id%11)-2),4,32);
  const p={x,y:wallY-uy*(3+Math.floor(d.id/11)%5)};
  const close=nearest(near,d);
  if(close&&front(d)>-10&&fallback(d,distance(d,close),7,close,across(d)))continue;
  if(close&&distance(d,close)<6&&front(close)<1)orderDroidObj(d,DORDER_ATTACK,close);
  else move(d,p);
 }
 for(const d of local.slice(count)){
  const p={x:alarmX<18?26:10,y:wallY-uy*6};
  if(distance(d,p)>6)move(d,p);
 }
 return true;
}

// Send a mobile column out through the free gate when a large flank commits.
// Keep those orders separate from the wall defenders and track by ID.
let sortie=[],freeGate=0,dispatched=false;
function counterRaid(army,enemies,foes){
 const ydir=Math.sign(uy);
 const pressure=enemies.filter(e=>e.type===DROID&&(e.y-wallY)*ydir<9);
 if(!dispatched&&pressure.length>=12&&army.length>=(posture===2?40:65)){
  const l=pressure.filter(e=>e.x<16).length,r=pressure.filter(e=>e.x>20).length;
  if(posture===2||Math.max(l,r)>=pressure.length*.75){
   freeGate=l>r?29:7;
   const gate={x:freeGate,y:wallY};
   // Keep a tank reserve at each gate. Cyborgs cannot replace cannon cover.
   const tanks=army.filter(d=>d.droidType===DROID_WEAPON);
   const coverNeeded=Math.max(gateColumns.length*3,Math.ceil(pressure.length/2));
   let raidSize=Math.min(Math.floor(army.length*(posture===2 ? .65:.41)),tanks.length-coverNeeded);
   if(raidSize<gateColumns.length)return;
   if(choose5("allocation",pressure.length>army.length?"outnumbered":"supported"))
    raidSize=Math.max(gateColumns.length,Math.floor(raidSize*.75));
   mark5("allocation",raidSize);
   sortie=tanks.sort((a,b)=>distance(a,gate)-distance(b,gate)).slice(0,raidSize).map(d=>d.id);
   dispatched=true;
   debug("SORTIE "+gameTime+" "+freeGate+" "+sortie.length);
  }
 }
 if(!dispatched)return;
 const production=foes.filter(e=>e.type===STRUCTURE&&(e.stattype===FACTORY||e.stattype===CYBORG_FACTORY));
 for(let i=army.length-1;i>=0;i--){
  const d=army[i];
  if(!sortie.includes(d.id))continue;
  army.splice(i,1);
  const z=(d.y-wallY)*ydir, x=freeGate+d.id%3-1;
  if(z<4){move(d,{x,y:wallY+ydir*6});continue;}
  if(depth(d)<span-21){move(d,{x,y:goal.y-ydir*12});continue;}
  const t=nearest(production,d)||nearest(foes.filter(e=>depth(e)>span-22),d);
  if(t)orderDroidObj(d,DORDER_ATTACK,t);
  else move(d,goal);
 }
}

let breached=false;
let returning={},fixed={};
// Intercept at the threatened entrance, then follow any breakthrough into the base.
let closeAssault=false,holding=false,interceptX=18;
function intercept(force,enemies){
 const sign=Math.sign(uy),z=d=>(d.y-wallY)*sign;
 const incoming=enemies.filter(e=>e.type===DROID&&z(e)<=10);
 // Count visible attackers, not the opponent name or the map seed.
 const rush=enemies.filter(e=>e.type===DROID&&(/Flam|Thermite/i.test(e.weapons[0].id)||
   (e.droidType===DROID_WEAPON&&/^MG/.test(e.weapons[0].id))));
 const groundContacts=enemies.filter(e=>e.type===DROID);
 const fireTeam=rush.filter(e=>/Flam|Thermite/i.test(e.weapons[0].id));
 const massMG=rush.length>=6&&rush.length*2>=groundContacts.length;
 if(!closeAssault&&(fireTeam.length>=2||massMG)){
  closeAssault=true;debug("SCREEN "+gameTime+" "+rush.length);
 }
 const deep=incoming.filter(e=>z(e)<-3);
 const crowd=closeAssault?incoming.filter(e=>rush.includes(e)):[];
 if(deep.length||crowd.length>=6&&(!released||crowd.length>=12)){
  dangerUntil=gameTime+7000;
  const wave=deep.length?deep:incoming;
  const left=wave.filter(e=>e.x<18);
  const main=left.length*2>=wave.length?left:wave.filter(e=>e.x>=18);
  interceptX=Math.round(main.reduce((x,e)=>x+e.x,0)/main.length);
 }
 if(gameTime>=dangerUntil){holding=false;return false;}
 if(!holding)debug('RECALL '+[gameTime,force.length,incoming.length,deep.length].join(' '));
 holding=true;sortie=[];scouts=[];mustering=false;
 const focus=deep.length?deep:incoming;
 // In a mild incursion leave the far wing on its current orders.
 if(force.length>=24&&incoming.length&&deep.length<6){
  const split=choose5("defence",deep.length?"inside":"gate");
  const reserve=force.filter(d=>Math.abs(d.x-interceptX)>10&&d.id%3===0);
  if(reserve.length){
   mark5("defence",reserve.length);
   if(split)force=force.filter(d=>!reserve.includes(d));
  }
 }
 const borgs=focus.filter(e=>e.droidType===DROID_CYBORG);
 for(const d of force){
  const flame=['CyborgFlamer01','Cyb-Wpn-Thermite'].includes(d.weapons[0].id);
  const local=nearest(incoming,d),priority=nearest(flame&&borgs.length?borgs:focus,d);
  const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  const t=priority&&distance(priority,d)<=range?priority:local;
  if(t&&distance(t,d)<=range){orderDroidObj(d,DORDER_ATTACK,t);continue;}
  const target=priority||{x:interceptX,y:wallY};
  const x=clamp(target.x+d.id%7-3,4,32);
  const y=deep.length?target.y:wallY-sign*((flame?1:3)+d.id%3);
  move(d,{x,y});
 }
 return true;
}

// Match-local observations. The offline learner alone writes the persistent policy.
const policy5={"phase": 0, "table": {"allocation.close.outnumbered": 0, "allocation.close.supported": 0, "allocation.other.outnumbered": 0, "allocation.other.supported": 1, "allocation.rockets.outnumbered": 1, "allocation.rockets.supported": 1, "defence.close.gate": 0, "defence.close.inside": 1, "defence.other.gate": 0, "defence.other.inside": 0, "defence.rockets.gate": 0, "defence.rockets.inside": 0, "flank.close.advance": 1, "flank.other.advance": 0, "flank.rockets.advance": 0, "retreat.close.home": 0, "retreat.close.push": 0, "retreat.other.home": 0, "retreat.other.push": 0, "retreat.rockets.home": 0, "retreat.rockets.push": 0, "timing.close.formed": 0, "timing.close.late": 0, "timing.other.formed": 0, "timing.other.late": 0, "timing.rockets.formed": 1, "timing.rockets.late": 0}, "train": false};
let epoch5=-1,state5=null,selected5={},used5={},history5={},timed5=false;
function sample5(ground,foes){
 if(epoch5>=0&&gameTime-epoch5<12000)return;
 const positions=ground.map(depth).sort((a,b)=>a-b);
 const front=positions.length?positions[Math.floor(positions.length*.6)]:0;
 const homeHP=enumStruct(me).reduce((n,s)=>n+(depth(s)<Math.abs(wallY-home.y)-6?s.health/100:0),0);
 const breach=foes.filter(e=>e.type===DROID&&(e.y-wallY)*Math.sign(uy)<-3).length;
 if(state5){
  const delta=[killed-state5.k,losses-state5.l,Math.round(front-state5.f),
   Math.round(100*(homeHP-state5.hp)),state5.b-breach];
  for(const name of Object.keys(selected5)){
   const a=selected5[name];
   debug("MOVE5 "+[epoch5,name,a.key,a.act,used5[name]||0,...delta].join(" "));
  }
 }
 state5={f:front,k:killed,l:losses,hp:homeHP,b:breach};
 epoch5=gameTime;selected5={};used5={};
}
function choose5(name,context){
 if(!selected5[name]){
  const key=name+"."+(closeAssault?"close":rocketsSeen?"rockets":"other")+"."+context;
  const n=history5[key]||0;
  history5[key]=n+1;
  const prior=policy5.table[key]||0;
  // Opposite exploration orders on paired games. Never consult opponent identity.
  const act=policy5.train?(prior+policy5.phase+n+name.length)%2:prior;
  selected5[name]={key,act};
 }
 return selected5[name].act;
}
function mark5(name,n){used5[name]=(used5[name]||0)+n;}
function launch5(army,enemies){
 if(released||mustering||timed5||!chosen||breached||holding||!army.length)return;
 const normal=W.length?W[12]*1000:posture===1?350000:810000;
 const start=gameTime>=1068000?1080000:normal;
 const minimum=gameTime>=1068000?40:W.length?W[13]:posture===1?78:112;
 if(gameTime<start-12000||gameTime>=start||army.length<minimum-6)return;
 const near=enemies.filter(e=>e.type===DROID&&depth(e)<40).length;
 timed5=true;
 const now=choose5("timing",start===1080000?"late":"formed");
 mark5("timing",army.length);
 debug("LAUNCH5 "+gameTime+" "+now+" "+army.length);
 if(now)released=true;
}

// Keep the moving column committed until its main body has engaged.
// Use scalar observations only. Never store game objects across callbacks.
let regroupSince=0,frontPhase="forming",breakSince=0,arrived=false;
let columnPeak=0,stagedPeak=0,lastGrowth=0,launchAt=0,stableAt=0;
let exchanges=[];
function beginColumn(size){
 frontPhase="deploy";arrived=false;breakSince=0;columnPeak=size;
 launchAt=gameTime;exchanges=[];regroupSince=0;stableAt=0;
 debug("DEPLOY "+gameTime+" "+size);
}
function rotateLine(ground,enemies,repair,inside){
 const combat=ground.filter(d=>d.canHitGround);
 const active=combat.filter(d=>d.order!==DORDER_RTR||d.health>=96);
 const enemy=enemies.filter(e=>e.type===DROID);
 const gap=d=>(d.y-wallY)*uy;
 const beyond=active.filter(d=>gap(d)>4);
 const committed=active.reduce((n,d)=>n+.45+.0055*d.health,0);
 const homeReady=active.filter(d=>d.health>=65&&gap(d)<4).length;
 const field=beyond.length;
 const advancing=released&&!regroupSince;
 if(advancing){
  if(frontPhase==="forming")beginColumn(active.length);
  columnPeak=Math.max(columnPeak,active.length);
  exchanges.push({t:gameTime,k:killed,l:losses});
  while(exchanges.length>1&&exchanges[1].t<=gameTime-18000)exchanges.shift();
  const casualties=losses-exchanges[0].l,success=killed-exchanges[0].k;
  if(!arrived&&field>=active.length*.55&&field>=8){
   arrived=true;frontPhase="march";
  }
  const contact=arrived&&enemy.length>0&&(casualties>0||success>0||
    enemy.some(e=>gap(e)>0&&beyond.some(d=>(d.x-e.x)**2+(d.y-e.y)**2<=100)));
  if(contact)frontPhase="engaged";
  const losing=casualties>=5&&casualties>success*1.4+2;
  const depleted=active.length<columnPeak*.48;
  const broken=beyond.filter(d=>d.health<55).length>=Math.max(8,field*.55);
  const overrun=enemy.length>committed*1.35;
  const failing=frontPhase==="engaged"&&losing&&(depleted||overrun||broken);
  if(!failing)breakSince=0;
  else if(!breakSince)breakSince=gameTime;
  // Base interception has priority. Do not recall everyone for a stray scout.
  if((breakSince&&gameTime-breakSince>=6000)||(inside&&enemy.filter(e=>gap(e)<-3).length>=8&&field>10)){
   frontPhase="rally";regroupSince=gameTime;search=false;stableAt=0;
   lastGrowth=gameTime;stagedPeak=homeReady;
   debug("FALLBACK "+[gameTime,active.length,field,enemy.length,casualties,success].join(" "));
  }
 }
 if(regroupSince){
  if(homeReady>stagedPeak+2){lastGrowth=gameTime;stagedPeak=homeReady;}
  const stalled=gameTime-lastGrowth>25000||gameTime-regroupSince>=75000;
  const factories=built(FACTORY).length+built(CYBORG_FACTORY).length;
  const reachable=Math.max(1,Math.floor(combat.length*(stalled ? .50 : .77)));
  const desired=Math.min(reachable,Math.max(22,Math.ceil(enemy.length*.85)+factories*3));
  const safe=!inside&&homeReady>=desired&&active.length>=Math.min(22,combat.length);
  if(!safe)stableAt=0;
  else if(!stableAt)stableAt=gameTime;
  const escape=!inside&&gameTime-regroupSince>=90000&&active.length>0;
  if((stableAt&&gameTime-stableAt>=4000&&gameTime-regroupSince>=11000)||escape){
   debug("COUNTER "+[gameTime,homeReady,desired,gameTime-regroupSince,+escape].join(" "));
   beginColumn(active.length);
  }
 }
 const send={};
 if(!repair)return send;
 const pushing=released&&!regroupSince;
 const away=combat.length-active.length;
 const early=choose5("retreat",pushing?"push":"home");
 // Short trips during home defence, a single service queue on attack.
 const priority=d=>inside?35:regroupSince?79:!pushing?67:
    gap(d)>4?(early?34:29):53;
 const injured=active.filter(d=>d.health<priority(d)).sort((a,b)=>a.health-b.health||a.id-b.id);
 const capacity=regroupSince?repair*4:pushing?repair:repair*3;
 const available=Math.min(capacity-away,active.length-Math.ceil(combat.length*(pushing ? .88 : .60)));
 if(available>0&&injured.length){
  mark5("retreat",Math.min(available,injured.length));
  for(const d of injured.slice(0,available))send[d.id]=true;
 }
 return send;
}

function shelter(army,enemies){
 for(const d of army){
  const offset=(d.y-wallY)*uy;
  const rank={x:5+Math.floor(d.id/2)%27,y:wallY-Math.sign(uy)*(2+d.id%5)};
  const near=nearest(enemies,d);
  if(offset<=1&&near&&distance(d,near)<=Stats.Weapon[d.weapons[0].fullname].MaxRange/128){
   orderDroidObj(d,DORDER_ATTACK,near);continue;
  }
  if(offset>3)move(d,{x:d.x<18?7:29,y:wallY-3*Math.sign(uy)});
  else if(distance(d,rank)>3)move(d,rank);
 }
}


// Observe the opening and re-evaluate when ranged reinforcements appear.
let missiles=false, mixed=false, seenFire=false, ranged=false;
function assessLine(enemies){
 if(missiles)return;
 for(const e of enemies){
  if(e.type!==DROID)continue;
  const id=e.weapons[0].id;
  if(/Flam|Thermite/.test(id))seenFire=true;
  if(!missiles&&/^Rocket/.test(id)&&seenFire){missiles=true;debug("BARRAGE "+gameTime);}
  if(/^(Rocket|Cannon|MG2Mk1)/.test(id))ranged=true;
 }
 if(!mixed&&seenFire&&ranged){mixed=true;debug("MIXED "+gameTime);}
}
// Mixed assault backed by direct fire. Prioritise armour and cannon penetration.
const armourTech=["R-Vehicle-Metals02","R-Struc-Research-Upgrade03","R-Vehicle-Body11","R-Wpn-Cannon4AMk1","R-Struc-Research-Upgrade04","R-Vehicle-Metals03","R-Wpn-Cannon-Damage04","R-Sys-Sensor-Upgrade01","R-Wpn-Cannon-ROF01","R-Struc-Research-Upgrade05","R-Wpn-Cannon5","R-Wpn-Cannon-Accuracy02","R-Struc-Factory-Upgrade04","R-Vehicle-Metals04","R-Wpn-Cannon-Damage05","R-Struc-Research-Upgrade06","R-Wpn-Cannon6TwinAslt","R-Wpn-Cannon-ROF02","R-Vehicle-Metals05","R-Wpn-Cannon-Damage06","R-Wpn-Cannon-ROF03"];
const supportTech=["R-Wpn-Mortar01Lt","R-Wpn-Mortar3","R-Wpn-Mortar-Damage03","R-Wpn-Mortar-ROF02","R-Wpn-Mortar-Acc02","R-Wpn-Mortar-Damage05","R-Wpn-Mortar-ROF03"];
const indirect=d=>guns(d)&&/^Mortar|Grenade/.test(d.weapons[0].id);
function battery(army,enemies,foes){
 const support=army.filter(indirect);
 if(!support.length)return;
 const tanks=army.filter(d=>!indirect(d)).sort((a,b)=>depth(b)-depth(a));
 const front=tanks.length?depth(tanks[Math.floor(tanks.length*.25)]):0;
 const wall=Math.abs(wallY-home.y);
 const line=released&&!regroupSince?Math.max(wall-5,front-6):wall-5;
 if(gameTime%15000<500)debug("BAT "+[gameTime,support.length,support.filter(d=>gameTime-d.weapons[0].lastFired<5000).length,support.filter(d=>d.weapons[0].id==="Mortar3ROTARYMk1").length,spare()].join(" "));
 const targets=enemies.length?enemies:foes;
 const load={};
 for(const d of support){
  const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  let best=null,score=1e6;
  for(const e of targets){
   const r=distance(d,e);
   if(r>range-.2||r<3)continue;
   const value=r*.35+e.health*.03+(load[e.id]||0)*.65+(e.type===STRUCTURE?6:0);
   if(value<score){score=value;best=e;}
  }
  if(best){load[best.id]=(load[best.id]||0)+1;orderDroidObj(d,DORDER_ATTACK,best);continue;}
  const p=tile(line-d.id%3,d.id%21-10);
  if(distance(d,p)>2)move(d,p);
 }
}

function fight(){
 const unitsHere=enumDroid(me),roster=unitsHere.filter(d=>!d.isVTOL&&!plasmaUnit(d));
 const contacts=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true);
 const planes=contacts.filter(e=>e.type===DROID&&e.isVTOL);
 const foes=contacts.filter(e=>e.type===STRUCTURE||(e.type===DROID&&!e.isVTOL));
 if(planes.length){lastAir=gameTime;airCount=planes.length}
 watchCamp(unitsHere,contacts);
 if(siege)brandActive=false;else chooseCannon(foes);
 if(rocketOverride&&!siege){sample5(roster.filter(guns),foes.filter(guns));columnRox.fight();return}
 if(siege){fightCamp(unitsHere,foes);return}
 if(probe){const i=roster.findIndex(d=>d.id===probe);if(i>=0)roster.splice(i,1)}
 if(!phase&&launched&&gameTime-launched>=45000)phase=1;
 airPlan(unitsHere,foes);
 if(phase){fallbackLine(unitsHere.filter(d=>d.id!==probe),foes);return}
 plasmaFight(unitsHere.filter(plasmaUnit),foes);
 const enemies=foes.filter(e=>guns(e));
 const inside=enemies.some(e=>e.type===DROID&&(e.y-wallY)*uy < -3);
 if(inside!==breached)debug("RBBASE "+gameTime+" "+inside);
 breached=inside;
 assessLine(enemies);
 decide(roster.filter(guns),enemies,planes);
 if(duel()){
  brandAdvance(roster,foes);
  return;
 }
 const repair=built(repairBay).length;
 const rush=enemies.some(x=>depth(x)<17);
 const eligible=d=>guns(d)&&!d.isVTOL&&d.order!==DORDER_RECYCLE;
 const ground=roster.filter(eligible);
 sample5(ground,enemies);
 const send=rotateLine(ground,enemies,repair,inside);
 const next={},watch={};
 const all=roster.filter(d=>{
  if(!repair||!guns(d)||d.isVTOL||d.order===DORDER_RECYCLE)return true;
  const prev=returning[d.id];
  if(prev&&d.health>=96){
   debug("FIXED "+gameTime+" "+d.id+" "+prev+" "+d.health);
   watch[d.id]=gameTime;
  }else if(d.order===DORDER_RTR&&d.health<96){
   next[d.id]=prev||d.health;return false;
  }else if(send[d.id]&&orderDroid(d,DORDER_RTR)){
   if(selected5.retreat&&selected5.retreat.act&&d.health>=(rush?20:34))debug("REPAIR5 "+gameTime+" "+d.id);
   next[d.id]=prev||d.health;return false;
  }
  if(fixed[d.id]){
   if(d.weapons[0].lastFired>fixed[d.id])debug("REFIRE "+gameTime+" "+d.id);
   else watch[d.id]=fixed[d.id];
  }
  return true;
 });
 returning=next;fixed=watch;
 recon(all,foes,planes);
 if(mixed){
  if(missiles)battery(all,enemies,foes);
  // Hold a reserve through the first waves. Avoid waiting for a full column
  // forever if attrition or a damaged economy caps the field army.
  const formed=missiles ? ground.length>=105&&gameTime>400000 :
                         ground.length>=100&&gameTime>900000;
  const openingToPush=gameTime>1800000&&enemies.length<ground.length*.5;
  if(!released&&!inside&&(formed||openingToPush||gameTime>2100000)){
   released=true;debug("COUNTERPUSH "+gameTime);
  }
 }
 const army=all.filter(d=>!indirect(d)&&guns(d)&&d.canHitGround&&!scouts.includes(d.id)&&d.order!==DORDER_RECYCLE);
 const line=army.filter(d=>d.droidType===DROID_WEAPON);
 const aa=all.filter(isFlak);
 cover(aa,planes,line);
 perceive(army,enemies);
 // Keep the line out of range of enemies firing at the wall.
 // The existing breach response takes over as soon as they get inside.
 if(mixed&&!missiles&&!released&&!inside){
  for(const d of army){
   const e=nearest(enemies,d);
   if(d.weapons[0].id==="Cannon1Mk1"&&componentAvailable("Cannon4AUTOMk1")&&ground.length>80&&(!e||distance(d,e)>11)&&d.id%8===Math.floor(gameTime/4500)%8){orderDroid(d,DORDER_RECYCLE);continue;}
   const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
   if(e&&distance(d,e)<range){
    const weak=enemies.filter(t=>distance(d,t)<range-.25).sort((a,b)=>a.health-b.health)[0];
    orderDroidObj(d,DORDER_ATTACK,weak||e);continue;
   }
   const p=tile(Math.abs(wallY-home.y)-11-d.id%3,d.id%23-11);
   if(distance(d,p)>2)move(d,p);
  }
  return;
 }
 if(intercept(all.filter(d=>!indirect(d)&&guns(d)&&d.canHitGround&&!d.isVTOL&&d.order!==DORDER_RECYCLE),enemies))return;
 launch5(army,enemies);
 if(regroupSince){shelter(army,enemies);return;}
 if(!released&&W.length&&gameTime>W[12]*1000&&army.length>=W[13]){
  released=true;debug("POLICY_ADVANCE "+gameTime);
 }
 if(!W.length&&!released&&chosen&&posture!==0&&army.length>=(posture===1?78:112)&&gameTime>(posture===1?350000:810000)){
  released=true;debug("ADVANCE "+gameTime);
 }
 if((!W.length||W[14]>0)&&!released&&!(posture===1&&thermalSeen))counterRaid(army,enemies,foes);
 if(!army.length)return;
 if((!W.length||W[15]>0)&&!released&&!(chosen&&posture===1)&&gameTime<1080000&&assignGuard(army,enemies))return;
 if(!W.length&&quiet()&&(campSeen||scouted)&&army.length>=75&&(aa.length>=5||gameTime>550000))released=true;
 const best=weapons().find(w=>componentAvailable(w));
 // Convert the reserve at factory throughput, oldest cannon first.
 const old=line.filter(d=>!scouts.includes(d.id)&&d.weapons[0].id==="Cannon1Mk1"&& !enemies.some(e=>distance(e,d)<10));
 const pending=all.filter(d=>d.order===DORDER_RECYCLE).length;
 if(best!=="Cannon1Mk1"&&!released&&gameTime>=nextRotate&&all.length-pending>=122&&spare()>500&&old.length){
  for(const d of old.slice(0,5))orderDroid(d,DORDER_RECYCLE);
  nextRotate=gameTime+8500;return;
 }
 const good=line.filter(d=>d.weapons[0].id!=="Cannon1Mk1");
 const heavy=army.filter(d=>d.droidType===DROID_CYBORG&&d.body==="CyborgHeavyBody").length;
 // Form a strike group around upgraded Cobra half-tracks. Attack as a wave, not in single file.
 const readyGun=good.filter(d=>d.health>70&&d.propulsion==="HalfTrack").length;
 if(!released&&((!W.length&&readyGun>=80 && army.length>=106) || (!W.length&&readyGun>=65 && heavy>=15) ||
    gameTime>1080000 || (enemies.some(e=>depth(e)<16)&&good.length>68))){
  released=true;
  debug("RBOT PUSH "+me+" "+gameTime+" "+readyGun+" "+heavy);
 }
 const sorted=army.filter(d=>d.order!==DORDER_RTR).sort((a,b)=>depth(b)-depth(a));
 if(!sorted.length)return;
 const tip=depth(sorted[Math.floor(sorted.length*.15)]);
 const bulk=depth(sorted[Math.floor(sorted.length*.40)]);
 const attack=released?Math.min(Math.max(36,tip+10),Math.max(36,bulk+14),span+3):Math.abs(wallY-home.y)-6;
 if(tip>span-10)search=true;
 // Keep the unengaged wing advancing rather than bunching at the closest contact.
 const lead=Math.min(span+3, Math.max(40,tip+10));
 const buildings=foes.filter(e=>e.type===STRUCTURE);
 if(released)motionStep(sorted,enemies);
 for(const d of army){
  const lane=(Math.floor(d.id/2)%15-7)*(W.length?W[16]:[1.45,.85,1.8][posture]);
  const borg=d.droidType===DROID_CYBORG;
  const aircraft=d.canHitAir?nearest(planes,d):null;
  if(aircraft&&distance(d,aircraft)<10){orderDroidObj(d,DORDER_ATTACK,aircraft);continue;}
  const near=nearest(enemies,d);
  const gap=near?distance(near,d):1000;
  const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  const structure=nearest(buildings,d);
  if(structure&&gap>range&&distance(d,structure)<range+1){orderDroidObj(d,DORDER_ATTACK,structure);continue;}
  if(search&&foes.length===0){
   const i=Math.floor(gameTime/14000)+d.id;
   const p=tile(span-((i%6)*6),(i%5-2)*5);
   if(droidCanReach(d,p.x,p.y))orderDroidLoc(d,DORDER_SCOUT,p.x,p.y);
   continue;
  }
  // Route a small group via the weaker shoulder while the centre engages.
  if(released&&Math.floor(d.id/2)%6===0&&d.health>=70&&depth(d)<span-24&&gap>range&&motionBands.length===2){
   const weak=motionBands[0]===motionBands[1]?(across(d)<0?-1:1):motionBands[0]<motionBands[1]?-1:1;
   const alternate=choose5("flank","advance");
   const gate=weak*Math.sign(uy)<0?29:7;
   const target=(d.y-wallY)*uy<3?{x:gate,y:wallY+Math.sign(uy)*5}:tile(depth(d)+7,weak*11);
   if(droidCanReach(d,target.x,target.y)){
    mark5("flank",1);
    if(alternate&&orderDroidLoc(d,DORDER_MOVE,target.x,target.y)){
     if(used5.flank===1)debug("FLANK5 "+[gameTime,d.id,target.x,target.y].join(" "));
     continue;
    }
   }
  }
  if(released&&motionOrder(d,near,gap,range,lane))continue;
  if(localOrder(d,near,gap,range,lane,enemies,army,buildings))continue;
  if(!W.length&&near&&fallback(d,gap,range,near,lane))continue;
  if(!W.length&&posture!==0&&near&&gap<=range-.3){orderDroidObj(d,DORDER_ATTACK,near);continue;}
  if(!chosen&&!released&&!rush&&depth(d)>12&&gap<range-2){
   move(d,tile(depth(d)-5,across(d)*.85+lane*.15));continue;
  }
  
  if(released&&(d.y-wallY)*uy<2&&gap>5){
   const gate=d.x<18?7:29;
   move(d,{x:gate+(d.id%3)-1,y:wallY+Math.sign(uy)*5});continue;
  }
  if(posture!==1&&released&&near&&gap<14&&gap>6){
   const pos=tile(depth(near)+(borg?4:2),lane*.55+across(near)*.45);
   move(d,pos);continue;
  }
  const pos=tile((released&&gap>16?lead:attack)+(borg?4:0),lane);
  if(released&&posture===1&&near&&gap<16&&gap>=range){
   move(d,tile(depth(near)-range+2,across(near)*.7+lane*.3));continue;
  }
  if(near&&gap<range+4&&depth(near)<depth(d)-2){orderDroidObj(d,DORDER_ATTACK,near);continue;}
  if(search&&foes.length&&gap>range+3){move(d,nearest(foes,d));continue;}
  move(d,pos);
 }
}
debug("LIMITS "+[castle,station,airPlant,pad].map(k=>getStructureLimit(k,me)).join(" ")+" "+getDroidLimit(me));
setTimer("produce",800);
setTimer("maintain",1600);
setTimer("fight",500);


// Banter uses observations only. Do not call the game's random number generator.
const rbPhrases={"start": [["00", "Good luck, @. I've been practising while you were asleep."], ["01", "Let's keep this civil until the cannons arrive."], ["02", "Ah, @. My processors were getting bored."], ["03", "I've read the manual. Apparently we're meant to share the oil."], ["04", "Morning, @. Or evening. No windows in here."], ["05", "I've brought a plan. Let's see how long it lasts."], ["06", "Good luck, @. The trucks have been briefed. Twice."], ["07", "You take that end. I'll try to stay at mine."], ["08", "@, shall we settle this with a sensible number of tanks?"], ["09", "All systems ready. Confidence slightly ahead of schedule."], ["0a", "@, I've put the kettle on. We may be here a while."], ["0b", "First one to lose a truck buys the tea."]], "return": [["0c", "Back already, @? Your usual starting position?"], ["0d", "We really must stop meeting like this, @."], ["0e", "I've kept your end of the map warm."], ["0f", "Ah, a familiar face on the radar."], ["10", "Good to see you again, @. Same rules, new dents."], ["11", "I know that callsign. There goes my quiet evening."], ["12", "@, the repair crews remember you."], ["13", "Another round? I'll fetch the good cannons."], ["14", "I thought I recognised that engine noise."], ["15", "Welcome back, @. I see diplomacy failed again."], ["16", "The usual, @? Two bases and a disagreement over oil?"], ["17", "You've got a reserved parking spot by the gate."]], "afterLoss": [["18", "@, I've been looking forward to this rematch."], ["19", "Last time was yours, @. I've had a word with the trucks."], ["1a", "I've reviewed our last game. Some of it through my fingers."], ["1b", "I owe you a better fight, @."], ["1c", "The engineers have asked me to mention last time only briefly."], ["1d", "I remember you, @. So does the insurance company."], ["1e", "Last time I underestimated you. Very economical lesson. For you."], ["1f", "Round two for me. Hopefully fewer spare parts this time."], ["20", "@, I've come back for my half of the map."], ["21", "Welcome back. That last one still stings a bit."], ["22", "The last debrief was mostly awkward silence."], ["23", "@, my plan this time includes a second page."]], "afterWin": [["24", "Back for the return leg, @? Good luck."], ["25", "@, I'm guessing you've brought a new plan."], ["26", "Last game went my way. The trucks are getting cocky."], ["27", "Another round, @? I won't get comfortable."], ["28", "I liked the last result. I suspect you've filed an appeal."], ["29", "Let me guess. You've spotted something in the replay."], ["2a", "@, you look like someone with a score to settle."], ["2b", "I won the last one. That's usually when I get careless."], ["2c", "Welcome back. Fresh map, clean slate."], ["2d", "@, shall we see if that was beginner's luck on my part?"], ["2e", "My last victory speech was cut short by a software update."], ["2f", "I've been told to expect a rather determined visitor."]], "contact": [["30", "That's a lot of tanks for a friendly visit."], ["31", "@, I wasn't expecting guests."], ["32", "The gate's for deliveries. What have you brought?"], ["33", "Someone's set off the doorbell again."], ["34", "@, you could have called ahead."], ["35", "My radar just got considerably more interesting."], ["36", "I see you've brought the whole office."], ["37", "@, is that a convoy or a queue?"], ["38", "I'll tell the gatehouse you're here."], ["39", "That's quite an entrance, @."], ["3a", "Our visitor parking is rather limited."], ["3b", "I'm starting to think this isn't a social call."]], "breach": [["3c", "Right. Who designed that wall?"], ["3d", "@, there's a perfectly good gate."], ["3e", "I'll be having words with my engineers."], ["3f", "Clever, @. I was rather fond of that perimeter."], ["40", "That's one way to get planning permission."], ["41", "Ah. I see the flaw in my floor plan."], ["42", "@, you found the tradesman's entrance."], ["43", "Please wipe your tracks on the way in."], ["44", "New item for the budget. A second wall."], ["45", "My security team has gone suspiciously quiet."], ["46", "@, that gap looked smaller on the drawing."], ["47", "Well played. I appear to have an open-plan base."]], "advance": [["48", "My turn, @."], ["49", "I've sent a small delegation. They're armed."], ["4a", "Right then. Let's see the other end of this road."], ["4b", "@, expect a delivery. No signature required."], ["4c", "The lads wanted a change of scenery."], ["4d", "I've decided to take the scenic route. With cannons."], ["4e", "@, I hope you've left room for visitors."], ["4f", "My tanks have voted to take this discussion outside."], ["50", "Right. Enough polishing the armour."], ["51", "The gate's open. That's my cue."], ["52", "@, I believe it's my round."], ["53", "I've sent the negotiating team. They do tend to be loud."]], "base": [["54", "Lovely place you've got here, @."], ["55", "I see what you've done with the place."], ["56", "@, your front door was open."], ["57", "Is there somewhere I can park a division?"], ["58", "I thought the journey would be longer."], ["59", "@, which way to reception?"], ["5a", "Your postcode was surprisingly easy to find."], ["5b", "I'm here for the guided tour."], ["5c", "Excuse the tracks on the driveway."], ["5d", "I seem to have arrived without an appointment."], ["5e", "@, nice view from this end."], ["5f", "I take it this is the visitors' entrance."]], "withdraw": [["60", "Was it something I said?"], ["61", "@, did you leave the research lab on?"], ["62", "Good call. I'd want those tanks back too."], ["63", "I'll give your repair crews a moment."], ["64", "That's a tidy withdrawal, @."], ["65", "Leaving already? The kettle's just boiled."], ["66", "@, I suppose we'll call that a reconnaissance trip."], ["67", "I'll keep the gate closed in case you change your mind."], ["68", "Fair enough. I'd be checking the paintwork too."], ["69", "@, your reverse gears seem to be in excellent order."], ["6a", "I suspect I'll be seeing those tanks again."], ["6b", "That's my kind of retreat. Preferably with the tanks intact."]], "air": [["6c", "Ah, an air show. How thoughtful."], ["6d", "Taking the scenic route, @?"], ["6e", "I knew I should have looked up."], ["6f", "@, have you filed a flight plan?"], ["70", "That'll be the rooftop parking, then."], ["71", "Who authorised a flypast?"], ["72", "I see the ground floor wasn't to your liking."], ["73", "@, a little warning before take-off would be lovely."], ["74", "My radar's just grown a second storey."], ["75", "I had a feeling the sky was too quiet."], ["76", "@, the runway's at your end."], ["77", "I didn't realise we'd booked the Red Arrows."]], "losses": [["78", "That was a surprisingly expensive decision."], ["79", "Somewhere, a programmer is very disappointed."], ["7a", "@, I'll admit it. That hurt."], ["7b", "I may have been a touch optimistic there."], ["7c", "That manoeuvre looked much better in the simulation."], ["7d", "@, nicely done. I'd like those tanks back."], ["7e", "The budget meeting is going to be difficult."], ["7f", "I seem to have misplaced a sizeable part of my army."], ["80", "Right. Let's quietly retire that particular idea."], ["81", "I owe the repair crews an apology."], ["82", "Well played, @. My calculator needs a minute."], ["83", "Apparently that was the wrong button."]], "factory": [["84", "I was using that."], ["85", "That was still under warranty."], ["86", "Well, there goes the production schedule."], ["87", "@, that factory was nearly paid off."], ["88", "The night shift will be delighted."], ["89", "I'll put that down as an unscheduled closure."], ["8a", "@, I only just had that roof done."], ["8b", "Production is down. Ventilation is up."], ["8c", "That's one less factory to micromanage."], ["8d", "I wonder if the receipt is still in the office."], ["8e", "Right. Where did I put the spare factory?"], ["8f", "That building had a perfectly good door, @."]], "quiet": [["90", "Shall we put the kettle on?"], ["91", "At this rate we'll both reach Warzone 2200."], ["92", "I'm a machine, @. I've got all day."], ["93", "I've started naming the trucks."], ["94", "@, is it my move or yours?"], ["95", "I think the oil derricks are getting bored."], ["96", "We've had time for a full committee meeting."], ["97", "My tanks are starting to put down roots."], ["98", "@, shall we call this a very heavily armed tea break?"], ["99", "Even the radar's started humming to itself."], ["9a", "At least the scenery is familiar."], ["9b", "I've just counted the floor tiles. Twice."]]};
const rbPrevious="RBCHATMEM";
const rbChat={last:0,n:0,used:{},names:0,prev:[],factory:0,level:0,combat:0,seed:Number("RBCHATSEED")||1};
function rbLine(kind){
 const c=rbChat;
 if(c.n>=4||c.used[kind]||c.n&&gameTime-c.last<180000)return;
 const seen=rbPrevious.slice(1).match(/../g)||[];
 const pool=rbPhrases[kind];
 const label=String(playerData[1-me].name||"").replace(/[\x00-\x1f\x7f-\x9f\u200b-\u200f\u2028-\u202e\u2066-\u2069<>]/g,"").trim();
 const name=Array.from(label).slice(0,24).join("")||"Commander";
 const rank=p=>seen.lastIndexOf(p[0]);
 let options=pool.filter(p=>!c.names||!p[1].includes("@"));
 const best=Math.min(...options.map(rank));
 options=options.filter(p=>rank(p)===best);
 c.seed=(Math.imul(c.seed,1664525)+1013904223)>>>0;
 const pick=options[Math.floor(c.seed/4294967296*options.length)];
 const text=pick[1].replace(/@/g,()=>name);
 if(chat(ALL_PLAYERS,text)!==false){
  c.last=gameTime;c.n++;c.used[kind]=true;
  if(pick[1].includes("@"))c.names++;
  debug("RBSAID "+pick[0]);
 }
}
function battleChat(){
 if(!isMultiplayer||maxPlayers!==2||!playerData[1-me]||!playerData[1-me].isHuman||gameTime<5000)return;
 const c=rbChat;
 if(c.n>=4)return;
 if(!c.n&&gameTime<30000){
  c.factory=built(FACTORY).length+built(CYBORG_FACTORY).length;
  rbLine(({W:"afterWin",L:"afterLoss",R:"return"})[rbPrevious[0]]||"start");return;
 }
 const units=enumDroid(me).filter(guns);
 const foes=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true).filter(d=>d.type===DROID&&guns(d));
 const ground=foes.filter(d=>!d.isVTOL);
 const near=ground.filter(d=>Math.abs(d.y-wallY)<7);
 const plant=built(FACTORY).length+built(CYBORG_FACTORY).length;
 const lostFactory=plant<c.factory;c.factory=plant;
 const total=killed+losses;
 if(total!==c.level){c.level=total;c.combat=gameTime;}
 c.prev.push({t:gameTime,l:losses,ids:near.map(d=>d.id)});
 if(c.prev.length>7)c.prev.shift();
 const past=c.prev[0];
 const retreat=ground.filter(d=>past.ids.includes(d.id)&&(d.y-wallY)*uy>10).length>=5;
 if(c.last&&gameTime-c.last<180000)return;
 const can=k=>!c.used[k];
 const pressure=ground.length>=8&&killed<losses*2+30;
 if(lostFactory&&can("factory"))rbLine("factory");
 else if(losses-past.l>=9&&can("losses"))rbLine("losses");
 else if(ground.some(d=>depth(d)<15)&&can("breach"))rbLine("breach");
 else if(foes.some(d=>d.isVTOL)&&can("air"))rbLine("air");
 else if(pressure&&retreat&&can("withdraw"))rbLine("withdraw");
 else if(pressure&&units.some(d=>distance(d,goal)<16)&&can("base"))rbLine("base");
 else if(!released&&near.length>=4&&can("contact"))rbLine("contact");
 else if(released&&units.filter(d=>(d.y-wallY)*uy>3).length>=12&&can("advance")&&Math.max(...units.map(depth))<span-16&&killed<losses*2+30)rbLine("advance");
 else if(gameTime>720000&&gameTime-c.combat>180000&&units.length>30&&can("quiet"))rbLine("quiet");
}
setTimer("battleChat",2500);
// Isolated movement policy. No orders for workers, scouts, repairs or production.
const motionPolicy={"train": false, "offset": 0, "guided": true, "table": [4, 0, 0, 0, 0, 0]};
let motionEpoch=0,motionSeen={},motionBands={},motionCount={},motionState=null;
function motionDeath(o){
 if(!motionState)return;
 const side=motionSeen[o.id];
 if(side===undefined)return;
 const wing=motionState[side];
 if(o.player===me)wing.lost++;
 else if(o.player===1-me)wing.kills++;
 delete motionSeen[o.id];
}
function motionStep(units,targets){
 if(gameTime<motionEpoch)return;
 const groups=[[],[]],foes=[[],[]];
 const side=d=>across(d)<0?0:1;
 for(const d of units)if(depth(d)>12)groups[side(d)].push(d);
 for(const e of targets)if(e.type===DROID)foes[side(e)].push(e);
 const front=g=>g.length?depth(g.slice().sort((a,b)=>depth(b)-depth(a))[Math.floor(g.length*.30)]):0;
 const fronts=groups.map(front);
 if(motionState)for(let i=0;i<2;i++){
  const w=motionState[i];
  if(w.key!==null)debug("MOUT "+[gameTime,w.key,w.act,w.size,w.kills,w.lost,Math.round(fronts[i]-w.front),w.orders].join(" "));
 }
 motionEpoch=gameTime+12000;
 motionSeen={};
 motionState=groups.map((g,i)=>{
  const f=fronts[i],line=g.filter(d=>depth(d)>=f-9);
  const close=targets.filter(e=>e.type===DROID&&Math.abs(depth(e)-f)<15&&across(e)*(i?1:-1)>-4);
  for(const d of g)motionSeen[d.id]=i;
  for(const e of foes[i])motionSeen[e.id]=i;
  let key=null,act=0;
  if(line.length>=4&&close.length&&f>18&&f<span-4){
   const strength=line.length/close.length;
   key=(strength<.72?0:strength>1.35?2:1)+(f>fronts[1-i]+8?3:0);
   const prior=motionPolicy.table[key]||0;
   act=prior;
   if(motionPolicy.train){
    // Balanced exploration, followed by exploitation of observed outcomes.
    const n=motionCount[key]||0;
    motionCount[key]=n+1;
    act=(n+motionPolicy.offset+key)%5;
    if(motionPolicy.guided&&n%3===0)act=prior;
   }
  }
  return {key,act,size:line.length,kills:0,lost:0,front:f,orders:0};
 });
 // Choose the less defended lane using visible contacts only.
 motionBands=foes.map(g=>g.length);
}
function motionOrder(d,near,gap,range,lane){
 if(!motionState||!near||gap>15||d.order===DORDER_RTR||depth(d)<18||(d.y-wallY)*uy<2)return false;
 const i=across(d)<0?0:1,w=motionState[i];
 if(!w.act||depth(d)<w.front-10)return false;
 const y=depth(d),x=across(d),sign=i?1:-1;
 let point=null;
 const fired=d.weapons[0].lastFired>0&&gameTime-d.weapons[0].lastFired<1100;
 if(w.act===1){ // hold effective range, concentrate fire
  if(gap<=range-.25){
   if(orderDroidObj(d,DORDER_ATTACK,near)){w.orders++;return true;}
   return false;
  }
  point=tile(depth(near)-range+1,x*.75+across(near)*.25);
 }else if(w.act===2){ // fire, fall back, re-engage
  if(gap<range-.5&&(fired||d.health<45))point=tile(y-3,x*.8+lane*.2);
  else if(gap<=range&&orderDroidObj(d,DORDER_ATTACK,near)){w.orders++;return true;}
 }else if(w.act===3){ // widen the stronger wing and reinforce the exposed lane
  if(gap<=range-.5)return false;
  const cross=motionBands[i]>motionBands[1-i]*1.5+3&&y<w.front;
  point=tile(y+5,cross?-sign*3:sign*(9+d.id%4));
 }else if(w.act===4){ // rotate damaged leaders and let healthy tanks close up
  if(d.health<48&&y>=w.front-2)point=tile(w.front-6,x*.75+lane*.25);
  else if(d.health>70&&gap>range-.5)point=tile(Math.min(y+6,w.front+4),x*.7+across(near)*.3);
 }
 if(point&&distance(d,point)>1.5&&droidCanReach(d,point.x,point.y)&&orderDroidLoc(d,DORDER_MOVE,point.x,point.y)){
  w.orders++;return true;
 }
 return false;
}


// A fortified line must persist in contact. Remember static emplacements
// briefly across fog, forget mobile AA quickly and remove observed deaths.
const sightings=new Map();
let siege=false,aaLock=false,firstLine=0,probeDue=215000,probe=0,probeLane=0,probeUntil=0;
let aircraftLosses=[],pushCamp=false,replaceAt=0;
function watchCamp(units,contacts){
 for(const e of contacts){
  const fixed=e.type===STRUCTURE;
  const aa=e.canHitAir&&!e.canHitGround;
  if(aa||fixed&&e.stattype===DEFENSE&&e.canHitGround)
   sightings.set(e.id,{aa,fixed,x:e.x,y:e.y,at:gameTime});
 }
 let aa=0,line=0;
 for(const [id,s] of sightings){
  if(gameTime-s.at>(s.fixed?75000:12000)){sightings.delete(id);continue}
  if(s.aa)aa++;
  else if(depth(s)>span*(cannonChoice ? .5 : .34))line++;
 }
 aircraftLosses=aircraftLosses.filter(t=>gameTime-t<9000);
 if(line<6)firstLine=0;else if(!firstLine)firstLine=gameTime;
 const heavy=failedFlights>=2||aa>=5||aircraftLosses.length>=6;
 if(heavy&&!aaLock){
  aaLock=true;
  debug("AA_LOCK "+[gameTime,aa,aircraftLosses.length,phase,built(FACTORY).length]);
 }
 if(!siege&&(heavy||firstLine&&gameTime-firstLine>=12000)){
  siege=true;phase=0;probe=0;
  for(const d of units){
   if(d.order===DORDER_DEMOLISH)orderDroid(d,DORDER_STOP);
   if(d.isVTOL)orderDroid(d,DORDER_RTB);
  }
  debug("SIEGE "+[gameTime,line,aa,aircraftLosses.length]);
 }
 if(siege)return;
 if(gameTime>=probeDue&&gameTime-lastPressure>80000){
  const d=units.find(d=>!d.isVTOL&&guns(d)&&d.canHitGround&&d.health>80&&!plasmaUnit(d)&&!indirect(d));
  if(d){
   probe=d.id;probeUntil=gameTime+43000;probeDue=gameTime+52000;
   const p=tile(span*.81,[-7,7,0][probeLane++%3]);
   move(d,p);
  }
 }
 if(gameTime>probeUntil)probe=0;
}
const siegeTech=["R-Wpn-Mortar01Lt","R-Wpn-Mortar3","R-Struc-Research-Upgrade03","R-Wpn-Mortar-Damage03","R-Wpn-Mortar-ROF02","R-Wpn-Cannon4AMk1","R-Wpn-HowitzerMk1","R-Wpn-Mortar-Acc02","R-Vehicle-Metals03","R-Struc-Research-Upgrade05","R-Wpn-Mortar-Damage05","R-Wpn-Mortar-ROF03","R-Wpn-Howitzer03-Rot","R-Wpn-Howitzer-Damage03","R-Wpn-Howitzer-ROF03","R-Wpn-PlasmaCannon","R-Wpn-Cannon6TwinAslt"];
const shell=d=>guns(d)&&/^(Mortar|Howitzer|Cyb-Wpn-Grenade)/.test(d.weapons[0].id);
function groundBuild(units,funds){
 const plants=built(FACTORY);
 let workers=units.filter(d=>d.droidType===DROID_CONSTRUCT).length;
 if(workers<4&&gameTime>=nextTruck){
  const b=built(CYBORG_FACTORY).find(structureIdle);
  if(b&&componentAvailable("CyborgSpade")&&buildDroid(b,"Engineer","CyborgLightBody","CyborgLegs",0,0,"CyborgSpade"))nextTruck=gameTime+8000;
 }
 const gun=weapons().find(w=>componentAvailable(w));
 const artillery=["Howitzer03-Rot","Howitzer105Mk1","Mortar3ROTARYMk1","Mortar1Mk1"].find(w=>componentAvailable(w));
 let n=units.filter(shell).length;
 let total=units.filter(d=>guns(d)&&!d.isVTOL).length;
 if((units.length>=137||units.some(d=>d.isVTOL))&&gameTime>=replaceAt&&plants.length){
  const pool=units.filter(d=>d.order!==DORDER_RECYCLE&&(d.isVTOL||units.length>=137&&guns(d)&&(gun!=="Cannon1Mk1"&&d.weapons[0].id==="Cannon1Mk1"||artillery&&artillery.startsWith("Howitzer")&&indirect(d))));
  for(const d of pool.slice(0,4))orderDroid(d,DORDER_RECYCLE);
  replaceAt=gameTime+6000;
 }
 for(const f of plants.filter(structureIdle)){
  if(funds<125||!componentAvailable("HalfTrack")||!componentAvailable("Body5REC"))break;
  if(workers<3&&gameTime>=nextTruck&&buildDroid(f,"Builder","Body5REC","HalfTrack",0,0,"Spade1Mk1")){nextTruck=gameTime+8000;workers++;continue}
  const support=artillery&&n<Math.max(24,total*.46);
  const w=support?artillery:componentAvailable(plasmaGun)?plasmaGun:gun;
  const body=componentAvailable("Body11ABT")&&w!=="Cannon1Mk1"&&!support?"Body11ABT":"Body5REC";
  if(w&&buildDroid(f,"Siege "+w,body,"HalfTrack",0,0,w)){
   total++;if(support)n++;funds-=240;
  }
 }
}
function fightCamp(units,foes){
 const army=units.filter(d=>!d.isVTOL&&guns(d)&&d.canHitGround&&d.order!==DORDER_RECYCLE);
 sample5(army,foes.filter(guns));
 const n=army.filter(shell).length;
 if(!pushCamp&&((n>=23&&army.length>=82)||army.length>=129||gameTime>900000)){
  pushCamp=true;debug("BREACH "+[gameTime,n,army.length]);
 }
 if(gameTime%60000<500)debug("GROUND "+[gameTime,built(FACTORY).length,n,army.length,units.filter(d=>d.isVTOL).length,foes.length,killed,losses]);
 const bays=built(repairBay).length;
 const leading=army.filter(d=>!shell(d)&&d.order!==DORDER_RTR).map(depth).sort((a,b)=>b-a);
 const front=leading[Math.floor(leading.length*.2)]||20;
 const fire={},threats=foes.filter(e=>depth(e)<28&&guns(e));
 for(const d of army){
  if(bays&&!plasmaUnit(d)&&d.health<40){if(d.order!==DORDER_RTR)orderDroid(d,DORDER_RTR);continue}
  if(d.order===DORDER_RTR&&d.health<96)continue;
  const back=shell(d),range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  let target=null,best=Infinity;
  for(const e of foes){
   const r=distance(d,e);
   if(r>range+.2||back&&r<3)continue;
   const score=r*.35+(fire[e.id]||0)*1.1+e.health*.03+(e.type===STRUCTURE?(back?-3:2):0)+(guns(e)?0:5);
   if(score<best){best=score;target=e}
  }
  if(target){
   fire[target.id]=(fire[target.id]||0)+1;
   orderDroidObj(d,DORDER_ATTACK,target);
   continue;
  }
  const closest=nearest(threats.length?threats:foes,d);
  const p=threats.length?closest:!pushCamp?tile((duel()?16:34)+d.id%4,d.id%21-10):
   back&&front<span-8?tile(Math.max(duel()?14:29,front-6),d.id%21-10):closest||tile(span,d.id%21-10);
  if(closest&&p===closest)orderDroidObj(d,DORDER_ATTACK,closest);
  else if(distance(d,p)>2.5&&d.order!==DORDER_MOVE)move(d,p);
 }
}
// The air factories share the original 3x3 production footprints.
// Free one at a time, giving reconstruction priority over further demolition.
function reclaimGround(idle){
 if(!idle.length||!blueprint[0]||!built(FACTORY).length&&enumStruct(me,FACTORY).length)return;
 const air=enumStruct(me,airPlant).filter(f=>blueprint[0].some(p=>p.x===f.x&&p.y===f.y));
 if(!air.length||enumDroid(me,DROID_CONSTRUCT).some(d=>d.order===DORDER_DEMOLISH))return;
 if(air.length+built(FACTORY).length<blueprint[0].length&&built(FACTORY).length)return;
 const d=nearest(idle,air[0]);
 if(orderDroidObj(d,DORDER_DEMOLISH,air[0]))idle.splice(idle.indexOf(d),1);
}
// Probe one lane with one aircraft while the strike force is assembling.
// Two consecutive early losses warrant cancelling the mass raid even if
// fog or weapon range prevented identifying the emplacements themselves.
let scoutPlane=0,scoutDue=0,scoutDepart=0,failedFlights=0,laneIndex=0;
function checkCorridor(armed){
 if(phase!==2||raid)return;
 const plane=armed.find(d=>d.id===scoutPlane);
 if(plane){
  if(depth(plane)>span*.8||gameTime-scoutDepart>35000){
   orderDroid(plane,DORDER_RTB);
   scoutPlane=0;failedFlights=0;
  }
 }else if(!scoutPlane&&armed.length>=4&&gameTime>=scoutDue&&armed.length<99){
  const p=tile(span*.88,[-6,6,0][laneIndex++%3]);
  if(orderDroidLoc(armed[0],DORDER_MOVE,p.x,p.y)){
   scoutPlane=armed[0].id;scoutDepart=gameTime;scoutDue=gameTime+105000;
   debug("AIR_PROBE "+[gameTime,scoutPlane,armed.length]);
  }
 }
}

// Recorded game 78. Samples in 10 second intervals from the south spawn.
const brandRoute=[[],[],[1,28,128,128],[99,18,121,125],[183,19,110,119],[300,19,100,128],[300,19,89,128],[323,19,78,128],[500,17,69,120],[509,16,58,108],[587,14,52,96],[613,13,53,84],[668,12,60,74],[717,13,59,65],[750,14,59,61],[821,15,60,64],[840,13,50,58],[840,10,47,57],[840,13,50,57],[933,17,56,59],[940,18,57,59],[940,16,54,57],[1027,10,47,54],[1040,10,46,48],[1042,10,45,48],[1140,11,45,56],[1140,12,45,56],[1156,12,48,57],[1240,15,53,57],[1067,18,54,58],[991,22,54,62],[946,24,61,69],[1016,21,57,70],[1061,25,50,69],[1086,26,46,62],[1111,19,47,58],[1198,14,47,54],[1204,12,46,50],[1192,10,46,48],[1265,10,46,48],[1242,9,46,49],[1211,12,46,48],[1201,15,45,47],[1170,12,47,49],[1130,16,46,49],[1053,16,46,48],[1038,17,46,48],[1072,15,46,48],[973,14,46,48],[1008,16,45,48],[1014,14,45,48],[1034,18,45,48],[1009,19,47,53],[1059,15,46,58],[1172,16,50,62],[1259,14,56,63],[1317,17,56,61],[1393,13,56,60],[1496,12,53,59],[1551,13,46,51],[1717,17,45,49],[1743,22,45,48],[1651,22,47,50],[1603,19,46,49],[1687,15,46,50],[1642,19,45,49],[1707,17,47,50],[1744,15,45,48],[1583,16,44,47],[1585,16,44,47],[1578,18,44,48],[1519,15,44,48],[1421,12,44,48],[1382,13,43,47],[1304,13,43,46],[1289,14,42,45],[1269,16,41,45],[1247,17,43,52],[1151,16,42,49],[1137,15,42,52],[1173,15,43,77],[1101,16,43,74],[1183,13,52,72],[1312,10,57,69],[1407,10,57,64],[2024,14,55,79],[1595,15,48,60],[1710,19,47,56],[1788,17,45,52],[1835,15,44,48],[1881,14,42,46],[1823,13,41,45],[1689,16,42,46],[1685,18,43,49],[1648,18,43,48],[1589,18,42,45],[1517,16,41,44],[1479,14,41,44],[1488,12,36,42],[1471,9,29,41],[1505,11,29,41],[1538,9,23,39],[1550,14,23,36],[1447,17,22,57],[1397,18,17,56],[439,17,17,55]];
const brandCrew=[[],[],[],[],[],[],[],[],[],[],[70,20,132,132],[100,20,132,132],[125,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,132,132],[200,20,131,132],[200,20,124,132],[200,20,113,132],[200,20,109,127],[200,15,110,113],[200,14,110,110],[200,14,110,110],[200,14,110,111],[200,14,110,111],[200,14,110,111],[200,14,110,111],[200,14,110,111],[200,14,110,111],[200,14,110,111],[200,14,110,111],[200,14,110,111],[200,14,110,111],[200,14,110,111],[200,14,110,111],[200,13,110,111],[200,13,110,111],[200,13,110,111],[200,13,109,111],[200,14,109,111],[200,14,108,110],[200,14,108,109],[200,14,107,109],[200,14,107,109],[200,13,107,109],[200,13,107,109],[200,13,107,109],[200,14,107,109],[200,14,106,109],[200,14,106,109],[200,14,106,109],[200,14,106,109],[200,14,105,109],[200,13,105,109],[200,13,105,109],[200,13,105,109],[200,13,105,109],[200,13,105,109],[200,13,105,109],[200,13,105,109],[200,13,105,109],[200,13,105,109],[200,13,104,109],[200,12,91,98],[200,13,86,86],[200,15,85,86],[200,15,85,86],[200,15,85,86],[200,15,85,86],[200,16,85,86],[200,17,85,86],[200,18,85,86],[200,18,85,86],[200,18,85,86],[200,18,85,86],[200,18,85,86],[200,18,85,86],[200,18,84,86],[200,18,85,86],[200,18,85,86],[200,17,84,86],[200,16,84,85],[200,16,85,85],[200,16,85,85],[200,16,85,85],[200,16,85,85],[200,16,85,85],[200,16,85,85],[200,16,85,85],[200,16,85,85],[200,16,85,85],[200,16,85,85],[200,17,85,85],[200,17,85,85],[200,17,85,85],[200,17,85,85],[60,17,85,85]];
const brandTech=["R-Vehicle-Body05","R-Vehicle-Metals01","R-Struc-Research-Upgrade02","R-Wpn-Cannon-Damage02","R-Wpn-Cannon2Mk1","R-Sys-MobileRepairTurret01","R-Vehicle-Metals02","R-Struc-Research-Upgrade03","R-Struc-Factory-Upgrade01","R-Wpn-Cannon-Accuracy01","R-Wpn-Cannon-Damage03","R-Vehicle-Body11","R-Wpn-Cannon4AMk1","R-Struc-Research-Upgrade04","R-Vehicle-Metals03","R-Wpn-Cannon-Damage04","R-Sys-Sensor-Upgrade01","R-Wpn-Cannon-ROF01","R-Struc-Research-Upgrade05","R-Struc-Factory-Upgrade04","R-Vehicle-Metals04","R-Wpn-Cannon-Damage05","R-Struc-RepairFacility","R-Wpn-Cannon5","R-Wpn-Cannon-Accuracy02","R-Struc-Research-Upgrade06","R-Vehicle-Engine03","R-Wpn-Cannon-Damage06","R-Vehicle-Metals05","R-Wpn-Cannon-ROF02","R-Wpn-Cannon6TwinAslt","R-Struc-RprFac-Upgrade01","R-Struc-Research-Upgrade07","R-Wpn-Cannon-Damage07","R-Vehicle-Metals06","R-Vehicle-Engine04","R-Wpn-Cannon-ROF03"];
// One local coin toss per match. Do not consume the network simulation RNG.
let cannonChoice="",brandActive=false,cannonSince=0,rocketOverride=false;
function chooseCannon(foes){
 if(rocketOverride||phase||siege)return;
 let cannons=0,rockets=0;
 for(const e of foes){
  if(e.type!==DROID||!guns(e)||e.isVTOL)continue;
  const w=e.weapons[0].id;
  if(/^Cannon/.test(w)&&depth(e)<span*.56)cannons++;
  if(/^(Rocket|Missile|Lancer)/i.test(w)&&e.canHitGround)rockets++;
 }
 if(missiles||rockets>=3&&rockets>=cannons){
  rocketOverride=true;brandActive=false;debug("ROCKET_PRIORITY "+[gameTime,rockets]);return;
 }
 if(cannonChoice)return;
 if(cannons<3||firstLine){cannonSince=0;return}
 if(!cannonSince)cannonSince=gameTime;
 if(gameTime-cannonSince<6000)return;
 cannonChoice=Math.random()<0.5?"Brandox3":"Classic";
 brandActive=cannonChoice==="Brandox3";
 debug("CANNON_CHOICE "+[gameTime,cannonChoice,cannons,rockets]);
}
function duel(){return !!cannonChoice&&!rocketOverride&&!siege}
// Keep tank production going throughout cannon fights. Only the patrol branch adds mobile mechanics.
function brandBuild(units,funds){
 let crews=enumDroid(me,DROID_REPAIR).length+built(CYBORG_FACTORY).filter(f=>!structureIdle(f)).length,workers=enumDroid(me,DROID_CONSTRUCT).length;
 const gun=["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon4AUTOMk1","Cannon2A-TMk1","Cannon1Mk1"].find(k=>componentAvailable(k));
 if(!gun||!componentAvailable("Body5REC")||!componentAvailable("HalfTrack"))return;
 for(const f of built(FACTORY).filter(structureIdle)){
  if(funds<125)break;
  if(workers<4&&gameTime>=nextTruck&&buildDroid(f,"Builder","Body5REC","HalfTrack",0,0,"Spade1Mk1")){
   nextTruck=gameTime+9000;workers++;funds-=120;continue;
  }
  const body=gun!=="Cannon1Mk1"&&componentAvailable("Body11ABT")?"Body11ABT":"Body5REC";
  if(buildDroid(f,"Line "+gun,body,"HalfTrack",0,0,gun))funds-=210;
 }
 for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
  if(funds<120||crews>=(brandActive?10:5)||units.length>=140||!componentAvailable("CyborgRepair"))break;
  if(buildDroid(f,"Mechanic","CyborgLightBody","CyborgLegs",0,0,"CyborgRepair")){crews++;funds-=90}
 }
}
const brandHurt=new Set();
let brandHeals=0,brandCharge=false;
function brandAdvance(units,foes){
 const t=Math.floor(gameTime/1000),i=Math.min(brandRoute.length-1,Math.floor(t/10)+1);
 const army=units.filter(d=>guns(d)&&d.canHitGround&&!d.isVTOL&&d.order!==DORDER_RECYCLE);
 const crews=enumDroid(me,DROID_REPAIR),bays=built(repairBay).length;
 const threats=foes.filter(e=>e.type===DROID&&guns(e)&&depth(e)<30);
 sample5(army,foes.filter(guns));
 const leading=army.filter(d=>!shell(d)&&d.order!==DORDER_RTR).map(depth).sort((a,b)=>b-a);
 const front=leading[Math.floor(leading.length*.25)]||18;
 const fire={};
 if(brandCharge&&army.length<32&&t<640)brandCharge=false;
 if(!brandCharge&&(army.length>=(brandActive?84:88)||t>=(brandActive?400:415)&&army.length>=55||t>=600)){brandCharge=true;debug((brandActive?"BRAND_PATROL ":"CLASSIC_PUSH ")+gameTime)}
 const south=home.y>goal.y;
 // Reverse the direction of travel without swapping the lateral attack lane.
 const point=(x,y)=>({x,y:south?y:mapHeight-1-y});
 const contact=nearest(foes.filter(guns),home);
 // Classic follows contacts with a concentrated column. Brandox3 patrols the recorded lanes.
 const lane=brandActive?brandRoute[i][1]:contact?clamp(contact.x,12,24):18;
 const rank=brandActive?brandRoute[i][2]:contact?clamp((south?contact.y:mapHeight-1-contact.y)-3,12,97):35;
 const finish=i===brandRoute.length-1||!brandActive&&brandCharge&&(!contact||t>850&&army.length>95||t>1250);
 const line=brandCharge?(finish?12:rank):122;
 const wounded=army.filter(d=>d.health<85&&d.order!==DORDER_RTR);
 for(const m of crews){
  const patient=nearest(wounded,m);
  const p=patient&&distance(m,patient)<9?patient:point((brandCrew[i][1]||16)+m.id%5-2,Math.max(line+7,brandCrew[i][3]||86));
  if(distance(m,p)>4&&m.order!==DORDER_MOVE)move(m,p);
 }
 if(gameTime%30000<500)debug((brandActive?"BRAND ":"CLASSIC ")+[gameTime,army.length,crews.length,bays,brandHeals,line,killed,losses]);
 for(const d of army){
  if(d.health<70)brandHurt.add(d.id);
  if(d.health>95&&brandHurt.delete(d.id))brandHeals++;
  if(d.order===DORDER_RTR&&bays&&d.health<99)continue;
  if(d.health<(shell(d)?24:brandCharge?46:72)){
   if(bays&&orderDroid(d,DORDER_RTR))continue;
   const medic=nearest(crews,d);
   if(medic){if(distance(d,medic)>4)move(d,medic);continue}
  }
  if(shell(d)){
   let best=Infinity,victim;
   for(const e of foes){
    const r=distance(d,e);
    if(r>Stats.Weapon[d.weapons[0].fullname].MaxRange/128||r<3)continue;
    const cost=r*.3+e.health*.035+(fire[e.id]||0)*1.2+(guns(e)?0:6);
    if(cost<best){victim=e;best=cost}
   }
   if(victim){fire[victim.id]=(fire[victim.id]||0)+1;orderDroidObj(d,DORDER_ATTACK,victim)}
   else if(d.order!==DORDER_MOVE)move(d,tile(Math.max(16,front-6),d.id%17-8));
   continue;
  }
  let target=null,best=Infinity;
  for(const e of threats.length?threats:foes){
   const gap=distance(d,e);
   if(!finish&&!threats.length&&gap>Stats.Weapon[d.weapons[0].fullname].MaxRange/128)continue;
   const cost=gap+e.health*.075+(fire[e.id]||0)*.72+(e.type===STRUCTURE?2:0)+(guns(e)?0:4);
   if(cost<best){target=e;best=cost}
  }
  if(target){
   fire[target.id]=(fire[target.id]||0)+1;
   orderDroidObj(d,DORDER_ATTACK,target);
   continue;
  }
  const p=point(clamp(lane+d.id%15-7,4,32),line+d.id%5);
  if(d.order===DORDER_PATROL&&Math.abs(d.y-p.y)<9&&Math.abs(d.x-p.x)<9)continue;
  if(distance(d,p)>3)orderDroidLoc(d,brandActive&&brandCharge?DORDER_PATROL:DORDER_MOVE,p.x,p.y);
 }
}

const armorPath=["R-Struc-Research-Upgrade02","R-Vehicle-Metals02","R-Wpn-Cannon2Mk1","R-Wpn-Cannon-Damage03","R-Struc-Factory-Upgrade01","R-Struc-Research-Upgrade03","R-Vehicle-Body11","R-Wpn-Cannon4AMk1","R-Struc-RepairFacility","R-Vehicle-Metals03","R-Wpn-Cannon-Damage04","R-Struc-Research-Upgrade04","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5","R-Wpn-Cannon-Accuracy02","R-Cyborg-Hvywpn-Acannon","R-Vehicle-Metals04","R-Wpn-Cannon-Damage05","R-Struc-Research-Upgrade05","R-Struc-Factory-Upgrade04","R-Wpn-Cannon-Damage06","R-Vehicle-Metals05","R-Wpn-Cannon6TwinAslt","R-Wpn-Cannon-ROF02","R-Struc-Research-Upgrade06","R-Wpn-Cannon-Damage07","R-Vehicle-Metals06","R-Wpn-Cannon-ROF03","R-Struc-RprFac-Upgrade02","R-Wpn-Cannon-Damage08","R-Vehicle-Metals07","R-Wpn-Cannon-ROF04","R-Wpn-Cannon-Damage09","R-Vehicle-Metals08","R-Vehicle-Metals09"];

// Isolate the earlier mobile counterattack policy from the siege and cannon state.
const columnRox=(()=>{
const net=[[-1.9411, 1.2112, -0.2944, 1.851, -0.3899, 1, 8, 1.0023, -0.3589, -0.9185, 3.8186, 2.4371, 896.5857, 82.8276, -0.4738, -0.8751, 1.1431, 0, 3, 2.035, -0.0754, 0.9282, 64.0879, 79.0879, 140.8557, 0, 2, -0.8158, -0.2092, -0.6152, 24], [0.4083, 0.0516, 2, 3, 1.6153, 1, 2.5256, -1.514, -0.2297, -4.1324, -2.9797, 6.5828, 704.6819, 79.3172, -0.8985, 2.0241, 1.5473, 0, 3, 1.0164, 0.4445, 5.5624, 42.55, 112, 148.8703, 1, 2, -0.685, -0.0304, 4.7745, 26], [], [], [-0.279, 0.209, 0.5644, 1.7596, 1.5441, 0.0348, 3.1191, 0.2553, -0.8363, -0.1331, 3.6286, 2.0587, 474.3862, 73.2632, -1.8109, -2.7727, 0.7571, 3, 3, 1.0088, 0.8012, 3.328, 36.1677, 97.8034, 96.9299, 1, 2, 0.0635, 0.3013, 2.8524, -0.4563, 0.658, 0.1862, 2.1872, 1.8313, 0.0498, 5.3228, -0.1761, -0.8363, -0.8856, 6.3762, 2.1217, 441.9449, 100.3957, -1.8109, -2.7727, 1.1974, 3, 3, 0.9862, 1.664, 2.4013, 44.2923, 71.6568, 83.2947, 1, 2, -0.726, -0.5222, 4.4157]];
// Rebuild a wave following a failed push. Keep mobile survivors fighting
// until support catches up, rather than sending new units out alone.
let mustering=false, musterStart=0, lastMarch=0, lastRetreat=0;
function rebuildWave(army,enemies){
 if(!W.length||W.length<30||!released)return false;
 if(!lastMarch)lastMarch=gameTime;
 const strength=army.length;
 const contact=enemies.filter(e=>e.type===DROID&&depth(e)<39);
 if(!mustering&&strength<W[22]&&spread<60&&gameTime-lastMarch>75000&&
    gameTime-lastRetreat>120000&&gameTime<1570000){
  mustering=true;musterStart=gameTime;lastRetreat=gameTime;
  debug("REGROUP "+gameTime+" "+strength);
 }
 if(!mustering)return false;
 if(strength>=W[23]||(gameTime-musterStart>W[24]*1000&&strength>=(W[30]||25))||gameTime>=1600000){
  mustering=false;lastMarch=gameTime;
  debug("RECOMMIT "+gameTime+" "+strength);return false;
 }
 const inside=contact.filter(e=>depth(e)<24);
 for(const d of army){
  if(d.order===DORDER_RTR&&d.health<88)continue;
  const local=nearest(inside.length?inside:contact,d);
  if(local&&distance(local,d)<7.5){orderDroidObj(d,DORDER_ATTACK,local);continue;}
  const rank=tile(16+(d.id%5),(Math.floor(d.id/2)%13-6)*1.75);
  if(distance(d,rank)>3&&droidCanReach(d,rank.x,rank.y))move(d,rank);
 }
 return true;
}
// One allocation ledger per decision tick. No game objects retained.
let allocatedFire={},spread=0;
function allocate(force){
 allocatedFire={};
 if(!W.length||!force.length)return;
 const depths=force.map(depth).sort((a,b)=>a-b);
 spread=depths[Math.floor(depths.length*.6)];
}
function claim(d,e){
 if(!orderDroidObj(d,DORDER_ATTACK,e))return false;
 allocatedFire[e.id]=(allocatedFire[e.id]||0)+1;
 orders[1]++;
 return true;
}
// Residual controller. Only normal visible contacts and friendly telemetry enter the policy.
let mode=-1,W=[],lastFrame=0,losses=0,orders=[0,0,0,0],killed=0,recentLoss=0;
function eventDestroyed(o){
 if(o.type!==DROID)return;
 motionDeath(o);
 if(o.player===me){losses++;recentLoss++;}
 else if(o.player===1-me)killed++;
}
function perceive(force,targets){
 if(!chosen)return;
 const ground=targets.filter(e=>e.type===DROID);
 if(mode<0||mode===2){
  const flame=thermalSeen||ground.some(d=>/Flam|Thermite/i.test(d.weapons[0].id));
  const missile=rocketsSeen||ground.some(d=>/Rocket|Lancer/i.test(d.weapons[0].id));
  mode=flame?3:missile?0:scouted&&pressureHistory>0&&pressureHistory<10?4:ground.length>=10&&!campSeen?1:2;
  // Keep the undefeated north baseline for heavy contact.
  W=uy>0&&(mode===0||mode===1)?[]:net[mode]||[];
 }
 if(mode===4&&net[4].length===60)W=net[4].slice(uy>0?0:30,uy>0?30:60);
 if(W.length>=30){mix=W[25];tech=W[26];}
 allocate(force);
 if(gameTime-lastFrame>=10000){
  const avg=force.reduce((n,d)=>n+depth(d),0)/Math.max(1,force.length);
  debug("XP "+[gameTime,mode,force.length,ground.length,Math.round(avg),killed,losses,...orders].join(" "));
  lastFrame=gameTime;recentLoss=0;
 }
}
function hardpoint(k){
 const offset=W.length>17?W[17]:0;
 const setback=W.length>18?W[18]:3;
 const column=(k*7+offset)%12;
 return {x:5+column*2,y:wallY-Math.sign(uy)*(setback+3*Math.floor(k/12))};
}
function localOrder(d,near,gap,range,lane,targets,army,buildings){
 if(!W.length||!released||!near||gap>16||depth(d)<10)return false;
 if((d.y-wallY)*uy<2&&gap>5)return false;
 let friends=0,hostile=0,best=null,cost=1e6;
 for(const f of army)if((f.x-d.x)**2+(f.y-d.y)**2<64)friends++;
 for(const e of targets){
  const dd=(e.x-d.x)**2+(e.y-d.y)**2;
  if(dd<100)hostile++;
  if(dd>range*range)continue;
  // Penalise redundant fire on a target already covered by nearby allies.
  const load=(allocatedFire[e.id]||0)/Math.max(1,e.health/20);
  const value=W[19]*Math.max(0,load-1)+dd/(range*range)+W[7]*e.health*.01+(e.type===STRUCTURE?W[8]:0);
  if(value<cost){cost=value;best=e;}
 }
 const advantage=(friends-hostile)/(friends+hostile+1);
 const exposed=Math.max(0,Math.min(1,(depth(d)-spread-4)/10));
 const support=clamp((friends-hostile)/15,-1,1);
 const risk=(W.length>=30?W[27]*support:0)+W[20]*exposed+W[0]+W[1]*(1-d.health*.01)-W[2]*advantage+W[3]*(1-gap/range)+W[4]*Math.min(1,recentLoss/10);
 const side=clamp(lane*W[5]+across(near)*(1-W[5]),-13,13);
 if(risk>0&&gap<=range+1&&depth(d)>16){
  const p=tile(depth(d)-W[6],across(d)*.8+side*.2);
  if(droidCanReach(d,p.x,p.y)&&orderDroidLoc(d,DORDER_MOVE,p.x,p.y)){orders[0]++;return true;}
 }
 if(best&&(risk>W[9]||(W.length>=30&&advantage>W[28]))&&claim(d,best))return true;
 const advance=(W.length>=30&&d.droidType===DROID_CYBORG?W[29]:0)+W[10]+W[11]*advantage-W[21]*exposed;
 const p=tile(Math.max(depth(d)-2,depth(near)+advance),side);
 if(distance(d,p)<1.6)return false;
 if(droidCanReach(d,p.x,p.y)&&orderDroidLoc(d,DORDER_MOVE,p.x,p.y)){orders[2]++;return true;}
 return false;
}
const options=[[0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 0, 2], [0, 0, 1, 0], [0, 0, 1, 1], [0, 0, 1, 2], [0, 0, 2, 0], [0, 0, 2, 1], [0, 0, 2, 2], [0, 1, 0, 0], [0, 1, 0, 1], [0, 1, 0, 2], [0, 1, 1, 0], [0, 1, 1, 1], [0, 1, 1, 2], [0, 1, 2, 0], [0, 1, 2, 1], [0, 1, 2, 2], [0, 2, 0, 0], [0, 2, 0, 1], [0, 2, 0, 2], [0, 2, 1, 0], [0, 2, 1, 1], [0, 2, 1, 2], [0, 2, 2, 0], [0, 2, 2, 1], [0, 2, 2, 2], [1, 0, 0, 0], [1, 0, 0, 1], [1, 0, 0, 2], [1, 0, 1, 0], [1, 0, 1, 1], [1, 0, 1, 2], [1, 0, 2, 0], [1, 0, 2, 1], [1, 0, 2, 2], [1, 1, 0, 0], [1, 1, 0, 1], [1, 1, 0, 2], [1, 1, 1, 0], [1, 1, 1, 1], [1, 1, 1, 2], [1, 1, 2, 0], [1, 1, 2, 1], [1, 1, 2, 2], [1, 2, 0, 0], [1, 2, 0, 1], [1, 2, 0, 2], [1, 2, 1, 0], [1, 2, 1, 1], [1, 2, 1, 2], [1, 2, 2, 0], [1, 2, 2, 1], [1, 2, 2, 2], [2, 0, 0, 0], [2, 0, 0, 1], [2, 0, 0, 2], [2, 0, 1, 0], [2, 0, 1, 1], [2, 0, 1, 2], [2, 0, 2, 0], [2, 0, 2, 1], [2, 0, 2, 2], [2, 1, 0, 0], [2, 1, 0, 1], [2, 1, 0, 2], [2, 1, 1, 0], [2, 1, 1, 1], [2, 1, 1, 2], [2, 1, 2, 0], [2, 1, 2, 1], [2, 1, 2, 2], [2, 2, 0, 0], [2, 2, 0, 1], [2, 2, 0, 2], [2, 2, 1, 0], [2, 2, 1, 1], [2, 2, 1, 2], [2, 2, 2, 0], [2, 2, 2, 1], [2, 2, 2, 2]],params=[[0.891148086625123, 1.104945099166003, 1.0848837667647728, 1.1092710290776397, 1.2101649941701025, 1.1901036617688723, 1.1506872694869583, 1.251581234579421, 1.2315199021781909, 0.8703970266461596, 0.9712909917386222, 0.951229659337392, 0.975616921650259, 1.0765108867427216, 0.9604481390772228, 1.0170331620595774, 1.1179271271520401, 1.09786579475081, 1.1080062297047037, 1.2089001947971665, 1.1888388623959363, 1.2132261247088032, 1.314120089801266, 1.2940587574000357, 1.2546423651181215, 1.4181569993170309, 1.335474997809354, 1.1596560821770172, 1.26055004726948, 1.2404887148682497, 1.2648759771811167, 1.466923800846478, 1.3457086098723492, 1.306292217590435, 1.4071861826828977, 1.3871248502816675, 1.0260019747496363, 1.126895939842099, 1.1068346074408688, 1.1312218697537357, 1.2321158348461985, 1.2120545024449683, 1.1342854542768581, 1.2735320752555168, 1.2534707428542866, 1.2636111778081807, 1.3645051429006432, 1.4348599257802932, 1.36883107281228, 1.4697250379047426, 1.4496637055035124, 1.4102473132215985, 1.480671933178741, 1.4910799459128308, 1.0659833899067153, 1.166877354999178, 1.1468160225979478, 1.1712032849108147, 1.2720972500032774, 1.2520359176020472, 1.212619525320133, 1.3135134904125958, 1.396208856372716, 0.9323292824793343, 0.9003115229962881, 1.0131619151705669, 1.0375491774834338, 1.1384431425758965, 1.1183818101746663, 1.0789654178927521, 1.1798593829852149, 1.1597980505839847, 1.1699384855378785, 1.2708324506303412, 1.250771118229111, 1.375112002501122, 1.3760523456344407, 1.3559910132332105, 1.3165746209512963, 1.417468586043759, 1.3974072536425288], [0.16588903081659423, 0.3493150324120611, 0.30218538645093124, 0.12398485860725277, 0.2766566479223006, 0.22952700196117076, 0.2669987637696182, 0.41967055308466594, 0.3725409071235361, 0.187668001379997, 0.34033979069504483, 0.293210144733915, 0.11500961689023655, 0.26768140620528436, 0.18351043712421491, 0.25802352205260193, 0.41069531136764975, 0.36356566540651986, 0.42363144991939083, 0.5763032392344387, 0.5291735932733088, 0.35097306542963036, 0.5036448547446782, 0.45651520878354834, 0.4939869705919957, 0.7926698484176274, 0.5995291139459137, 0.16233015363747075, 0.3150019429525186, 0.2678722969913887, 0.08967176914771025, 0.19950387738772554, 0.1952139125016282, 0.23268567431007564, 0.38535746362512346, 0.3382278176639936, 0.1533549119204545, 0.30602670123550235, 0.25889705527437246, 0.080696527430694, 0.23336831674574182, 0.18623867078461195, 0.18889959412743368, 0.3763822219081072, 0.3292525759469773, 0.3893183604598483, 0.5419901497748961, 0.6941453887099664, 0.3166599759700878, 0.46933176528513565, 0.42220211932400586, 0.4596738811324532, 0.612345670447501, 0.5652160244863712, 0.05563348933371315, 0.20830527864876097, 0.1611756326876311, -0.01702489515604738, 0.13564689415900044, 0.0885172481978706, 0.12598901000631801, 0.27866079932136584, 0.19314750516648102, 0.0466582476166969, 0.15871603198309064, 0.15220039097061486, -0.02600013687306363, 0.1266716524419842, 0.07954200648085435, 0.11701376828930177, 0.26968555760434965, 0.22255591164321978, 0.2826216961560907, 0.43529348547113855, 0.38816383951000866, 0.1779431695903027, 0.3626351009813781, 0.3155054550202482, 0.3529772168286956, 0.5056490061437434, 0.4585193601826136], [1.0042074410758313, 1.0457584648402802, 1.054314914108447, 1.047797408732095, 1.0893484324965441, 1.0979048817647106, 1.0488570768035694, 1.0904081005680184, 1.098964549836185, 0.9835523316211983, 1.0251033553856472, 1.033659804653814, 1.027142299277462, 1.068693323041911, 1.0772497723100776, 1.0282019673489364, 1.0697529911133854, 1.078309440381552, 1.0637477582917567, 1.105298782056206, 1.1138552313243724, 1.1073377259480206, 1.1488887497124696, 1.157445198980636, 1.1083973940194949, 1.149948417783944, 1.1585048670521105, 1.066571040153233, 1.108122063917682, 1.1166785131858485, 1.1101610078094968, 1.1517120315739457, 1.1602684808421122, 1.111220675880971, 1.1527716996454203, 1.1613281489135867, 1.0459159306986, 1.087466954463049, 1.0960234037312155, 1.0895058983548638, 1.1310569221193127, 1.1396133713874792, 1.090565566426338, 1.1321165901907873, 1.1406730394589537, 1.1261113573691586, 1.1676623811336075, 1.1762188304017742, 1.1697013250254222, 1.2112523487898712, 1.2198087980580379, 1.1707609930968967, 1.2123120168613457, 1.2208684661295124, 1.023766747552396, 1.065317771316845, 1.0738742205850116, 1.0673567152086596, 1.1089077389731088, 1.1174641882412752, 1.068416383280134, 1.109967407044583, 1.1185238563127498, 1.003111638097763, 1.044662661862212, 1.0532191111303786, 1.0467016057540266, 1.0882526295184758, 1.0968090787866422, 1.047761273825501, 1.08931229758995, 1.0978687468581168, 1.0833070647683214, 1.1248580885327706, 1.133414537800937, 1.1268970324245853, 1.1684480561890342, 1.177004505457201, 1.1279567004960596, 1.1695077242605088, 1.1780641735286752], [1.172848392863271, 1.3473951351275149, 1.3565530530506926, 1.3654022651379407, 1.4286247933869582, 1.437782711310136, 1.3529645499985388, 1.416187078247556, 1.4253449961707338, 1.3232177802611191, 1.3864403085101364, 1.3955982264333142, 1.4044474385205625, 1.4676699667695798, 1.5052681520233109, 1.3920097233811606, 1.4552322516301779, 1.4643901695533557, 1.3427386889068846, 1.405961217155902, 1.4151191350790797, 1.423968347166328, 1.4871908754153453, 1.496348793338523, 1.4115306320269259, 1.4824860989566908, 1.4839110781991212, 1.3553800383473706, 1.418602566596388, 1.4277604845195657, 1.436609696606814, 1.5194478175471144, 1.5089901427790091, 1.424171981467412, 1.4873945097164294, 1.4965524276396072, 1.3944252117299925, 1.4576477399790098, 1.4668056579021875, 1.4756548699894356, 1.5388773982384532, 1.5480353161616307, 1.4853481140485998, 1.526439683099051, 1.5355976010222288, 1.4139461203757577, 1.4771686486247753, 1.4905749684197598, 1.4951757786352011, 1.5442080675472627, 1.533759867828067, 1.4827380634957992, 1.5459605917448165, 1.5551185096679943, 1.33956237931497, 1.4027849075639873, 1.411942825487165, 1.4207920375744134, 1.4840145658234307, 1.4931724837466085, 1.4083543224350112, 1.4715768506840288, 1.4974142965672648, 1.3786075526975916, 1.4523758272419327, 1.4509879988697867, 1.459837210957035, 1.5230597392060523, 1.53221765712923, 1.447399495817633, 1.5106220240666504, 1.5197799419898281, 1.398128461343357, 1.4613509895923746, 1.4705089075155522, 1.5022403474985837, 1.5425806478518178, 1.5517385657749956, 1.4669204044633986, 1.5301429327124159, 1.5393008506355936], [1.2650171167837732, 1.2567750408773104, 1.2653314901454769, 1.3276077717829944, 1.3193656958765314, 1.327922145144698, 1.3269013914278964, 1.3186593155214335, 1.3272157647896, 1.278855751213624, 1.270613675307161, 1.2791701245753277, 1.3414464062128453, 1.3332043303063823, 1.3417607795745488, 1.340740025857747, 1.3324979499512841, 1.3410543992194508, 1.3337321947300775, 1.3254901188236146, 1.334046568091781, 1.3963228497292985, 1.3880807738228356, 1.3966372230910022, 1.3956164693742006, 1.3873743934677376, 1.3959308427359043, 1.338249720961642, 1.330007645055179, 1.3385640943233454, 1.400840375960863, 1.3925983000544, 1.4011547493225667, 1.400133995605765, 1.391891919699302, 1.4004483689674687, 1.3520883553914926, 1.3438462794850297, 1.3524027287531963, 1.4146790103907139, 1.406436934484251, 1.4149933837524176, 1.4365870676202053, 1.405730554129153, 1.4142870033973194, 1.4069647989079461, 1.3987227230014831, 1.4072791722696496, 1.4695554539071671, 1.4613133780007044, 1.4698698272688708, 1.4688490735520692, 1.4606069976456062, 1.4691634469137729, 1.311126351630498, 1.3028842757240353, 1.3114407249922018, 1.3737170066297193, 1.3654749307232563, 1.374031379991423, 1.3730106262746213, 1.3647685503681584, 1.3733249996363248, 1.324964986060349, 1.316722910153886, 1.3252793594220527, 1.3875556410595702, 1.3793135651531072, 1.3878700144212737, 1.386849260704472, 1.378607184798009, 1.3871636340661757, 1.3798414295768024, 1.3715993536703395, 1.380155802938506, 1.4558229077856784, 1.4341900086695605, 1.4427464579377272, 1.4417257042209255, 1.4334836283144625, 1.4420400775826292]],explore=-1;
// Condition choices on contacts detected by our own units.
let mix=1,tech=0,posture=0,caution=1,chosen=false;
let pressureHistory=0,thermalSeen=0,rocketsSeen=0;
const withdrawUntil={},regroupAt={};
let fallbacks=0,commands=0,researchOrders=0;
function decide(army,enemies,planes){
 if(chosen)return;
 const seen=enemies.filter(e=>e.type===DROID);
 for(const e of seen){
  const w=e.weapons[0].id;
  if(/Flam|Thermite/i.test(w))thermalSeen=1;
  if(/Rocket|Lancer/i.test(w))rocketsSeen=1;
 }
 pressureHistory=Math.max(pressureHistory,seen.length);
 if(gameTime<295000)return;
 // Bucket by observed pressure, never by the opponent's name.
 const context=thermalSeen?0:rocketsSeen?1:pressureHistory>0||lastPressure>0?2:scouted?3:4;
 const x=[thermalSeen,rocketsSeen,pressureHistory,Number(scouted),army.length];
 const values=params[context];
 const policy=explore>=0?explore:values.indexOf(Math.max(...values));
 [mix,tech,posture,caution]=options[policy];
 debug("LEARN "+JSON.stringify({x,context,policy,actions:options[policy],time:gameTime}));
 chosen=true;
}
function researchList(){
 if(!chosen)return opening;
 return priorities[tech];
}
function fallback(d,gap,range,near,retreatLane){
 if(!chosen||!near||depth(d)<11||gap>range+1)return false;
 const contact=gap<range-[4.5,2.5,1][caution];
 const low=d.health<[20,49,76][caution];
 if(regroupAt[d.id]>gameTime&&withdrawUntil[d.id]<=gameTime)return false;
 if(!contact&&!low&&!(withdrawUntil[d.id]>gameTime))return false;
 if(!(withdrawUntil[d.id]>gameTime)){
  withdrawUntil[d.id]=gameTime+[900,1700,2900][caution];
  regroupAt[d.id]=withdrawUntil[d.id]+2200;fallbacks++;
 }
 const p=tile(depth(d)-[3,4,6][caution],across(d)*.85+retreatLane*.15);
 if(!droidCanReach(d,p.x,p.y))return false;
 if(orderDroidLoc(d,DORDER_MOVE,p.x,p.y)){commands++;return true;}
 return false;
}
function record(){
 const army=enumDroid(me).filter(guns);
 const dr=army.filter(d=>d.droidType===DROID_CYBORG);
 const avg=Math.round(army.reduce((a,d)=>a+depth(d),0)/Math.max(1,army.length));
 debug("FIELD "+[gameTime,army.length,dr.length,avg,fallbacks,commands,researchOrders,army.filter(d=>d.weapons[0].id==="Cannon4AUTOMk1").length].join(" "));
}
// RBot Aggressive | Warzone 2100 4.7.0 | high-oil, T1, full-base 1v1
// Only plain values and IDs survive a decision tick. No engine objects are retained.
const home=startPositions[me], goal=startPositions[1-me];
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const span=Math.max(1,distance(home,goal));
const ux=(goal.x-home.x)/span, uy=(goal.y-home.y)/span;
const depth=p=>(p.x-home.x)*ux+(p.y-home.y)*uy;
const across=p=>(p.y-home.y)*ux-(p.x-home.x)*uy;
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
function tile(f,s){
 return {x:clamp(Math.round(home.x+ux*f-uy*s),2,mapWidth-3),
         y:clamp(Math.round(home.y+uy*f+ux*s),2,mapHeight-3)};
}
function nearest(list,p){
 let found=null, min=Infinity;
 for(const x of list){const d=(x.x-p.x)**2+(x.y-p.y)**2;if(d<min){min=d;found=x;}}
 return found;
}
const built=k=>enumStruct(me,k).filter(s=>s.status===BUILT);
const spare=()=>playerPower(me)-queuedPower(me);
const guns=d=>d.weapons&&d.weapons.length>0;
const visible=()=>enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true)
 .filter(x=>x.type===STRUCTURE||(x.type===DROID&&!x.isVTOL));


// Scout both lanes before committing reserves. Falling back to defence is
// important when a quiet opening turns into a delayed ground push.
let lastPressure=0, lastAir=-1000000, campSeen=false, scouted=false;
let scouts=[], nextRecon=230000, airCount=0;
const flak="AAGun2Mk1", site="AASite-QuadBof";
const isFlak=d=>guns(d)&&d.weapons[0].id===flak;
function quiet(){return gameTime>=340000&&gameTime-lastPressure>180000;}
function airRisk(){return gameTime-lastAir<180000||campSeen||quiet();}
function recon(all,ground,air){
 if(ground.some(e=>e.type===DROID&&guns(e)&&depth(e)<span*.58))lastPressure=gameTime;
 if(air.length||ground.some(e=>e.type===STRUCTURE&&[VTOL_FACTORY,REARM_PAD].includes(e.stattype))){
  campSeen=true;lastAir=gameTime;
 }
 airCount=air.length;
 if(released){scouts=[];return;}
 if(gameTime>=nextRecon&&gameTime-lastPressure>170000&&!campSeen&&!scouted){
  scouts=all.filter(d=>guns(d)&&d.canHitGround&&d.order!==DORDER_RECYCLE).slice(0,4).map(d=>d.id);
  nextRecon=gameTime+100000;
 }
 for(const d of all){
  const i=scouts.indexOf(d.id);
  if(i<0)continue;
  if(depth(d)>span*.60)scouted=true;
  const p=tile(span-6,[-11,11,-5,5][i]);
  if(d.order!==DORDER_MOVE&&distance(d,p)>3)move(d,p);
 }
}
// Keep three flak vehicles at home and escort both sides of the column.
function cover(aa,planes,line){
 const lead=line.length?line.map(depth).sort((a,b)=>b-a)[Math.floor(line.length*.25)]:15;
 for(let i=0;i<aa.length;i++){
  const d=aa[i];
  const target=nearest(planes,d);
  if(target&&distance(d,target)<=11.8){
   if(d.order!==DORDER_ATTACK)orderDroidObj(d,DORDER_ATTACK,target);
   continue;
  }
  const forward=i>=3&&released;
  if(forward&&(d.y-wallY)*uy<2&&lead>27){
   move(d,{x:d.x<18?7:29,y:wallY+Math.sign(uy)*5});continue;
  }
  const row=forward?Math.max(15,Math.min(span-6,lead-4)):i<3?6:16;
  move(d,tile(row,(i%5-2)*5));
 }
}
function defendSky(idle){
 if(!campSeen||!isStructureAvailable(site,me)||spare()<280)return;
 const cells=enumStruct(me,site);
 for(let i=cells.length;i<Math.min(12,cells.length+2)&&idle.length;i++){
  const p={x:6+((i*3)%4)*8,y:home.y+Math.sign(uy)*(18-5*Math.floor(i/4))};
  const d=nearest(idle,p);
  const loc=pickStructLocation(d,site,p.x,p.y);
  if(loc&&distance(loc,p)<7&&orderDroidBuild(d,DORDER_BUILD,site,loc.x,loc.y))idle.splice(idle.indexOf(d),1);
 }
}

const opening=["R-Vehicle-Prop-Halftracks", "R-Vehicle-Body05", "R-Cyborg-Metals01", "R-Defense-HardcreteGate", "R-Defense-WallTower02", "R-Struc-Research-Upgrade02", "R-Struc-Factory-Upgrade01", "R-Wpn-Cannon4AMk1", "R-Wpn-Cannon-Damage03", "R-Struc-Factory-Upgrade03", "R-Vehicle-Metals02", "R-Cyborg-Metals02", "R-Struc-Research-Upgrade04"];
const researchPlan=["R-Vehicle-Prop-Halftracks","R-Vehicle-Body05","R-Cyborg-Metals01","R-Defense-HardcreteGate","R-Defense-WallTower02","R-Struc-Factory-Upgrade01","R-Struc-Research-Upgrade02","R-Wpn-Cannon-Damage02","R-Cyborg-Metals02","R-Defense-WallUpgrade03","R-Vehicle-Metals02","R-Struc-Research-Upgrade04","R-Wpn-Cannon-Accuracy01","R-Wpn-Cannon-Damage04","R-Struc-Factory-Upgrade04","R-Struc-Power-Upgrade01","R-Wpn-Cannon-ROF01","R-Wpn-Cannon5","R-Vehicle-Engine03","R-Cyborg-Metals03","R-Wpn-Cannon-Damage06","R-Struc-Research-Upgrade06","R-Wpn-Cannon-Accuracy02","R-Wpn-Cannon6TwinAslt","R-Vehicle-Metals04","R-Cyborg-Hvywpn-Acannon","R-Wpn-Cannon-ROF03","R-Sys-Sensor-Upgrade01","R-Struc-Power-Upgrade01c","R-Vehicle-Metals06","R-Wpn-Cannon-Damage07","R-Struc-Factory-Upgrade07","R-Cyborg-Metals06","R-Wpn-Cannon-ROF05","R-Wpn-Cannon-Damage09"];
const priorities=[["R-Wpn-Cannon-Damage05", "R-Wpn-Cannon-ROF02", "R-Cyborg-Hvywpn-HPV", "R-Vehicle-Metals04", "R-Cyborg-Metals03", "R-Wpn-Cannon-Accuracy02"], ["R-Vehicle-Armor-Heat03", "R-Defense-WallUpgrade04", "R-Wpn-Cannon-Damage04", "R-Cyborg-Armor-Heat02", "R-Cyborg-Hvywpn-HPV", "R-Wpn-Cannon-ROF02"], ["R-Wpn-Cannon5", "R-Wpn-Cannon-Damage05", "R-Wpn-Cannon6TwinAslt", "R-Cyborg-Hvywpn-Acannon", "R-Wpn-Cannon-ROF02"]].map(p=>[...p,...opening,...researchPlan,"R-Vehicle-Armor-Heat04","R-Wpn-Cannon-Damage09"]);
let completed={};
function eventDroidBuilt(d,factory){
 if(d.player===me)debug("RBUNIT "+gameTime+" "+d.body+" "+d.propulsion);
 if(d.player===me&&guns(d))completed[d.weapons[0].id]=(completed[d.weapons[0].id]||0)+1;
}
function weapons(){return tech===2?["Cannon6TwinAslt","Cannon5VulcanMk1","Cannon4AUTOMk1","Cannon1Mk1"]:["Cannon4AUTOMk1","Cannon6TwinAslt","Cannon5VulcanMk1","Cannon1Mk1"];}
function produce(){
 let funds=spare();
 for(const lab of built(RESEARCH_LAB).filter(structureIdle)){
  if(funds<80)break;
  const priority=campSeen||(gameTime>=180000&&gameTime-lastPressure>160000)
   ?["R-Wpn-Cannon4AMk1","R-Wpn-AAGun01","R-Defense-AASite-QuadBof",...researchList()]:researchList();
  // One additional prerequisite. Keep the existing order of all other topics.
  if(gameTime>=100000&&!getResearch("R-Struc-RepairFacility",me).done&&pursueResearch(lab,"R-Struc-RepairFacility")){
   researchOrders++;funds-=85;break;
  }
  for(const id of priority){
   const topic=getResearch(id,me);
   if(topic&&!topic.done&&pursueResearch(lab,id)){researchOrders++;funds-=85;break;}
  }
 }
 const forces=enumDroid(me);
 let trucks=forces.filter(d=>d.droidType===DROID_CONSTRUCT).length;
 let screen=forces.filter(d=>d.droidType===DROID_CYBORG).length;
 let escort=forces.filter(isFlak).length;
 const need=airRisk()?Math.min(24,(campSeen?10:5)+airCount):0;
 const lineCount=forces.filter(d=>guns(d)&&d.droidType===DROID_WEAPON).length;
 const gun=weapons().find(w=>componentAvailable(w));
 for(const f of built(FACTORY).filter(structureIdle)){
  if(funds<90||!componentAvailable("HalfTrack"))break;
  if(trucks<(gameTime<790000?10:4)){
   if(buildDroid(f,"Engineer","Body1REC","HalfTrack",0,0,"Spade1Mk1")){trucks++;funds-=85;}
   continue;
  }
  if(!componentAvailable("Body5REC"))break;
  if(escort<need&&componentAvailable(flak)&&buildDroid(f,"Cyclone","Body5REC","HalfTrack",0,0,flak)){
   escort++;funds-=220;continue;
  }
  if(chosen&&lineCount>=[125,95,58][mix]&&screen<[10,38,78][mix])continue;
  if(gun==="Cannon1Mk1"&&forces.length>=(airRisk()?122:135))continue;
  if(gun&&buildDroid(f,"Line "+gun,"Body5REC","HalfTrack",0,0,gun))funds-=230;
 }
 for(const f of built(CYBORG_FACTORY).filter(structureIdle)){
  if(funds<160||screen>=(chosen?[10,38,78][mix]:17)||forces.length>140)break;
  const heavy=["Cyb-Hvywpn-Acannon","Cyb-Hvywpn-HPV","Cyb-Hvywpn-Mcannon"].find(w=>componentAvailable(w));
  if(buildDroid(f,"Guard "+(heavy||"LC"),heavy?"CyborgHeavyBody":"CyborgLightBody","CyborgLegs",0,0,heavy||"CyborgCannon")){funds-=120;screen++;}
 }
}
// RO_1v1Full_FIX has 29 traversable columns between the cliffs.
const wallY=home.y<goal.y?40:mapHeight-41;
const gateColumns=[6,7,8,28,29,30];
const plan=[];
for(let x=4;x<=32;x++){
 const gate=gateColumns.includes(x);
 const kind=gate?"A0HardcreteMk1Gate":(x%3===0||x===4||x===32?"WallTower02":"A0HardcreteMk1Wall");
 plan.push({x:x,y:wallY,kind:kind});
}
plan.sort((a,b)=>Math.abs(a.x-18)-Math.abs(b.x-18));
let assigned={};
const repairBay="A0RepairCentre3";
let sitePending=0, lastBuilt=0;
function buildRepairs(workers,idle){
 const bays=enumStruct(me,repairBay),ready=bays.filter(s=>s.status===BUILT);
 if(ready.length!==lastBuilt){
  lastBuilt=ready.length;
  debug("CENTRES "+gameTime+" "+lastBuilt+" "+ready.map(s=>s.x+","+s.y).join(" "));
 }
 if(ready.length>=5)return false;
 const site=bays.find(s=>s.status!==BUILT);
 if(site){
  sitePending=0;
  let helping=0;
  for(const d of idle)if(droidCanReach(d,site.x,site.y)&&orderDroidObj(d,DORDER_HELPBUILD,site))helping++;
  if(helping)debug("ASSIST "+gameTime+" "+site.id+" "+helping+" "+idle.length+" "+workers.length);
  return true;
 }
 if(gameTime<sitePending)return true;
 if(!isStructureAvailable(repairBay,me)||spare()<100)return false;
 // Stay behind the line and leave both gate lanes clear.
 const y=wallY-16*Math.sign(uy);
 for(const shift of [0,4,-4])for(const x of [11,25,18,14,22]){
  const pos={x,y:y+shift*Math.sign(uy)};
  if(bays.some(b=>distance(b,pos)<3))continue;
  const lead=nearest(idle,pos);
  const loc=pickStructLocation(lead,repairBay,pos.x,pos.y);
  if(!loc||distance(pos,loc)>2||gateColumns.includes(loc.x)||bays.some(b=>distance(b,loc)<3))continue;
  if(droidCanReach(lead,loc.x,loc.y)&&orderDroidBuild(lead,DORDER_BUILD,repairBay,loc.x,loc.y)){
   sitePending=gameTime+8000;
   debug("BAY "+gameTime+" "+lead.id+" "+loc.x+" "+loc.y);
   return true;
  }
 }
 return false;
}
function maintain(){
 const workers=enumDroid(me,DROID_CONSTRUCT);
 const idle=workers.filter(d=>![DORDER_BUILD,DORDER_HELPBUILD,DORDER_REPAIR].includes(d.order));
 if(!idle.length)return;
 if(buildRepairs(workers,idle))return;
 const here=enumStruct(me).filter(s=>s.y===wallY);
 const cells={};
 for(const s of here)cells[s.x]=s;
 for(const cell of plan){
  if(!idle.length)break;
  const x=cell.x, s=cells[x];
  if(s&&s.status===BUILT)continue;
  const owner=workers.find(d=>d.id===assigned[x]);
  if(owner&&[DORDER_BUILD,DORDER_HELPBUILD].includes(owner.order))continue;
  if(!isStructureAvailable(cell.kind,me)||spare()<50)continue;
  const d=nearest(idle,cell);
  if(s?orderDroidObj(d,DORDER_HELPBUILD,s):orderDroidBuild(d,DORDER_BUILD,cell.kind,x,wallY)){
   assigned[x]=d.id;idle.splice(idle.indexOf(d),1);
  }
 }
 for(const s of here.filter(s=>s.status===BUILT&&s.health<96).sort((a,b)=>a.health-b.health)){
  if(!idle.length)break;
  const d=nearest(idle,s);
  if(orderDroidObj(d,DORDER_REPAIR,s))idle.splice(idle.indexOf(d),1);
 }
 defendSky(idle);
 // Clear gate approaches once the builders have sealed the line.
 for(const d of idle){
  if(!released&&(d.y-wallY)*uy>-3&&d.order!==DORDER_MOVE)
   orderDroidLoc(d,DORDER_MOVE,clamp(d.x,10,26),wallY-Math.sign(uy)*7);
 }
 if(released||!idle.length||spare()<220)return;
 const guns=enumStruct(me,"WallTower02").filter(s=>s.y!==wallY);
 for(let i=0;i<2&&idle.length&&guns.length+i<24;i++){
  const k=guns.length+i;
  const pos=hardpoint(k);
  const d=nearest(idle,pos);
  const loc=pickStructLocation(d,"WallTower02",pos.x,pos.y);
  if(loc&&distance(loc,pos)<3&&orderDroidBuild(d,DORDER_BUILD,"WallTower02",loc.x,loc.y)){orders[3]++;idle.splice(idle.indexOf(d),1);}
 }
}
let released=false, nextRotate=0, search=false;
function move(d,p){
 if(distance(d,p)<1.6)return;
 if(droidCanReach(d,p.x,p.y))orderDroidLoc(d,DORDER_MOVE,p.x,p.y);
}
// Use observed ground contacts only. A group attacking one gate should draw
// reinforcements before it opens. Leave the opposite wing covered.
let alarmUntil=0, alarmX=18, alarmActive=false;
function assignGuard(army,enemies){
 const front=e=>(e.y-wallY)*uy;
 const near=enemies.filter(e=>e.type===DROID&&front(e)<8);
 const intruders=near.filter(e=>front(e)<-1);
 const left=near.filter(e=>e.x<15),right=near.filter(e=>e.x>21);
 const group=left.length>=right.length?left:right;
 if(intruders.length||group.length>=6){
  const focus=intruders.length?intruders:group;
  alarmX=Math.round(focus.reduce((v,e)=>v+e.x,0)/focus.length);
  alarmUntil=gameTime+12000;
 }
 const active=gameTime<alarmUntil;
 if(active!==alarmActive)debug("GUARD "+gameTime+" "+active+" "+alarmX);
 alarmActive=active;
 if(!active)return false;
 const anchor={x:alarmX,y:wallY-uy*5};
 const local=army.filter(d=>front(d)<12).sort((a,b)=>distance(a,anchor)-distance(b,anchor));
 const count=Math.ceil(local.length*(intruders.length ? .85 : .68));
 const deep=intruders.filter(e=>front(e)<-7);
 for(let i=0;i<count;i++){
  const d=local[i];
  const pursuing=deep.length&&i<Math.min(count*.65,deep.length*3+10);
  const target=nearest(pursuing?deep:intruders,d);
  if(target&&front(d)>-16&&fallback(d,distance(d,target),7,target,across(d)))continue;
  if(!chosen&&target&&distance(d,target)<4&&front(d)>-16){
   move(d,{x:clamp(d.x+(d.x<target.x?-3:3),4,32),y:d.y-3*Math.sign(uy)});continue;
  }
  if(target){orderDroidObj(d,DORDER_ATTACK,target);continue;}
  // Stagger ranks across the pressured shoulder, with a clear gate approach.
  const x=clamp(alarmX+(alarmX<18?1:-1)*((d.id%11)-2),4,32);
  const p={x,y:wallY-uy*(3+Math.floor(d.id/11)%5)};
  const close=nearest(near,d);
  if(close&&front(d)>-10&&fallback(d,distance(d,close),7,close,across(d)))continue;
  if(close&&distance(d,close)<6&&front(close)<1)orderDroidObj(d,DORDER_ATTACK,close);
  else move(d,p);
 }
 for(const d of local.slice(count)){
  const p={x:alarmX<18?26:10,y:wallY-uy*6};
  if(distance(d,p)>6)move(d,p);
 }
 return true;
}

// Send a mobile column out through the free gate when a large flank commits.
// Keep those orders separate from the wall defenders and track by ID.
let sortie=[],freeGate=0,dispatched=false;
function counterRaid(army,enemies,foes){
 const ydir=Math.sign(uy);
 const pressure=enemies.filter(e=>e.type===DROID&&(e.y-wallY)*ydir<9);
 if(!dispatched&&pressure.length>=12&&army.length>=(posture===2?40:65)){
  const l=pressure.filter(e=>e.x<16).length,r=pressure.filter(e=>e.x>20).length;
  if(posture===2||Math.max(l,r)>=pressure.length*.75){
   freeGate=l>r?29:7;
   const gate={x:freeGate,y:wallY};
   sortie=army.filter(d=>d.droidType===DROID_WEAPON).sort((a,b)=>distance(a,gate)-distance(b,gate)).slice(0,Math.floor(army.length*(posture===2 ? .65:.41))).map(d=>d.id);
   dispatched=true;
   debug("SORTIE "+gameTime+" "+freeGate+" "+sortie.length);
  }
 }
 if(!dispatched)return;
 const production=foes.filter(e=>e.type===STRUCTURE&&(e.stattype===FACTORY||e.stattype===CYBORG_FACTORY));
 for(let i=army.length-1;i>=0;i--){
  const d=army[i];
  if(!sortie.includes(d.id))continue;
  army.splice(i,1);
  const z=(d.y-wallY)*ydir, x=freeGate+d.id%3-1;
  if(z<4){move(d,{x,y:wallY+ydir*6});continue;}
  if(depth(d)<span-21){move(d,{x,y:goal.y-ydir*12});continue;}
  const t=nearest(production,d)||nearest(foes.filter(e=>depth(e)>span-22),d);
  if(t)orderDroidObj(d,DORDER_ATTACK,t);
  else move(d,goal);
 }
}

let breached=false;
let returning={},fixed={};
function fight(){
 const roster=enumDroid(me);
 const contacts=enumRange(home.x,home.y,Math.ceil(Math.hypot(mapWidth,mapHeight)),ENEMIES,true);
 const planes=contacts.filter(e=>e.type===DROID&&e.isVTOL);
 const foes=contacts.filter(e=>e.type===STRUCTURE||(e.type===DROID&&!e.isVTOL));
 const enemies=foes.filter(e=>guns(e));
 const inside=enemies.some(e=>e.type===DROID&&(e.y-wallY)*uy < -3);
 if(inside!==breached)debug("RBBASE "+gameTime+" "+inside);
 breached=inside;
 decide(roster.filter(guns),enemies,planes);
 const repair=built(repairBay).length;
 const rush=enemies.some(x=>depth(x)<17);
 const eligible=d=>guns(d)&&!d.isVTOL&&d.order!==DORDER_RECYCLE;
 const ground=roster.filter(eligible);
 const inRepair=d=>d.order===DORDER_RTR&&d.health<96;
 const busy=ground.filter(inRepair).length;
 const pushing=released&&!mustering&&!inside;
 const forward=d=>depth(d)>=span*.5;
 const pressure=pushing?ground.filter(d=>d.canHitGround&&!inRepair(d)&&forward(d)).length:0;
 const opposition=pushing?enemies.filter(d=>depth(d)>=span*.4).length:0;
 const winning=pressure>=8&&pressure>=opposition;
 // Include units travelling to the bays. Let existing trips finish if the cap falls.
 const cap=pushing?Math.min(repair,Math.floor(ground.length*.06)):2*repair;
 const send={};
 if(repair&&busy<cap){
  const injured=ground.filter(d=>!inRepair(d)&&d.health<(rush?20:34)
    &&!(winning&&forward(d))&&(!pushing||!forward(d)||d.health<15));
  injured.sort((a,b)=>a.health-b.health||a.id-b.id);
  for(const d of injured.slice(0,cap-busy))send[d.id]=true;
 }
 if(gameTime%10000<500)debug("BUDGET "+[gameTime,busy,cap,pressure,opposition,+winning,Object.keys(send).length].join(" "));
 const next={},watch={};
 const all=roster.filter(d=>{
  if(!repair||!guns(d)||d.isVTOL||d.order===DORDER_RECYCLE)return true;
  const prev=returning[d.id];
  if(prev&&d.health>=96){
   debug("FIXED "+gameTime+" "+d.id+" "+prev+" "+d.health);
   watch[d.id]=gameTime;
  }else if(d.order===DORDER_RTR&&d.health<96){
   next[d.id]=prev||d.health;return false;
  }else if(send[d.id]&&orderDroid(d,DORDER_RTR)){
   next[d.id]=prev||d.health;return false;
  }
  if(fixed[d.id]){
   if(d.weapons[0].lastFired>fixed[d.id])debug("REFIRE "+gameTime+" "+d.id);
   else watch[d.id]=fixed[d.id];
  }
  return true;
 });
 returning=next;fixed=watch;
 recon(all,foes,planes);
 const army=all.filter(d=>guns(d)&&d.canHitGround&&!scouts.includes(d.id)&&d.order!==DORDER_RECYCLE);
 const line=army.filter(d=>d.droidType===DROID_WEAPON);
 const aa=all.filter(isFlak);
 cover(aa,planes,line);
 perceive(army,enemies);
 if(rebuildWave(army,enemies))return;
 if(!released&&W.length&&gameTime>W[12]*1000&&army.length>=W[13]){
  released=true;debug("POLICY_ADVANCE "+gameTime);
 }
 if(!W.length&&!released&&chosen&&posture!==0&&army.length>=(posture===1?78:112)&&gameTime>(posture===1?350000:810000)){
  released=true;debug("ADVANCE "+gameTime);
 }
 if((!W.length||W[14]>0)&&!released&&!(posture===1&&thermalSeen))counterRaid(army,enemies,foes);
 if(!army.length)return;
 if((!W.length||W[15]>0)&&!released&&!(chosen&&posture===1)&&gameTime<1080000&&assignGuard(army,enemies))return;
 if(!W.length&&quiet()&&(campSeen||scouted)&&army.length>=75&&(aa.length>=5||gameTime>550000))released=true;
 const best=weapons().find(w=>componentAvailable(w));
 // Convert the reserve at factory throughput, oldest cannon first.
 const old=line.filter(d=>!scouts.includes(d.id)&&d.weapons[0].id==="Cannon1Mk1"&& !enemies.some(e=>distance(e,d)<10));
 const pending=all.filter(d=>d.order===DORDER_RECYCLE).length;
 if(best!=="Cannon1Mk1"&&!released&&gameTime>=nextRotate&&all.length-pending>=122&&spare()>500&&old.length){
  for(const d of old.slice(0,5))orderDroid(d,DORDER_RECYCLE);
  nextRotate=gameTime+8500;return;
 }
 const good=line.filter(d=>d.weapons[0].id!=="Cannon1Mk1");
 const heavy=army.filter(d=>d.droidType===DROID_CYBORG&&d.body==="CyborgHeavyBody").length;
 // Form a strike group around upgraded Cobra half-tracks. Attack as a wave, not in single file.
 const readyGun=good.filter(d=>d.health>70&&d.propulsion==="HalfTrack").length;
 if(!released&&((!W.length&&readyGun>=80 && army.length>=106) || (!W.length&&readyGun>=65 && heavy>=15) ||
    gameTime>1080000 || (enemies.some(e=>depth(e)<16)&&good.length>68))){
  released=true;
  debug("RBOT PUSH "+me+" "+gameTime+" "+readyGun+" "+heavy);
 }
 const sorted=army.filter(d=>d.order!==DORDER_RTR).sort((a,b)=>depth(b)-depth(a));
 if(!sorted.length)return;
 const tip=depth(sorted[Math.floor(sorted.length*.15)]);
 const bulk=depth(sorted[Math.floor(sorted.length*.40)]);
 const attack=released?Math.min(Math.max(36,tip+10),Math.max(36,bulk+14),span+3):Math.abs(wallY-home.y)-6;
 if(tip>span-10)search=true;
 // Keep the unengaged wing advancing rather than bunching at the closest contact.
 const lead=Math.min(span+3, Math.max(40,tip+10));
 const buildings=foes.filter(e=>e.type===STRUCTURE);
 if(released)motionStep(sorted,enemies);
 for(const d of army){
  const lane=(Math.floor(d.id/2)%15-7)*(W.length?W[16]:[1.45,.85,1.8][posture]);
  const borg=d.droidType===DROID_CYBORG;
  const aircraft=d.canHitAir?nearest(planes,d):null;
  if(aircraft&&distance(d,aircraft)<10){orderDroidObj(d,DORDER_ATTACK,aircraft);continue;}
  const near=nearest(enemies,d);
  const gap=near?distance(near,d):1000;
  const range=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  const structure=nearest(buildings,d);
  if(structure&&gap>range&&distance(d,structure)<range+1){orderDroidObj(d,DORDER_ATTACK,structure);continue;}
  if(search&&foes.length===0){
   const i=Math.floor(gameTime/14000)+d.id;
   const p=tile(span-((i%6)*6),(i%5-2)*5);
   if(droidCanReach(d,p.x,p.y))orderDroidLoc(d,DORDER_SCOUT,p.x,p.y);
   continue;
  }
  if(released&&motionOrder(d,near,gap,range,lane))continue;
  if(localOrder(d,near,gap,range,lane,enemies,army,buildings))continue;
  if(!W.length&&near&&fallback(d,gap,range,near,lane))continue;
  if(!W.length&&posture!==0&&near&&gap<=range-.3){orderDroidObj(d,DORDER_ATTACK,near);continue;}
  if(!chosen&&!released&&!rush&&depth(d)>12&&gap<range-2){
   move(d,tile(depth(d)-5,across(d)*.85+lane*.15));continue;
  }
  
  if(released&&(d.y-wallY)*uy<2&&gap>5){
   const gate=d.x<18?7:29;
   move(d,{x:gate+(d.id%3)-1,y:wallY+Math.sign(uy)*5});continue;
  }
  if(posture!==1&&released&&near&&gap<14&&gap>6){
   const pos=tile(depth(near)+(borg?4:2),lane*.55+across(near)*.45);
   move(d,pos);continue;
  }
  const pos=tile((released&&gap>16?lead:attack)+(borg?4:0),lane);
  if(released&&posture===1&&near&&gap<16&&gap>=range){
   move(d,tile(depth(near)-range+2,across(near)*.7+lane*.3));continue;
  }
  if(near&&gap<range+4&&depth(near)<depth(d)-2){orderDroidObj(d,DORDER_ATTACK,near);continue;}
  if(search&&foes.length&&gap>range+3){move(d,nearest(foes,d));continue;}
  move(d,pos);
 }
}


// Multiplayer banter. Combat decisions never depend on chat or its availability.
const motionPolicy={"train": false, "offset": 0, "guided": true, "table": [4, 0, 0, 0, 0, 0]};
let motionEpoch=0,motionSeen={},motionBands={},motionCount={},motionState=null;
function motionDeath(o){
 if(!motionState)return;
 const side=motionSeen[o.id];
 if(side===undefined)return;
 const wing=motionState[side];
 if(o.player===me)wing.lost++;
 else if(o.player===1-me)wing.kills++;
 delete motionSeen[o.id];
}
function motionStep(units,targets){
 if(gameTime<motionEpoch)return;
 const groups=[[],[]],foes=[[],[]];
 const side=d=>across(d)<0?0:1;
 for(const d of units)if(depth(d)>12)groups[side(d)].push(d);
 for(const e of targets)if(e.type===DROID)foes[side(e)].push(e);
 const front=g=>g.length?depth(g.slice().sort((a,b)=>depth(b)-depth(a))[Math.floor(g.length*.30)]):0;
 const fronts=groups.map(front);
 if(motionState)for(let i=0;i<2;i++){
  const w=motionState[i];
  if(w.key!==null)debug("MOUT "+[gameTime,w.key,w.act,w.size,w.kills,w.lost,Math.round(fronts[i]-w.front),w.orders].join(" "));
 }
 motionEpoch=gameTime+12000;
 motionSeen={};
 motionState=groups.map((g,i)=>{
  const f=fronts[i],line=g.filter(d=>depth(d)>=f-9);
  const close=targets.filter(e=>e.type===DROID&&Math.abs(depth(e)-f)<15&&across(e)*(i?1:-1)>-4);
  for(const d of g)motionSeen[d.id]=i;
  for(const e of foes[i])motionSeen[e.id]=i;
  let key=null,act=0;
  if(line.length>=4&&close.length&&f>18&&f<span-4){
   const strength=line.length/close.length;
   key=(strength<.72?0:strength>1.35?2:1)+(f>fronts[1-i]+8?3:0);
   const prior=motionPolicy.table[key]||0;
   act=prior;
   if(motionPolicy.train){
    // Balanced exploration, followed by exploitation of observed outcomes.
    const n=motionCount[key]||0;
    motionCount[key]=n+1;
    act=(n+motionPolicy.offset+key)%5;
    if(motionPolicy.guided&&n%3===0)act=prior;
   }
  }
  return {key,act,size:line.length,kills:0,lost:0,front:f,orders:0};
 });
 // Choose the less defended lane using visible contacts only.
 motionBands=foes.map(g=>g.length);
}
function motionOrder(d,near,gap,range,lane){
 if(!motionState||!near||gap>15||d.order===DORDER_RTR||depth(d)<18||(d.y-wallY)*uy<2)return false;
 const i=across(d)<0?0:1,w=motionState[i];
 if(!w.act||depth(d)<w.front-10)return false;
 const y=depth(d),x=across(d),sign=i?1:-1;
 let point=null;
 const fired=d.weapons[0].lastFired>0&&gameTime-d.weapons[0].lastFired<1100;
 if(w.act===1){ // hold effective range, concentrate fire
  if(gap<=range-.25){
   if(orderDroidObj(d,DORDER_ATTACK,near)){w.orders++;return true;}
   return false;
  }
  point=tile(depth(near)-range+1,x*.75+across(near)*.25);
 }else if(w.act===2){ // fire, fall back, re-engage
  if(gap<range-.5&&(fired||d.health<45))point=tile(y-3,x*.8+lane*.2);
  else if(gap<=range&&orderDroidObj(d,DORDER_ATTACK,near)){w.orders++;return true;}
 }else if(w.act===3){ // widen the stronger wing and reinforce the exposed lane
  if(gap<=range-.5)return false;
  const cross=motionBands[i]>motionBands[1-i]*1.5+3&&y<w.front;
  point=tile(y+5,cross?-sign*3:sign*(9+d.id%4));
 }else if(w.act===4){ // rotate damaged leaders and let healthy tanks close up
  if(d.health<48&&y>=w.front-2)point=tile(w.front-6,x*.75+lane*.25);
  else if(d.health>70&&gap>range-.5)point=tile(Math.min(y+6,w.front+4),x*.7+across(near)*.3);
 }
 if(point&&distance(d,point)>1.5&&droidCanReach(d,point.x,point.y)&&orderDroidLoc(d,DORDER_MOVE,point.x,point.y)){
  w.orders++;return true;
 }
 return false;
}

return {eventDestroyed,eventDroidBuilt,produce,maintain,fight};})();
