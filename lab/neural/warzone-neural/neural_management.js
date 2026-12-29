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
