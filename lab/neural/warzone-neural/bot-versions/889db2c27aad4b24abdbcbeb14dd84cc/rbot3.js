const neuralLayers = [{"weights":[[-0.3544352054595947,-0.08907059580087662,0.13543830811977386,0.23600266873836517,-0.14868099987506866,0.2924981117248535,0.04033593460917473,0.3664517402648926,0.4681665003299713,-0.1480172574520111,0.1499398797750473],[0.5419796109199524,0.3805336058139801,0.08645390719175339,0.14313147962093353,-0.2988404333591461,0.06231144070625305,-0.2635144591331482,1.01155424118042,0.0981224849820137,0.11831273138523102,-0.04332869127392769],[0.5901520848274231,-0.06977776437997818,0.02452261373400688,-0.4082086980342865,-0.10508131235837936,0.15059615671634674,-0.4382811188697815,-0.5687574148178101,0.2534538805484772,0.013273103162646294,0.20240335166454315],[0.31767410039901733,0.8914701342582703,-0.48286864161491394,0.38530027866363525,0.09369168430566788,-0.27565839886665344,0.31632137298583984,-0.12043853849172592,0.23192967474460602,-0.2906533181667328,-0.027910392731428146],[-0.7460008263587952,0.17594431340694427,-0.1017422303557396,-0.1484076827764511,-0.3179623782634735,0.35684987902641296,-0.06136726960539818,0.05029027909040451,0.22953663766384125,-0.6813238263130188,-0.23769667744636536],[-0.23964068293571472,-0.17026783525943756,0.22244080901145935,0.031895678490400314,-0.20418711006641388,-0.27893340587615967,-0.06394907832145691,0.1760794073343277,0.15208785235881805,0.1575675904750824,0.6267380714416504],[0.013470705598592758,-0.2422010898590088,-0.7450873851776123,-0.08352692425251007,0.38004350662231445,0.4956486225128174,0.3710358142852783,0.1720093935728073,0.3468562662601471,0.11445549875497818,0.6975959539413452],[0.20789532363414764,0.1325744092464447,0.18366239964962006,-0.9009616374969482,0.025284305214881897,0.09368368238210678,0.027464816346764565,0.3492485582828522,0.15526998043060303,-0.0020176852121949196,0.16472673416137695],[-0.12858086824417114,-0.026662880554795265,-0.030050069093704224,-0.43394675850868225,0.6315581202507019,-0.08279312402009964,-0.25507625937461853,0.21320375800132751,0.486701637506485,0.017268186435103416,-0.6791885495185852],[0.0378279946744442,0.047729041427373886,0.5066424608230591,0.016631335020065308,-0.39890751242637634,-0.28539031744003296,-0.028318438678979874,-0.14813992381095886,0.4061560332775116,-0.3686847388744354,0.39419546723365784],[0.22582049667835236,0.07365302741527557,0.22119714319705963,0.3736240565776825,-0.24163207411766052,1.0189927816390991,-0.16265827417373657,-0.26012808084487915,0.18237201869487762,0.29259616136550903,-0.25897374749183655],[-0.15193094313144684,0.4834115207195282,0.06622552871704102,-0.051297880709171295,0.11295393854379654,-0.15084967017173767,-0.18461434543132782,-0.40911445021629333,0.6984683871269226,0.22699995338916779,0.13497799634933472],[0.4538484215736389,-0.4215124845504761,-0.5097368359565735,-0.17782561480998993,-0.4748644232749939,-0.03610840439796448,-0.047754038125276566,-0.05012047663331032,0.04694758355617523,-0.7181689739227295,-0.17291225492954254],[0.284464955329895,-0.2527695596218109,0.43808478116989136,-0.05830082669854164,-0.08488122373819351,-0.028621161356568336,1.1084052324295044,-0.04439111426472664,0.38256293535232544,0.055590540170669556,-0.3522944450378418],[0.13237354159355164,-0.6528853178024292,-0.16536681354045868,0.563675582408905,0.10217639058828354,-0.3867414891719818,-0.35123077034950256,0.10344445705413818,0.5853835344314575,0.08298762142658234,-0.20260868966579437],[0.2859676778316498,-0.03953505679965019,0.5492032170295715,0.2888093590736389,0.8430029153823853,0.23059025406837463,-0.0994739755988121,0.0472407341003418,-0.1368735432624817,-0.7611328959465027,0.27415239810943604]],"bias":[-0.0015710683073848486,0.0006517900037579238,-0.00033396706567145884,-0.000432634842582047,-0.0016234081704169512,4.908560367766768e-05,-0.0011797168990597129,0.0007179949316196144,-0.000176894391188398,-0.0013425577199086547,0.00021735555492341518,4.095476833754219e-05,0.000998188159428537,-0.0016388699878007174,-0.00198997650295496,0.0004756859561894089]},{"activation":"tanh"},{"weights":[[-0.651671290397644,-0.18534716963768005,-0.36528483033180237,0.37441372871398926,-0.5985768437385559,-0.24043460190296173,-0.3474987745285034,0.18524068593978882,-0.23449163138866425,0.215973362326622,0.229180708527565,0.0037647313438355923,0.038031961768865585,-0.22098779678344727,-0.5814046263694763,-0.38699033856391907],[0.10312286019325256,0.10625051707029343,0.4197816252708435,0.535613477230072,0.5073395371437073,-0.42278966307640076,-0.29044854640960693,-0.5037150979042053,-0.45797890424728394,-0.24126285314559937,-0.31612762808799744,-0.2635309100151062,0.11416222155094147,-0.21270102262496948,-0.4595765471458435,0.18009337782859802],[0.34924596548080444,-0.24791571497917175,0.05901185795664787,-0.18407770991325378,-0.13225479423999786,-0.5544568300247192,-0.5783306956291199,-0.10703805088996887,-0.440159410238266,0.46732932329177856,0.19189691543579102,0.5032416582107544,0.21292813122272491,0.4410247504711151,0.3812934160232544,0.15019811689853668],[-0.37111392617225647,0.6444339752197266,-0.1318419873714447,-0.10476221144199371,-0.39308032393455505,-0.2540764808654785,-0.34116873145103455,-0.011849464848637581,-0.14962030947208405,-0.7587981820106506,-0.009174885228276253,0.02224005199968815,-0.06528060138225555,-0.2067042589187622,0.5917348861694336,0.2959234118461609],[0.1653803288936615,0.14532573521137238,-0.38610273599624634,0.47171154618263245,0.22594036161899567,-0.2618323564529419,-0.04350592941045761,0.3459918797016144,0.5368203520774841,-0.232882559299469,0.48354750871658325,0.1780998408794403,0.030448265373706818,0.4171973764896393,-0.37063345313072205,0.6477742791175842],[-0.11191985011100769,-0.2111493945121765,-0.5808334350585938,0.11758796870708466,-0.09282186627388,-0.19824980199337006,0.20893287658691406,-0.4111635982990265,-0.1476128250360489,0.0864894762635231,-0.4524497389793396,-0.2690642476081848,-0.8465681672096252,0.5208024978637695,0.10390979051589966,0.1593855619430542],[0.27253082394599915,-0.3025776743888855,0.1458263099193573,0.18135599792003632,-0.1576704978942871,0.3527871370315552,0.15808190405368805,0.47736749053001404,-0.790970504283905,-0.0976693332195282,0.5054019689559937,-0.40916216373443604,-0.29970887303352356,-0.1550516039133072,0.1077127680182457,0.43917661905288696],[-0.09521558880805969,0.43880870938301086,-0.1589072346687317,0.5720512866973877,0.3521375060081482,0.56563800573349,-0.1986081600189209,-0.0928909182548523,-0.14650680124759674,0.45363369584083557,0.024234483018517494,0.6503873467445374,-0.38515710830688477,-0.3010771870613098,0.2575691044330597,0.00162839877884835],[0.1253398209810257,0.41230010986328125,-0.3926714062690735,0.3206043243408203,-0.16596993803977966,0.3295975625514984,0.05710183456540108,0.23067325353622437,-0.29241788387298584,0.23486866056919098,-0.5146041512489319,-0.37188610434532166,0.7911232709884644,0.4263618290424347,0.1127796545624733,0.04355230927467346],[-0.49522849917411804,-0.06875454634428024,-0.17834308743476868,-0.2603541910648346,0.058009032160043716,-0.10181402415037155,0.36661863327026367,-0.42153069376945496,0.025921905413269997,0.5404474139213562,0.16286984086036682,-0.12438325583934784,0.3682915270328522,-0.44724613428115845,0.0638083815574646,0.8064438700675964],[-0.1283770054578781,0.7081460952758789,0.276379257440567,-0.42435604333877563,0.2134464681148529,-0.33741453289985657,-0.1487499475479126,0.5736081004142761,-0.023851219564676285,0.5756350755691528,-0.07054738700389862,-0.37177082896232605,-0.42000630497932434,0.07314960658550262,-0.23442043364048004,0.04277738556265831],[0.6424275636672974,0.4444238841533661,-0.11504717171192169,0.3315884470939636,-0.3839104175567627,-0.4894368350505829,0.5234938859939575,-0.29734018445014954,0.10217195749282837,0.23073270916938782,0.3808616101741791,-0.1759551763534546,-0.038825903087854385,-0.3421245217323303,0.17374840378761292,-0.3595534861087799],[-0.3071209788322449,-0.02510477975010872,0.6873493194580078,0.3942365050315857,-0.3913520276546478,-0.26168254017829895,0.6628351807594299,0.30488458275794983,-0.039392583072185516,0.029711943119764328,-0.3959282636642456,0.5265412330627441,-0.02617880143225193,0.20354589819908142,0.040808651596307755,0.20727406442165375],[0.5532324910163879,0.211771160364151,-0.1116272434592247,-0.4033066928386688,-0.5784885287284851,0.28128302097320557,-0.0934232696890831,-0.14689107239246368,-0.0835956335067749,-0.04850243031978607,-0.36721014976501465,0.3970858156681061,-0.13659322261810303,-0.24215278029441833,-0.7021259069442749,0.4021756649017334],[0.039304520934820175,-0.02523115649819374,-0.5961769223213196,-0.299966424703598,0.5426238775253296,-0.3891298770904541,0.4921748638153076,0.3977876305580139,-0.5282249450683594,-0.2516775131225586,-0.15799115598201752,0.44540587067604065,0.11656571924686432,-0.26714566349983215,-0.10117284208536148,-0.21871547400951385],[-0.2948983609676361,0.45822444558143616,0.14363303780555725,-0.2544613182544708,0.035635802894830704,0.26223835349082947,0.33658283948898315,-0.5042400360107422,-0.42298436164855957,-0.15876296162605286,0.599934995174408,0.16069765388965607,0.06655115634202957,0.6548773646354675,-0.34728771448135376,-0.19150787591934204]],"bias":[0.0018609503749758005,0.0004296834231354296,-0.001463092863559723,0.0009790853364393115,0.00044977417564950883,-0.0017105359584093094,-0.00013841323379892856,-0.0009031928493641317,-0.00020767480600625277,0.0014825351536273956,3.8825655792606995e-05,-0.00023612665245309472,-0.00013774566468782723,0.0018790969625115395,0.00023861699446570128,0.00039658998139202595]},{"activation":"tanh"},{"weights":[[-0.0012232018634676933,0.0014840828953310847,-0.0024369703605771065,0.0004249665653333068,0.0026277615688741207,0.001226960215717554,-0.0030677160248160362,-0.0019311318174004555,-0.008589154109358788,0.0021965173073112965,0.002400816883891821,-0.0037518092431128025,0.0032330420799553394,-0.0009194635786116123,0.0017877602949738503,0.0014094982761889696],[-0.0014425156405195594,0.0015903712483122945,0.0030351723544299603,-0.002618989674374461,-0.0013460732297971845,-0.005243624094873667,3.3258056646445766e-06,-0.0014533528592437506,0.0024548873770982027,0.0021154440473765135,-0.004131070338189602,-0.002567831426858902,0.0023716790601611137,-0.003998966887593269,0.0038905630353838205,-0.0009975922293961048],[0.002714265836402774,-0.0030903946608304977,0.0020205434411764145,0.002459325361996889,0.0069941445253789425,0.0007788811926729977,0.0031337509863078594,0.0007928221602924168,-0.0006399165722541511,0.0026408748235553503,-0.000429002771852538,0.0024309074506163597,0.003877325216308236,0.001992326695472002,-0.0018419111147522926,0.003865903941914439],[0.0029476024210453033,0.00047333541442640126,0.007709912024438381,0.0014166096225380898,-0.005102153401821852,-0.0012301418464630842,0.0015757386572659016,0.002221794566139579,-0.0031148886773735285,-0.0031595837790519,7.220781117212027e-05,-0.0023205741308629513,0.0007120816153474152,-0.0003700933593790978,0.00010450644185766578,-0.0032910937443375587],[-0.0015504879411309958,0.00137610686942935,0.000884950568433851,0.0014888178557157516,0.0025745443999767303,-0.0035865139216184616,-0.0009364752331748605,-0.0036171749234199524,-0.0021283533424139023,-0.0020821329671889544,0.003925961907953024,0.002799816895276308,-0.002893029246479273,-0.0016599994851276278,-0.00024745351402089,0.003828897140920162],[-0.000526354881003499,-0.00259903771802783,0.0031180307269096375,-0.0022665231954306364,-0.0012477345298975706,-0.004765793681144714,-0.004196241032332182,0.0005856308853253722,-0.0036537579726427794,0.0023151375353336334,-0.002685732441022992,0.0012086053611710668,-0.0036187334917485714,0.001176841789856553,-0.00232858769595623,-0.0022816313430666924],[0.0019107242114841938,-0.0021124447230249643,-0.004994024056941271,0.002298385137692094,0.0015361809637397528,5.791103467345238e-05,0.0010231492342427373,0.0044850376434624195,-0.0008422006503678858,8.060474647209048e-05,-0.0019016989972442389,-0.0013102962402626872,-0.0011568382615223527,-0.005461674649268389,-0.0007224339060485363,-0.0018238311167806387],[-0.0006514851120300591,0.002438068389892578,0.0008031718316487968,-0.0007363895419985056,0.004266928881406784,-0.003368743695318699,0.00033207048545591533,0.0021421685814857483,0.001814603223465383,0.00013681378914043307,0.004554820712655783,-0.0018349341116845608,0.0014998683473095298,-0.0007215458317659795,-0.004274795763194561,-0.002622990868985653],[-0.000727076199837029,-0.0033487030304968357,-0.002551729092374444,-0.0011189649812877178,-0.0024377971421927214,-0.0012825538869947195,0.006099998019635677,-7.526927220169455e-06,-0.00037439176230691373,0.003441168460994959,0.00437316345050931,-1.8311442545382306e-05,-0.0011286514345556498,0.0009850900387391448,0.0024518233258277178,-0.001656256732530892],[0.002420934848487377,0.0016760536236688495,0.002549258293583989,-0.006391491740942001,-9.789320756681263e-06,0.00178884482011199,-0.0026955241337418556,-0.0033673846628516912,-0.0028364756144583225,0.001873406465165317,-0.0003688946017064154,0.0027926662005484104,-0.00010077371553052217,-0.0055101001635193825,0.0015377368545159698,-0.00583798298612237],[0.001179575570859015,-0.004269048105925322,-0.002108772750943899,0.0033279405906796455,0.004941824823617935,-0.000223149370867759,-0.0014277080772444606,-0.0029408808331936598,0.001960447523742914,-0.0043084826320409775,0.0024414958897978067,-0.00029199544223956764,0.0017473951447755098,0.00549838412553072,8.323637302964926e-05,-0.002197972033172846],[-0.0030341967940330505,7.581377576570958e-05,-0.0003402705187909305,-6.321143155219033e-05,0.003183983964845538,-0.0022912374697625637,0.002336162840947509,-0.0042186095379292965,-0.005117835942655802,-0.003228261834010482,-0.0035513064358383417,0.0006303447880782187,-0.00018404617730993778,-0.0006080560851842165,-0.0020827455446124077,-0.0009994020219892263],[-0.0007230918854475021,0.0017810571007430553,-0.004581137094646692,0.0026024773251265287,-0.0020369223784655333,-0.0013694420922547579,0.0011399569921195507,0.004969942383468151,0.0008721883059479296,-0.0008942195563577116,0.0008196622366085649,0.0066300248727202415,0.004793470725417137,0.0028821034356951714,0.002576430095359683,-0.0005960468552075326],[0.00032976327929645777,0.00035549551830627024,-0.0038403791841119528,0.004941449034959078,-0.0014506943989545107,0.0006138206226751208,0.0002807869459502399,-0.004296968225389719,0.0010410728864371777,0.0021327512804418802,0.0012690182775259018,0.0015325613785535097,0.0043486617505550385,0.0009708559373393655,-0.006461103446781635,0.0007332641398534179],[-0.0010339851723983884,-0.0041045998223125935,0.0026433193124830723,0.002546014031395316,-0.003133926074951887,-0.0013065214734524488,-0.003704562084749341,0.00028591512818820775,0.0012876848923042417,0.001312677632085979,0.0013822440523654222,0.0006712966714985669,0.00038020560168661177,-0.004112758208066225,0.0023125498555600643,-0.0005940108094364405]],"bias":[-6.94735354045406e-06,-0.0005464889109134674,0.0008971345378085971,-0.00044717363198287785,0.00044717357377521694,-0.0004196180962026119,0.0004196180962026119,-0.0002455102512612939,0.00024551033857278526,-0.0017924837302416563,0.0017924837302416563,-0.0012256402987986803,0.0012256400659680367,0.0013197907246649265,-0.0013197908410802484]}];
function neuralLogits(input) {
 let x = input.slice();
 for (const l of neuralLayers) {
  if (l.activation) x = x.map(v => Math.tanh(v));
  else x = l.weights.map((r,i) => r.reduce((s,w,j) => s+w*x[j], l.bias[i]));
 }
 return x;
}
// Infrastructure and planning policy. One sampled action vector per decision tick.
let managementTick = -1, managementAction = null;
function managementPlan() {
    const tick = Math.floor(gameTime / 2000);
    if (tick === managementTick) return managementAction;
    managementTick = tick;
    const labs = enumStruct(me, RESEARCH_LAB).filter(s => s.status === BUILT);
    const factories = enumStruct(me, FACTORY).filter(s => s.status === BUILT);
    const trucks = enumDroid(me, DROID_CONSTRUCT);
    const structures = enumStruct(me).filter(s => s.status === BUILT);
    const power = Math.max(0, playerPower(me));
    const queued = Math.max(0, queuedPower(me));
    const count = kind => enumStruct(me, kind).filter(s => s.status === BUILT).length;
    const gates = count("A0HardcreteMk1Gate");
    const oil = count("A0ResourceExtractor");
    const generators = count("A0PowerGenerator");
    const fraction = (a, test) => a.length ? a.filter(test).length / a.length : 0;
    const obs = [
        Math.min(1, power / 10000), queued / Math.max(1, power + queued),
        fraction(labs, structureIdle), Math.min(1, trucks.length / 15),
        fraction(factories, structureIdle), fraction(structures, s => s.health < 100),
        Math.min(1, gates / 58), Math.min(1, oil / Math.max(1, generators * 4)),
        fraction(trucks, d => ![DORDER_BUILD, DORDER_HELPBUILD, DORDER_REPAIR].includes(d.order)),
        Math.min(1, gameTime / 1200000), Math.min(1, labs.length / 5)
    ];
    const logits = neuralLogits(obs);
    let offset = 0;
    managementAction = [3, 2, 2, 2, 2, 2, 2].map(n => {
        const part = logits.slice(offset, offset + n);
        offset += n;
        const max = Math.max(...part);
        const weights = part.map(v => Math.exp(v - max));
        let sample = Math.random() * weights.reduce((a, b) => a + b, 0);
        for (let i = 0; i < n; i++) {
            sample -= weights[i];
            if (sample <= 0) return i;
        }
        return n - 1;
    });
    debug("MANAGE_STEP@" + JSON.stringify({time: gameTime, obs, action: managementAction}));
    return managementAction;
}

function managementTopics(index, early, lane, lanes) {
    const plan = managementPlan()[0];
    if (plan === 0) return early[index % 5].concat(lane, lanes.flat());
    if (plan === 1) return lane.concat(lanes.flat(), early[index % 5]);
    return lanes.flat().concat(early[index % 5], lane);
}

const managementSites = {};
// Only unassigned builders are passed in. Existing orders are left intact.
function managementInfrastructure(idle, spend) {
    const plan = managementPlan();
    if (!plan[2] || spare() < 100) return;
    const all = enumStruct(me);
    const oil = enumStruct(me, "A0ResourceExtractor").length;
    const generators = enumStruct(me, "A0PowerGenerator").length;
    const kind = oil > generators * 4 ? "A0PowerGenerator" : "A0ResourceExtractor";
    if (!isStructureAvailable(kind, me)) return;
    for (const key of Object.keys(managementSites)) {
        if (gameTime - managementSites[key] > 15000) delete managementSites[key];
    }
    const resources = kind === "A0ResourceExtractor"
        ? enumFeature(ALL_PLAYERS, "OilResource").filter(p =>
            !all.some(s => distance(s, p) <= 1) && distance(home, p) <= 24 && !exposed(p))
        : [home];
    let remaining = [2, 4, 1][plan[0]];
    for (const d of idle.slice()) {
        if (!remaining) break;
        for (const p of resources) {
            const site = kind === "A0ResourceExtractor" ? p : pickStructLocation(d, kind, p.x, p.y);
            if (!site || !droidCanReach(d, site.x, site.y) || exposed(site)) continue;
            const key = site.x + "," + site.y;
            if (managementSites[key] !== undefined) continue;
            if (orderDroidBuild(d, DORDER_BUILD, kind, site.x, site.y)) {
                managementSites[key] = gameTime;
                remaining--;
                spend(d);
                break;
            }
        }
    }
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
  const lane=rbLabs[i%5];
  const early=[["R-Defense-HardcreteWall","R-Defense-HardcreteGate","R-Defense-WallTower02"],["R-Wpn-Flamer01Mk1"],["R-Vehicle-Prop-Halftracks"],["R-Wpn-Cannon1Mk1"],[]];
  if(!managementPlan()[1])continue;
  const topics=managementTopics(i,early,lane,rbLabs);
  for(const id of topics){
   const r=getResearch(id,me);
   if(r&&!r.done&&pursueResearch(l,id)){money-=80;break}
  }
 }
 if(!managementPlan()[4])return;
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
    if(managementPlan()[5]&&s.health>=50)continue;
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
 managementInfrastructure(idle,spend);
 const front=rbFront.filter(p=>!roundNo||!contacts.some(e=>distance(p,e)<10));
 const plan=(managementPlan()[3]?front.concat(rbBack):[]).filter(p=>!exposed(p));
 const jobs=plan.filter(p=>{
  const s=all.find(q=>q.x===p.x&&q.y===p.y);
  const owner=trucks.find(d=>d.id===rbClaims[p.x+100*p.y]);
  return (!s||s.status!==BUILT)&&!(owner&&[DORDER_BUILD,DORDER_HELPBUILD].includes(owner.order))&&isStructureAvailable(p.kind,me);
 });
 for(const d of idle.slice()){
  const allowed=jobs;
  const frontGates=allowed.filter(j=>j.kind===gateType&&rbY(j.y)===38);
  const other=allowed.filter(j=>j.kind===gateType&&rbY(j.y)===37);
  const preferred=managementPlan()[6]?other:frontGates;
  const pool=preferred.length?preferred:allowed.filter(j=>j.kind===gateType);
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
